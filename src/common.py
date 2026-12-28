"""Shared helpers for the flight scripts (connection, telemetry, goto)."""

import asyncio
import math

from mavsdk_grpc import System
from mavsdk_grpc.offboard import OffboardError, PositionNedYaw

TOLERANCE = 0.5  # arrival radius in metres
TIMEOUT = 30.0   # max seconds to reach one waypoint


async def connect(address="udpin://0.0.0.0:14540"):
    """Connect to PX4 and wait until the position estimate is usable."""
    drone = System()
    await drone.connect(system_address=address)
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected")
            break
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Position estimate OK")
            break
    return drone


async def watch_position(drone, latest):
    """Background task: keep latest['n'], ['e'], ['d'] up to date (NED, metres)."""
    async for pv in drone.telemetry.position_velocity_ned():
        latest["n"] = pv.position.north_m
        latest["e"] = pv.position.east_m
        latest["d"] = pv.position.down_m


async def start_position_watcher(drone):
    """Start watch_position and wait for the first sample.
    Returns (latest, task)."""
    latest = {}
    task = asyncio.create_task(watch_position(drone, latest))
    while "n" not in latest:
        await asyncio.sleep(0.05)
    return latest, task


async def takeoff_and_start_offboard(drone, altitude):
    """Arm, take off, then switch to offboard mode. Returns True on success."""
    await drone.action.set_takeoff_altitude(altitude)
    await drone.action.arm()
    await drone.action.takeoff()
    await asyncio.sleep(10)
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -altitude, 0.0))
    try:
        await drone.offboard.start()
    except OffboardError as err:
        print(f"Offboard start failed: {err}")
        await drone.action.land()
        return False
    return True


async def goto(drone, latest, n, e, d, yaw, label=""):
    """Fly to a NED point and wait until within TOLERANCE (or TIMEOUT)."""
    await drone.offboard.set_position_ned(PositionNedYaw(n, e, d, yaw))
    loop = asyncio.get_running_loop()
    start = loop.time()
    while True:
        dist = math.sqrt((n - latest["n"]) ** 2 + (e - latest["e"]) ** 2 + (d - latest["d"]) ** 2)
        if dist < TOLERANCE:
            print(f"Reached {label:<8} (error {dist:.2f} m)")
            return True
        if loop.time() - start > TIMEOUT:
            print(f"Timeout going to {label}, still {dist:.2f} m away")
            return False
        await asyncio.sleep(0.2)


async def stop_and_land(drone):
    """Leave offboard mode, land, and wait until disarmed."""
    await drone.offboard.stop()
    print("Landing...")
    await drone.action.land()
    async for armed in drone.telemetry.armed():
        if not armed:
            print("Landed and disarmed")
            break
