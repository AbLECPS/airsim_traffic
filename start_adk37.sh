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
           -v $PWD:/host \
           -v $PWD/GameUserSettings.ini:/home/airsim_user/AirSimNH/AirSimNH/Saved/Config/Linux/GameUserSettings.ini \
           -v $PWD/settings.adk37.json:/home/airsim_user/Documents/AirSim/settings.json \
           -e DISPLAY=$DISPLAY \
           -e SDL_VIDEODRIVER=x11 \
           darpaansr.azurecr.io/adk:3.7 "$@"
