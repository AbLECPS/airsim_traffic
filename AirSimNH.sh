#!/bin/sh
UE_TRUE_SCRIPT_NAME=$(echo \"$0\" | xargs readlink -f)
UE_PROJECT_ROOT=$(dirname "$UE_TRUE_SCRIPT_NAME")
chmod +x "$UE_PROJECT_ROOT/AirSimNH/Binaries/Linux/AirSimNH"
# "$UE_PROJECT_ROOT/AirSimNH/Binaries/Linux/AirSimNH" AirSimNH -RenderOffScreen -ResX=640 -ResY=480 "$@" 
"$UE_PROJECT_ROOT/AirSimNH/Binaries/Linux/AirSimNH" AirSimNH -windowed -ResX=1280 -ResY=720 "$@" 
