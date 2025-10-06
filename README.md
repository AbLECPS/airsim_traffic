# Dependencies

You need adk:3.7 and adk:5.1.2 docker images (latest AirSimNH environment for OSS and PA)

# Recording traffic with OSS AirSim

    source start_adk3.sh

run:
    
(delete sim_x/*.npy trajectories)

    python3 traffic_generator.py

parameters like sim/trajectory lenght is in sim_1/traffic_generator.json
    
drive car with arrows+space
    
At the end of each drive car will stop, and console will ask the following:

    Options: <enter>: accept, <r> restart | <f>: flip car 180 deg | <x/anything_else>: ignore location 

Once the track is accepted/ignored the script loads the next starting location and plays the prevously recorded track(s)

    
# Replaying traffic in OSS AirSimNH:

source start_adk3.sh

run:

    python3 traffic_replay.py

# Replaying traffic in PA AirSimNH:

    source start_adk512.sh

run:

    python3 environment_test_pa.py