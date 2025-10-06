#!/bin/bash
xhost +local:root

docker run -it \
           --rm \
	       --gpus all \
           --name airsim_${USER} \
           --network ros_network_${USER} \
           --hostname airsim \
           --entrypoint=/bin/bash \
           -w /host \
           -p 41451:41451 \
           -v "/tmp/.X11-unix:/tmp/.X11-unix:rw" \
           -v $PWD/AirSimNH.sh:/home/airsim_user/ProjectAirSim/packages/hameritt-env-rev/release/v1.9.5/Linux/AirSimNH.sh \
           -v $PWD:/host \
           -e DISPLAY=$DISPLAY \
           -e SDL_VIDEODRIVER=x11 \
           darpaansr.azurecr.io/adk:5.1.2