#!/usr/bin/env python3
"""fly a square path using position setpoints and arrival checks."""

import asyncio
import math
from mavsdk_grpc import System
from mavsdk_grpc.offboard import OffboardError, PositionNedYaw

ALTITUDE = 5.0   # metres above ground (NED z = -ALTITUDE)
SIDE = 10.0      # square side length in metres
TOLERANCE = 0.5  # arrival radius in metres
TIMEOUT = 30.0   # max seconds to reach one corner


async def get_position(drone):
    """Return the current (north, east, down) position in metres."""
    async for pv in drone.telemetry.position_velocity_ned():
        p = pv.position
        return p.north_m, p.east_m, p.down_m


async def goto(drone, n, e, d, yaw, label):
    """Fly to a NED point and wait until we are within TOLERANCE of it."""
    await drone.offboard.set_position_ned(PositionNedYaw(n, e, d, yaw))
    loop = asyncio.get_running_loop()
    start = loop.time()
    while True:
        cn, ce, cd = await get_position(drone)
        dist = math.sqrt((n - cn) ** 2 + (e - ce) ** 2 + (d - cd) ** 2)
        if dist < TOLERANCE:
            print(f"Reached {label:<8} N={cn:6.1f} E={ce:6.1f} D={cd:6.1f} (error {dist:.2f} m)")
            return
        if loop.time() - start > TIMEOUT:
            print(f"Timeout going to {label}, still {dist:.2f} m away")
            return
        await asyncio.sleep(0.2)


async def main():
    drone = System()
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected")
            break

    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Position estimate OK")
            break

    await drone.action.set_takeoff_altitude(ALTITUDE)
    await drone.action.arm()
    await drone.action.takeoff()
    await asyncio.sleep(10)

    # PX4 needs a setpoint BEFORE offboard mode can start
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -ALTITUDE, 0.0))
    try:
        await drone.offboard.start()
    except OffboardError as err:
        print(f"Offboard start failed: {err}")
        await drone.action.land()
        return

    z = -ALTITUDE
    # (north, east, down, yaw_deg, label): nose points along each leg
    corners = [
        (SIDE, 0.0, z, 0.0, "corner 1"),    # North
        (SIDE, SIDE, z, 90.0, "corner 2"),  # East
        (0.0, SIDE, z, 180.0, "corner 3"),  # South
        (0.0, 0.0, z, 270.0, "corner 4"),   # West, back to start
    ]

    print(f"\nFlying a {SIDE:.0f} m square at {ALTITUDE:.0f} m altitude")
    for n, e, d, yaw, label in corners:
        await goto(drone, n, e, d, yaw, label)

    await drone.offboard.stop()
    print("\nSquare complete. Landing...")
    await drone.action.land()
    async for armed in drone.telemetry.armed():
        if not armed:
            print("Landed and disarmed")
            break


if __name__ == "__main__":
    asyncio.run(main())
