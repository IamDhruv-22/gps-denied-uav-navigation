# Coordinate frames used in this project

## NED (local frame, origin at takeoff point)
- X = North, Y = East, Z = Down
- Altitude of 5 m above ground is z = -5

## Body frame (attached to the drone)
- X = forward (nose), Y = right, Z = down
- "Forward" follows the drone's heading (yaw)

## Offboard setpoints (MAVSDK)
| Command | Frame | Meaning |
|---|---|---|
| PositionNedYaw(n, e, d, yaw) | NED | go to this point |
| VelocityNedYaw(vn, ve, vd, yaw) | NED | move at this velocity |
| VelocityBodyYawspeed(fwd, right, down, yawrate) | Body | move relative to the nose |

PX4 requires a setpoint to be sent before offboard mode starts.

## Waypoint flight (square path)
`src/03_square.py` sends position setpoints and checks arrival by computing the
distance between the target and the current NED position. A leg counts as
finished when the drone is within 0.5 m of the target (or after a 30 s timeout).
Yaw is set per leg (0 = North, 90 = East, 180 = South, 270 = West).
