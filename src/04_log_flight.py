#!/usr/bin/env python3
"""fly a square while logging telemetry (position, velocity, attitude,
battery) to a CSV file at 5 Hz."""

import asyncio
import csv
import math
import os
import time
from datetime import datetime
from mavsdk_grpc import System
from mavsdk_grpc.offboard import OffboardError, PositionNedYaw

ALTITUDE = 5.0
SIDE = 10.0
TOLERANCE = 0.5
TIMEOUT = 30.0
LOG_RATE_HZ = 5

# (csv column name, key in the `latest` dictionary)
COLUMNS = [
    ("n_m", "n"), ("e_m", "e"), ("d_m", "d"),
    ("vn_m_s", "vn"), ("ve_m_s", "ve"), ("vd_m_s", "vd"),
    ("roll_deg", "roll"), ("pitch_deg", "pitch"), ("yaw_deg", "yaw"),
    ("batt_voltage_v", "volt"), ("batt_remaining", "batt"),
]


async def watch_position(drone, latest):
    async for pv in drone.telemetry.position_velocity_ned():
        latest["n"] = pv.position.north_m
        latest["e"] = pv.position.east_m
        latest["d"] = pv.position.down_m
        latest["vn"] = pv.velocity.north_m_s
        latest["ve"] = pv.velocity.east_m_s
        latest["vd"] = pv.velocity.down_m_s


async def watch_attitude(drone, latest):
    async for att in drone.telemetry.attitude_euler():
        latest["roll"] = att.roll_deg
        latest["pitch"] = att.pitch_deg
        latest["yaw"] = att.yaw_deg


async def watch_battery(drone, latest):
    async for b in drone.telemetry.battery():
        latest["volt"] = b.voltage_v
        latest["batt"] = b.remaining_percent


async def logger(latest, path, t0):
    """Write one CSV row per sample using the latest value of every stream."""
    with open(path, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["t_s"] + [name for name, _ in COLUMNS])
        while True:
            row = [f"{time.monotonic() - t0:.2f}"]
            for _, key in COLUMNS:
                v = latest.get(key)
                row.append("" if v is None else f"{v:.3f}")
            writer.writerow(row)
            f.flush()  # keep the file valid even if the script is interrupted
            await asyncio.sleep(1.0 / LOG_RATE_HZ)


async def goto(drone, latest, n, e, d, yaw, label):
    await drone.offboard.set_position_ned(PositionNedYaw(n, e, d, yaw))
    loop = asyncio.get_running_loop()
    start = loop.time()
    while True:
        dist = math.sqrt((n - latest["n"]) ** 2 + (e - latest["e"]) ** 2 + (d - latest["d"]) ** 2)
        if dist < TOLERANCE:
            print(f"Reached {label:<8} (error {dist:.2f} m)")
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

    # Start background telemetry watchers and the CSV logger
    latest = {}
    os.makedirs("results", exist_ok=True)
    path = f"results/flight_{datetime.now():%Y%m%d_%H%M%S}.csv"
    t0 = time.monotonic()
    tasks = [
        asyncio.create_task(watch_position(drone, latest)),
        asyncio.create_task(watch_attitude(drone, latest)),
        asyncio.create_task(watch_battery(drone, latest)),
    ]
    while "n" not in latest or "roll" not in latest:
        await asyncio.sleep(0.1)  # wait for the first data
    tasks.append(asyncio.create_task(logger(latest, path, t0)))
    print(f"Logging to {path}")

    try:
        await drone.action.set_takeoff_altitude(ALTITUDE)
        await drone.action.arm()
        await drone.action.takeoff()
        await asyncio.sleep(10)

        await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -ALTITUDE, 0.0))
        try:
            await drone.offboard.start()
        except OffboardError as err:
            print(f"Offboard start failed: {err}")
            await drone.action.land()
            return

        z = -ALTITUDE
        corners = [
            (SIDE, 0.0, z, 0.0, "corner 1"),
            (SIDE, SIDE, z, 90.0, "corner 2"),
            (0.0, SIDE, z, 180.0, "corner 3"),
            (0.0, 0.0, z, 270.0, "corner 4"),
        ]
        for n, e, d, yaw, label in corners:
            await goto(drone, latest, n, e, d, yaw, label)

        await drone.offboard.stop()
        print("Landing...")
        await drone.action.land()
        async for armed in drone.telemetry.armed():
            if not armed:
                print("Landed and disarmed")
                break
        await asyncio.sleep(1)  # log a last second on the ground
    finally:
        for t in tasks:
            t.cancel()
        await asyncio.gather(*tasks, return_exceptions=True)
        print(f"Log saved: {path}")


if __name__ == "__main__":
    asyncio.run(main())
