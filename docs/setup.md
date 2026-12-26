# Setup notes

Tested on: Windows 11 + WSL2, Ubuntu 22.04, NVIDIA RTX 4060.

## WSL configuration
`C:\Users\<user>\.wslconfig`:

    [wsl2]
    memory=10GB
    processors=8
    swap=8GB
    networkingMode=mirrored

## PX4 install
PX4-Autopilot is cloned in the home folder, outside this repository:

    cd ~
    git clone https://github.com/PX4/PX4-Autopilot.git --recursive
    bash ./PX4-Autopilot/Tools/setup/ubuntu.sh

Then restart WSL (`wsl --shutdown` from PowerShell).

## Running the simulator
Start PX4 SITL with Gazebo and the x500 quadcopter:

    ./scripts/start_sim.sh

## QGroundControl
QGroundControl is installed on Windows (not inside WSL). With
`networkingMode=mirrored` it connects to PX4 SITL automatically on UDP 14550.
Code-based control (MAVSDK) uses UDP 14540.

## Python environment
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Uses `mavsdk-grpc` (imported as `mavsdk_grpc`), the maintained package for the
gRPC-based MAVSDK-Python API.

## First flight script
With the simulator running (`./scripts/start_sim.sh`), run:

    python src/01_takeoff_land.py

The drone arms, takes off to 5 m, hovers for 10 seconds and lands.
