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
