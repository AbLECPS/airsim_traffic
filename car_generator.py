import random
import json
import sys, os, glob
import csv
import numpy as np
from car_generator_resources_oss import CarGeneratorResources
from car_generator_resources_pa import CarGeneratorResources as CarGeneratorResources_PA

class CarGenerator:        
    def __init__(self, data_dir, random_seed, start_locations , projectairsim):

        self.data_dir = data_dir
        print(f"data_dir {self.data_dir}")
        random_seed = random_seed
        print(f"random_seed {random_seed}")
        random.seed(random_seed)
        # self.num_cars = num_cars")
        # if self.num_cars < 0:
        #     self.num_cars = len(glob.glob(os.path.join(self.data_dir, "*.npy")))
        # print(f"num_cars {self.num_cars}")
        self.projectairsim = projectairsim
        print(f"projectairsim {self.projectairsim}")
        self.start_locations = start_locations
        self.generate_cars()
        

    def generate_cars(self, debug=False):
        if not self.projectairsim:
            vehicles={}
            settings = {}
            settings.update(CarGeneratorResources.SETTINGS)
            generated_vehicles={}
            generated_vehicles.update(CarGeneratorResources.PHYSXCAR)
            print(f"start_locations # {len(self.start_locations)}")

            for i in range(len(self.start_locations)):
                vt = random.randint(0, len(CarGeneratorResources.VEHICLE_TYPES)-1)
                mt = random.randint(0, len(CarGeneratorResources.MATERIAL_TYPES)-1)
                vehicle_name = f"Traffic_car_{i+1:02d}"
                vehicle={
                    vehicle_name: {
                        "VehicleType": "envcar",
                        "X": float(self.start_locations[i][1]),
                        "Y": float(self.start_locations[i][2]),
                        "Z": float(self.start_locations[i][3]),
                        "Yaw": np.rad2deg(float(self.start_locations[i][6]))
                    }    
                }
                vehicle[vehicle_name].update(CarGeneratorResources.VEHICLE_TYPES[vt])
                vehicle[vehicle_name].update(CarGeneratorResources.MATERIAL_TYPES[mt])
                generated_vehicles.update(vehicle)
                
                        
            vehicles["Vehicles"]=generated_vehicles
            settings.update(vehicles)
            if debug:
                with open(os.path.join(self.data_dir, 'settings.json'), 'w') as f:
                    json.dump(settings, indent=4, fp=f)
            return json.dumps(settings, indent=4)
    
    def generate_cars_pa(self, debug=False):
            settings = {}
            settings.update(CarGeneratorResources_PA.DRONE)
            settings.update(CarGeneratorResources_PA.ENVIRONMENT_ACTORS)
            print(f"start_locations # {len(self.start_locations)}")

            for i in range(len(self.start_locations)):
                vt = random.randint(0, len(CarGeneratorResources_PA.VEHICLE_TYPES)-1)
                mt = random.randint(0, len(CarGeneratorResources_PA.MATERIAL_TYPES)-1)
                vehicle_name = f"Traffic_car_{i+1:02d}"
                vehicle={
                        "type": "env_car",
                        "name": vehicle_name,
                        "origin": {
                            "xyz": f"{float(self.start_locations[i][1]):0.1f} {float(self.start_locations[i][2]):0.1f} {float(self.start_locations[i][3]):0.1f}",
                            "rpy-deg": f"0 0 {np.rad2deg(float(self.start_locations[i][6])):0.1f}"
                        },
                        "env-actor-config": [
                            f"{CarGeneratorResources_PA.VEHICLE_TYPES[vt]}",
                            f"{CarGeneratorResources_PA.MATERIAL_TYPES[mt]}"
                        ]
                    }
                settings["environment-actors"].append(vehicle)
                
                        

            if debug:
                with open(os.path.join(self.data_dir, 'settings.json'), 'w') as f:
                    json.dump(settings, indent=4, fp=f)
            return json.dumps(settings, indent=4)

def main(config_file="sim_1/traffic_generator.json"):
    CarGenerator(config_file)
    print("Application finished.")

if __name__ == '__main__':
    main()