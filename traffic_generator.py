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
from car_generator import CarGenerator

class TrafficGenerator:
    def __init__(self, config_file: str, data_dir: str):
        print("Starting TrafficGenerator application...")
        self.debug=False
        self.data_dir = data_dir
        print(f"data_dir {self.data_dir}")
        try:
            with open(os.path.join(self.data_dir, config_file), 'r') as file:
                config = json.load(file)
            print(config)
            self.sim_time = config.get("sim_time")
            print(f"sim_time {self.sim_time}")
            self.protected_objects = config.get("protected_objects")
            print(f"protected_objects {self.protected_objects}")
            self.car_locations = config.get("car_locations")
            print(f"car_locations {self.car_locations}")
            random_seed = config.get("random_seed")
            print(f"random_seed {random_seed}")
            random.seed(random_seed)
            self.num_cars = config.get("num_cars")
            print(f"num_cars {self.num_cars}")
            self.projectairsim = config.get("projectairsim")
            print(f"projectairsim {self.projectairsim}")
            self.airsim_address = config.get("airsim_address")
            print(f"airsim_address {self.airsim_address}")

        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading config file: {e}", file=sys.stderr)
            sys.exit(1)

        self.filename = os.path.join(self.data_dir, self.car_locations)
        
        self.parking_pose = airsim.Pose()
        self.parking_pose.position = airsim.Vector3r(
                    -435.0, 
                    0.0, 
                    -10.0) 

        # --- Synchronization and Shared State ---
        self.record = False
        self.lock = threading.Lock()
        self.running = True
        self.user_input = None
        self.is_waiting_for_input = False
        self.sync_cv = threading.Condition(self.lock)
        
        self.car_trajectory = np.empty(shape=(0, 7))

        self.start_locations = []
        with open(self.filename, 'r', newline='') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                self.start_locations.append(row)
        random.shuffle(self.start_locations)

        cg = CarGenerator(
            self.data_dir, 
            random_seed, 
            self.start_locations, 
            projectairsim=False
        )
        cg_pa = CarGenerator(
            self.data_dir, 
            random_seed, 
            self.start_locations, 
            projectairsim=True
        )
        # OSS:
        settings_json = cg.generate_cars()
        if settings_json is not None:
            # default path for AirSim
            with open("/home/airsim_user/Documents/AirSim/settings.json", "w") as file:
                file.write(settings_json)
        # PA:
        settings_json_pa = cg_pa.generate_cars()
        if settings_json_pa is not None:
            # default path for AirSim
            with open(os.path.join("./sim_config", "scene.jsonc"), "w") as file:
                file.write(settings_json_pa)
        
        # --- Thread Initialization ---
        self.executor = ThreadPoolExecutor(max_workers=3)
        input_thread_future = self.executor.submit(self.input_handler)
        loop_thread_future = self.executor.submit(self.record_traffic)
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
    
    def input_handler(self):
        while self.running:
            with self.sync_cv:
                self.sync_cv.wait_for(lambda: self.is_waiting_for_input or not self.running)
            
            if not self.running:
                break
                
            try:
                user_input = input("Options: <enter>: accept, <r> restart | <f>: flip car 180 deg | <x/anything_else>: ignore location ").lower().strip()
                with self.sync_cv:
                    self.user_input = user_input
                    self.is_waiting_for_input = False
                    self.sync_cv.notify()
            except EOFError:
                print("End of input stream detected.")
                with self.sync_cv:
                    self.running = False
                    self.sync_cv.notify()
                break

    def record_traffic(self):
        client = self.connect(self.airsim_address)
        self.clean_static_cars(client)

        try:
            i = 0
            trajectories = 0
            while i < len(self.start_locations) and self.running:                
                # self.load_trajectories(client, time_offset=time.time())
                # self.load_trajectories(client, time_offset=client.getCarState().timestamp)
                self.load_trajectories(client, time_offset=0)
                
                so=f"Traffic_car_{i+1:02d}"
                client.simSetObjectPose(so, self.parking_pose, teleport=True)
                print(f"{so} teleported to parking position.")
                
                print(f"Starting trajectory for location: {self.start_locations[i]}")
                _position = airsim.Vector3r(
                    float(self.start_locations[i][1]), float(self.start_locations[i][2]), float(self.start_locations[i][3])) 
                _orientation=airsim.to_quaternion(
                    float(self.start_locations[i][4]), float(self.start_locations[i][5]), float(self.start_locations[i][6]))
                _pose = airsim.Pose(_position, _orientation)
                client.simSetVehiclePose(_pose, ignore_collision=True)
                
                with self.lock:
                    self.record = True

                start_time = time.time()
            
                while self.running:
                    self.odom_polling_internal(client)
                    time.sleep(1/25)
                    
                    with self.sync_cv:
                        if time.time() - start_time >= self.sim_time:
                            break 
                
                with self.lock:
                    self.record = False

                client.enableApiControl(True)                
                car_controls = airsim.CarControls()
                car_controls.throttle = 0.0
                car_controls.brake = 1.0
                client.setCarControls(car_controls)

                with self.sync_cv:
                    self.is_waiting_for_input = True
                    self.sync_cv.notify()
                    self.sync_cv.wait_for(lambda: not self.is_waiting_for_input or not self.running)
                
                if not self.running:
                    break
                
                user_input = self.user_input
                if user_input in [""]:
                    np.save(os.path.join(self.data_dir, f"{so}"), self.car_trajectory)
                    trajectories += 1
                    i += 1
                elif user_input in ["r"]:
                    print(f"Restarting {i}.")
                elif user_input in ["f"]:
                    print(f"Rotating car and restarting {i}.")                    
                    with self.lock:
                        self.start_locations[i][6] = float(self.start_locations[i][6]) + np.pi                    
                else:
                    print(f"Ignoring {i}.")
                    i += 1
                time.sleep(1)
                client.enableApiControl(False)
                with self.lock:
                    self.car_trajectory = np.empty(shape=(0, 7))
        
        except Exception as e:
            print(f"Error in record_traffic thread: {e}", file=sys.stderr)
        finally:
            with self.sync_cv:
                self.running = False
                self.sync_cv.notify_all()
            print("Record traffic thread shutting down.")
    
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

    def odom_polling_internal(self, client):
        dronePosition = client.simGetVehiclePose("PhysXCar")
        odom = np.array([dronePosition.position.x_val, 
                        dronePosition.position.y_val, 
                        dronePosition.position.z_val,
                        dronePosition.orientation.w_val, 
                        dronePosition.orientation.x_val, 
                        dronePosition.orientation.y_val,
                        dronePosition.orientation.z_val])
        with self.lock:                
            if self.record:
                self.car_trajectory = np.append(self.car_trajectory, [odom], axis=0)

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
            
            print(f"Set trajectory for {so} with track {trajectory_name}: {client.simSetEnvActorTrajectory(so, trajectory_name, True, time_offset, 0, 0, 0, 0, 0, 0)}")
            traffic_car_idx+=1
    
    def clean_static_cars(self, client):
        print("Cleaning static cars...")
        if self.projectairsim:
            # client is 'world'
            simobjects = client.list_objects('.*')
        else:
            simobjects = client.simListSceneObjects()

        for so in simobjects:
            if "Car" in so and all(obj not in so for obj in self.protected_objects):
                client.simDestroyObject(so)
            
def main(config_file="traffic_generator.json", data_dir="sim_1"):
    tg = TrafficGenerator(config_file, data_dir)
    tg.executor.shutdown(wait=True)
    print("Generation finished.")

if __name__ == '__main__':
    main()