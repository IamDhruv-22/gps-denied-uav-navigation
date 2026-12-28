# GPS-Denied UAV Navigation and Precision Landing

A simulation-first project: a quadcopter that navigates and lands using vision
and inertial sensing when GPS is unavailable. Built on PX4 SITL, Gazebo and
Python (MAVSDK).

## Status
Phase 1 (setup and scripted flights): complete.
Phase 2 (ArUco precision landing): next.

## Phases
1. Setup and scripted flights (done)
2. ArUco-based precision landing (PID control)
3. Visual odometry
4. EKF sensor fusion
5. GPS-loss failover
6. Evaluation and report

## Tech stack
PX4 Autopilot, Gazebo, MAVSDK-Python (`mavsdk-grpc`), Python, OpenCV (from Phase 2), Matplotlib

## Demo
Demo video: (link coming)

![Square flight telemetry](results/phase1_square_flight.png)

## What works so far
| Script | What it does |
|---|---|
| `src/01_takeoff_land.py` | Arm, take off, hover, land |
| `src/02_offboard_ned.py` | Position and velocity control in the NED and body frames |
| `src/03_square.py` | Fly a 10 m square with arrival checks |
| `src/04_log_flight.py` | Fly the square while logging telemetry to CSV |
| `scripts/plot_flight.py` | Plot a flight log (path, altitude, attitude, yaw) |

## Quick start
Tested on Windows 11 + WSL2 (Ubuntu 22.04). Full setup notes are in
[docs/setup.md](docs/setup.md), and coordinate frame notes in
[docs/frames.md](docs/frames.md).

    # terminal 1: simulator (QGroundControl optional but recommended)
    ./scripts/start_sim.sh

    # terminal 2: your code
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    python src/03_square.py

## License
MIT
