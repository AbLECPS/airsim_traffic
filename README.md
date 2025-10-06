# Dependencies

You need adk:3.7 and adk:5.1.2 docker images (latest AirSimNH environment for OSS and PA). Should work in any other environment with identical OSS/PA versions.

# Recording traffic with OSS AirSim

    source start_adk3.sh

then run:
    
(delete sim_x/*.npy trajectories)

    python3 traffic_generator.py

parameters like sim/trajectory length is in sim_1/traffic_generator.json
    
Airsim runs in "car" mode, drive car with arrows + space
    
At the end of each drive, the car will stop, and console will ask the following:

    Options: <enter>: accept, <r> restart | <f>: flip car 180 deg | <x/anything_else>: ignore location 

Once the track is accepted/ignored the script loads the next starting location and plays the prevously recorded track(s)

    
# Replaying traffic in OSS AirSimNH:

    source start_adk3.sh

then run

    python3 traffic_replay.py

# Replaying traffic in PA AirSimNH:

    source start_adk512.sh

then run:

    python3 environment_test_pa.py

This script loads up an empty "scene" jsonc to create a client connection and clear static vehicles. Then it loads an updated environment jsonc with env_actors into the same places, then starts replaying recorded traffic trajectories. Also loads the drone and flies to random coordinates (just to test connection/control/sensors)