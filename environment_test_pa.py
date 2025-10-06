import random, time
import asyncio, subprocess
import os, sys, glob
import math
import json, csv
import uuid
import numpy as np
from pathlib import Path
from projectairsim import ProjectAirSimClient, Drone, World, EnvActor 
from projectairsim.types import Quaternion
from projectairsim.utils import projectairsim_log, quaternion_to_rpy
from concurrent.futures import ThreadPoolExecutor

class EnvTest():
    def __init__(self, data_dir="sim_1", config_file="traffic_generator.json"):       
        self.debug = False
        self.data_dir = data_dir
        print(f"data_dir {data_dir}")
        try:
            with open(os.path.join(data_dir, config_file), 'r') as file:
                config = json.load(file)
            print(config)
            self.sim_time = config.get("sim_time")
            print(f"sim_time {self.sim_time}")
            self.car_locations = config.get("car_locations")
            print(f"car_locations {self.car_locations}")
            self.num_cars = config.get("num_cars")
            print(f"num_cars {self.num_cars}")
            self.projectairsim = config.get("projectairsim")
            print(f"projectairsim {self.projectairsim}")
            self.airsim_address = config.get("airsim_address")
            print(f"airsim_address {self.airsim_address}")
            self.protected_objects = config.get("protected_objects")
            print(f"protected_objects {self.protected_objects}")
            random_seed = config.get("random_seed")
            print(f"random_seed {random_seed}")
            random.seed(random_seed)

        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading config file: {e}", file=sys.stderr)
            sys.exit(1)
        
        self.filename = os.path.join(data_dir, self.car_locations)
        

        start_locations = []
        with open(self.filename, 'r', newline='') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                start_locations.append(row)
        random.shuffle(start_locations)
        
        # --- Thread Initialization ---
        self.executor = ThreadPoolExecutor(max_workers=2)
        client_future = self.executor.submit(self.client_handler, data_dir, start_locations)
        airsim_future = self.executor.submit(self.airsim_handler)
    
    def client_handler(self, data_dir, start_locations):     
        # Create a Project AirSim client
        client = ProjectAirSimClient(address=self.airsim_address)  

        try:
            # Connect to simulation environment
            client.connect()
            
        # logs exception on the console
        except Exception as err:
            projectairsim_log().error(f"Exception occurred: {err}", exc_info=True)
            
        try:
            # Create a World object to interact with the sim world and load a scene to remove static cars
            world = self.load_world(client)
        
            self.load_trajectories(world, client, data_dir, time_offset=time.time_ns())
        
            # Create a Drone object to interact with a drone in the loaded sim world
            drone = Drone(client, world, "Drone1")
            
            # Arming and takeoff
            self.drone_arm_and_takeoff(drone)
            
        # logs exception on the console
        except Exception as err:
            projectairsim_log().error(f"Exception occurred: {err}", exc_info=True)
        
        self.move_drone(drone)
        
    def move_drone(self, drone):
        # Random movement for testing
        while(True):
            v_n = random.randint(-5,5)
            v_e = random.randint(-5,5)
            print(f"Move by {v_n} {v_e}")

            asyncio.run(self.move_by_velocity_z(drone, v_n, v_e, z=-15, duration=3.0)) 
            time.sleep(3.0)
        
    
    def load_world(self, client):
        # Create a World object to interact with the sim world
        world = World(
                client,
                "empty.jsonc", 
                delay_after_load_sec=0, 
                actual_load=True
            )

        self.destroy_static_cars(world)
        
        # Reload sim with env actors
        world = World(
            client,
            "scene.jsonc", 
            delay_after_load_sec=0, 
            actual_load=True
        )
        return world
    
    def drone_arm_and_takeoff(self, drone):
        drone.enable_api_control()
        drone.arm()

        time.sleep(2.0)
        asyncio.run(self.takeoff(drone))
        time.sleep(4.0)
        print(f"Takeoff completed")
    
    def destroy_static_cars(self, world):
        for so in world.list_objects('.*'):
            if "Car_" in so :#and len(so)==6 and "_" not in so:
                if "Traffic" not in so and "Porch" not in so:
                    world.destroy_object(so)
                    if self.debug:
                        print(f"{so} destroyed")                    
                    sys.stdout.flush()  
    
    def airsim_handler(self):
        try:
            command = ["/home/airsim_user/ProjectAirSim/packages/hameritt-env-rev/release/v1.9.5/Linux/AirSimNH.sh"]

            result = subprocess.run(
                command,
                capture_output=True, 
                text=False,           
                check=False           
            )
            print(f"Subprocess started")
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            raise
    
    async def takeoff(self, drone):
        await drone.takeoff_async()
            
             
    async def move_by_velocity(self, drone, v_n, v_e, v_d=0, duration=1, yaw_control_mode=1, yaw_is_rate=False, yaw=0):
        await drone.move_by_velocity_async(
            v_north=v_n, 
            v_east=v_e, 
            v_down=v_d, 
            duration=duration, 
            yaw_control_mode=1, #ForwardOnly
            yaw_is_rate=False, 
            yaw=0
            )
    
    async def move_by_velocity_z(self, drone, v_n, v_e, z=-10, duration=1, yaw_control_mode=1, yaw_is_rate=False, yaw=0):
        await drone.move_by_velocity_z_async(
            v_north=v_n, 
            v_east=v_e, 
            z=z, 
            duration=duration, 
            yaw_control_mode=1, #ForwardOnly
            yaw_is_rate=False, 
            yaw=0
            )
    
    def load_trajectories(self, world, client, data_dir, time_offset=0):        
        trajectory_files = glob.glob(os.path.join(data_dir, "*.npy"))
        print("trajectory_files: ")
        print(*trajectory_files, sep='\n')
        print(f"time_offset: {time_offset}")
        
        traffic_car_idx=1
        for filename in trajectory_files:
            so=Path(filename).stem
            so=f"Traffic_car_{traffic_car_idx:02d}"
            trajectory = np.load(filename)
            if self.debug:
                np.savetxt(f"sim_1/{so}.csv", trajectory, delimiter=",", fmt='%0.2f')         
            self.assign_trajectories(world, client, so, trajectory, time_offset)
            traffic_car_idx+=1
                
    def assign_trajectories(self, world, client, evader_entity, trajectory, time_offset):
        # Create an EnvActor object to interact with the sim world
        env_actor = EnvActor(client, world, evader_entity)
        
        traj_name = str(uuid.uuid4())
        rpy = np.array([[r, p, y] for r, p, y in (quaternion_to_rpy(*q) for q in trajectory[:, 3:7])])
        offset = math.floor(time.time_ns() - time_offset) * 1e-9
        
        times = np.arange(
            0, 
            len(trajectory)/25, 1/25
        )
        times+=offset
        world.import_ned_trajectory(
            traj_name,
            list(times),
            list(trajectory[:, 0]),
            list(trajectory[:, 1]),
            list(trajectory[:, 2]),
            list(rpy[:, 0]),
            list(rpy[:, 1]),
            list(rpy[:, 2]),
        )
        
        env_actor.set_trajectory(traj_name, to_loop=True)
        print("Trajectory set to %s successfully with %s sec offset" % (env_actor, offset))   



def main(args=None):
    et=EnvTest()
    et.executor.shutdown(wait=True)

if __name__ == '__main__':
    main()