#!/usr/bin/env python3
"""Fly a square path using the shared helpers in common.py."""

import asyncio

from common import connect, start_position_watcher, takeoff_and_start_offboard, goto, stop_and_land

ALTITUDE = 5.0  # metres above ground (NED z = -ALTITUDE)
SIDE = 10.0     # square side length in metres


async def main():
    drone = await connect()
    latest, watcher = await start_position_watcher(drone)

    if not await takeoff_and_start_offboard(drone, ALTITUDE):
        watcher.cancel()
        return

    z = -ALTITUDE
    corners = [  # (north, east, down, yaw_deg, label)
        (SIDE, 0.0, z, 0.0, "corner 1"),
        (SIDE, SIDE, z, 90.0, "corner 2"),
        (0.0, SIDE, z, 180.0, "corner 3"),
        (0.0, 0.0, z, 270.0, "corner 4"),
    ]
    for n, e, d, yaw, label in corners:
        await goto(drone, latest, n, e, d, yaw, label)

    await stop_and_land(drone)
    watcher.cancel()


if __name__ == "__main__":
    asyncio.run(main())
