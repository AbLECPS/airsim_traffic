import threading
from concurrent.futures import ThreadPoolExecutor
import airsim
import os, glob
import numpy as np
import time
import random
import csv
import sys
import json
from pathlib import Path
import uuid
import subprocess
class TrafficReplay:
    def __init__(self, config_file: str):
        print("Starting TrafficReplay application...")
        self.debug=False
        self.data_dir = "sim_1"
        print(f"data_dir {self.data_dir}")
        try:
            with open(os.path.join(self.data_dir, config_file), 'r') as file:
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

        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading config file: {e}", file=sys.stderr)
            sys.exit(1)

        self.filename = os.path.join(self.data_dir, self.car_locations)
        
        self.parking_pose = airsim.Pose()
        self.parking_pose.position = airsim.Vector3r(
                    200.0, 
                    200.0, 
                    -2.0) 
        
        self.car_trajectory = np.empty(shape=(0, 7))

        self.start_locations = []
        with open(self.filename, 'r', newline='') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                self.start_locations.append(row)
        random.shuffle(self.start_locations)


        # --- Thread Initialization ---
        self.executor = ThreadPoolExecutor(max_workers=3)
        loop_thread_future = self.executor.submit(self.replay_traffic)
        airsim_future = self.executor.submit(self.run_airsim)

    def run_airsim(self):   
        try:
            command = ["/home/airsim_user/AirSimNH/AirSimNH.sh"]

            result = subprocess.run(
                command,
                capture_output=True, 
                text=False,           
                check=False           
            )
            
            return result.stdout, result.stderr
        except subprocess.CalledProcessError as e:
            print(f"Script failed with return code {e.returncode}")
            print(f"Stdout: {e.stdout}")
            print(f"Stderr: {e.stderr}")
            raise # Re-raise the exception to be caught by the main program
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            raise
    

    def replay_traffic(self):
        client = self.connect(self.airsim_address)

        try:
            i = 0
            trajectories = 0    
            self.clean_static_cars(client)           
            self.load_trajectories(client, time_offset=0)
                
        except Exception as e:
            print(f"Error in replay_traffic thread: {e}", file=sys.stderr)
        finally:
            print("Replay traffic thread shutting down.")
    
    def connect(self, airsim_address, timeout_s=10):
        client = None
        start_time = time.time()
        
        print(f"[{threading.current_thread().name}] Connecting to AirSim client...")
        
        while time.time() - start_time < timeout_s:
            try:
                client = airsim.CarClient(airsim_address)
                client.confirmConnection()
                print(f"[{threading.current_thread().name}] Connection successful!")
                
                client.enableApiControl(False)
                return client
            except Exception:
                print(f"[{threading.current_thread().name}] Connection failed, retrying...")
                client = None
                time.sleep(1) 
        
        print(f"[{threading.current_thread().name}] Failed to connect after {timeout_s} seconds.")
        return None    

    
    def clean_static_cars(self, client):
        if self.projectairsim:
            # client is 'world'
            simobjects = client.list_objects('.*')
        else:
            simobjects = client.simListSceneObjects()

        for so in simobjects:
            if "Car" in so and all(obj not in so for obj in self.protected_objects):
                client.simDestroyObject(so)
                    
    
    def load_trajectories(self, client, time_offset=0):        
        trajectory_files = glob.glob(os.path.join(self.data_dir, "*.npy"))
        print(f"trajectory_files: {trajectory_files}")
        print(f"time_offset: {time_offset}")
        
        if self.debug:
            simobjects = client.simListSceneObjects()
            print("Controllable vehicles:")
            for so in simobjects:
                if "Traffic_" in so:
                    print(so)
        
        traffic_car_idx=1
        for filename in trajectory_files:
            so=Path(filename).stem
            # # Removing static car
            # client.simDestroyObject(so)
            so=f"Traffic_car_{traffic_car_idx:02d}"
            # client.simSetObjectPose(so, self.parking_pose, teleport=True)
            trajectory_name = str(uuid.uuid4())
            trajectory = np.load(filename)
            if self.debug:
                np.savetxt(f"sim_1/{so}.csv", trajectory, delimiter=",", fmt='%0.2f')
            q = airsim.Quaternionr()
            q.w_val = trajectory[:, 3]
            q.x_val = trajectory[:, 4]
            q.y_val = trajectory[:, 5]
            q.z_val = trajectory[:, 6]
            rpy=[]
            for i in range(len(q.w_val)):
                e=airsim.to_eularian_angles(airsim.Quaternionr(q.z_val[i], q.y_val[i], q.x_val[i], q.w_val[i]))
                rpy.append([e[0], e[2], e[1]])
            rpy=np.array(rpy)
            
            times = np.arange(0, len(trajectory)/25, 1/25)
            client.simAddNEDTrajectory(
                trajectory_name,
                list(times),
                list(trajectory[:, 0]),
                list(trajectory[:, 1]),
                list(trajectory[:, 2]),
                list(rpy[:, 0]),
                list(rpy[:, 1]),
                list(rpy[:, 2]),
            )

            scale = airsim.Vector3r(1, 1, 1)
            init_pose=airsim.Pose()            
            init_pose.position.x_val = trajectory[0, 0]
            init_pose.position.y_val = trajectory[0, 1]
            init_pose.position.z_val = trajectory[0, 2]
            init_pose.orientation.w_val = trajectory[0, 3]
            init_pose.orientation.x_val = trajectory[0, 4]
            init_pose.orientation.y_val = trajectory[0, 5]
            init_pose.orientation.z_val = trajectory[0, 6]
            
            # Moving controllable car (from the edge of the map)
            client.simSetObjectPose(so, init_pose, teleport=True)
            
            # Can't spawn controllable vehicle, has to be already in sim through config.json
            # client.simSpawnObject(trajectory_name, 'vehicle03_Car', init_pose, scale, physics_enabled=False, is_blueprint=False)
            
            
            print(f"Set trajectory for {so} with track {trajectory_name}: {client.simSetEnvActorTrajectory(so, trajectory_name, True, time_offset, 0, 0, 0, 0, 0, 0)}")
            traffic_car_idx+=1
            
def main(config_file="traffic_generator.json"):
    tg = TrafficReplay(config_file)
    tg.executor.shutdown(wait=True)
    print("Application finished.")

if __name__ == '__main__':
    main()