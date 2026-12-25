#!/bin/bash
# Start PX4 SITL with Gazebo and the x500 quadcopter
cd ~/PX4-Autopilot || exit 1
make px4_sitl gz_x500
