# Phase 1: Setup and scripted flights

Status: complete

## What was built
- Development environment: Windows 11, WSL2 (Ubuntu 22.04), PX4 SITL with the
  Gazebo simulator, QGroundControl on Windows
- Python flight scripts using MAVSDK (`mavsdk-grpc`):
  - arm, take off, hover, land
  - offboard control with position and velocity setpoints in the NED and body frames
  - a 10 m square path with distance-based arrival checks
  - telemetry logging to CSV at 5 Hz, plus a plotting script
- A shared helper module (`src/common.py`) used by the square script

## Results
- The square flight finishes close to its start point.
- Corners are overshot by about 2 m, because the script moves to the next
  waypoint as soon as the drone is within 0.5 m while it is still moving fast.
  This is the baseline that later phases will try to beat.
- Altitude is held within about 0.1 m of the 5 m target.

## What broke and how it was fixed
- **`mavsdk` v4 changed its API.** The original script failed with a TypeError.
  Fixed by switching to `mavsdk-grpc`, the maintained package for the old API.
- **"No connection to the GCS" blocked arming.** Fixed by running
  QGroundControl alongside the simulator.
- **The simulated battery reported no data**, so the battery columns in the CSV
  are empty. The plot shows yaw instead.
- **Long pasted scripts were cut off in the terminal.** Fixed by creating files
  with `nano` instead of long `cat` heredocs.

## What I learned
- How PX4, MAVLink, MAVSDK and a ground station fit together
- NED versus body frames, and why altitude is negative in NED
- Why position setpoints must be sent before offboard mode starts
- Why scripts should check "have I arrived?" rather than sleeping for a fixed time
- Pinning dependency versions in `requirements.txt` prevents surprise breakages

## Next
Phase 2: ArUco-based precision landing with a camera and PID control.
