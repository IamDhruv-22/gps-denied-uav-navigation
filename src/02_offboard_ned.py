#!/usr/bin/env python3
"""offboard control in the NED frame (position, velocity, body frame)."""

import asyncio
from mavsdk_grpc import System
from mavsdk_grpc.offboard import (
    OffboardError,
    PositionNedYaw,
    VelocityNedYaw,
    VelocityBodyYawspeed,
)

ALTITUDE = 5.0  # metres above ground (NED z = -ALTITUDE)


async def get_position(drone):
    """Return the current (north, east, down) position in metres."""
    async for pv in drone.telemetry.position_velocity_ned():
        p = pv.position
        return p.north_m, p.east_m, p.down_m


async def show(drone, label):
    n, e, d = await get_position(drone)
    print(f"{label:<28} N={n:6.1f}  E={e:6.1f}  D={d:6.1f}")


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
    await show(drone, "After takeoff")

    # PX4 needs a setpoint BEFORE offboard mode can start
    await drone.offboard.set_position_ned(PositionNedYaw(0.0, 0.0, -ALTITUDE, 0.0))
    try:
        await drone.offboard.start()
    except OffboardError as err:
        print(f"Offboard start failed: {err}")
        await drone.action.land()
        return

    # --- 1. Position setpoints (NED): go to a spot ---
    print("\n--- Position commands ---")
    await drone.offboard.set_position_ned(PositionNedYaw(10.0, 0.0, -ALTITUDE, 0.0))
    await asyncio.sleep(10)
    await show(drone, "10 m North")

    await drone.offboard.set_position_ned(PositionNedYaw(10.0, 10.0, -ALTITUDE, 0.0))
    await asyncio.sleep(10)
    await show(drone, "then 10 m East")

    # --- 2. Velocity setpoints (NED): move at a speed ---
    print("\n--- Velocity commands (NED) ---")
    await drone.offboard.set_velocity_ned(VelocityNedYaw(2.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(5)
    await show(drone, "2 m/s North for 5 s")

    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, -1.0, 0.0))
    await asyncio.sleep(3)
    await show(drone, "1 m/s UP for 3 s (z=-1)")

    await drone.offboard.set_velocity_ned(VelocityNedYaw(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(2)

    # --- 3. Body frame: forward means "where the nose points" ---
    print("\n--- Body frame ---")
    n, e, d = await get_position(drone)
    await drone.offboard.set_position_ned(PositionNedYaw(n, e, d, 90.0))  # face East
    await asyncio.sleep(6)
    await show(drone, "Turned to face East")

    await drone.offboard.set_velocity_body(VelocityBodyYawspeed(2.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(5)
    await show(drone, "Body forward 2 m/s, 5 s")

    await drone.offboard.set_velocity_body(VelocityBodyYawspeed(0.0, 0.0, 0.0, 0.0))
    await asyncio.sleep(2)

    # --- Finish ---
    await drone.offboard.stop()
    print("\nLanding...")
    await drone.action.land()
    async for armed in drone.telemetry.armed():
        if not armed:
            print("Landed and disarmed")
            break


if __name__ == "__main__":
    asyncio.run(main())
