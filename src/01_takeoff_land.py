#!/usr/bin/env python3
"""Day 5: connect to PX4 SITL, arm, take off, hover, land."""

import asyncio
from mavsdk_grpc import System


async def main():
    drone = System()
    # 14540 is the port PX4 SITL offers to onboard/offboard code
    await drone.connect(system_address="udpin://0.0.0.0:14540")

    print("Waiting for drone to connect...")
    async for state in drone.core.connection_state():
        if state.is_connected:
            print("Connected to drone")
            break

    print("Waiting for position estimate...")
    async for health in drone.telemetry.health():
        if health.is_global_position_ok and health.is_home_position_ok:
            print("Position estimate OK")
            break

    await drone.action.set_takeoff_altitude(5.0)  # metres above ground

    print("Arming...")
    await drone.action.arm()

    print("Taking off...")
    await drone.action.takeoff()
    await asyncio.sleep(10)  # let it climb and settle

    print("Hovering for 10 seconds...")
    await asyncio.sleep(10)

    print("Landing...")
    await drone.action.land()

    async for armed in drone.telemetry.armed():
        if not armed:
            print("Landed and disarmed")
            break


if __name__ == "__main__":
    asyncio.run(main())
