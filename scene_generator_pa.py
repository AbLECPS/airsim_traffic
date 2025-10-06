import os
import random
import sys
import json, csv
from car_generator import CarGenerator

class SceneGenerator:
    def __init__(self, config_file: str):
        print("Starting SceneGenerator application...")
        self.debug=False
        self.data_dir = "sim_1"
        print(f"data_dir {self.data_dir}")
        try:
            with open(os.path.join(self.data_dir, config_file), 'r') as file:
                config = json.load(file)
            print(config)
            self.car_locations = config.get("car_locations")
            print(f"car_locations {self.car_locations}")
            random_seed = config.get("random_seed")
            print(f"random_seed {random_seed}")
            random.seed(random_seed)
            self.num_cars = config.get("num_cars")
            print(f"num_cars {self.num_cars}")
            self.projectairsim = config.get("projectairsim")
           
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Error loading config file: {e}", file=sys.stderr)
            sys.exit(1)

        self.filename = os.path.join(self.data_dir, self.car_locations)
        
        self.start_locations = []
        with open(self.filename, 'r', newline='') as file:
            csv_reader = csv.reader(file)
            for row in csv_reader:
                self.start_locations.append(row)
        random.shuffle(self.start_locations)
               
        cg_pa = CarGenerator(
            self.data_dir, 
            random_seed, 
            self.start_locations, 
            projectairsim=True
        )
      
        settings_json_pa = cg_pa.generate_cars_pa()
        if settings_json_pa is not None:
            # default path for AirSim
            path = os.path.join("./sim_config", "scene.jsonc")
            with open(path, "w") as file:
                file.write(settings_json_pa)
                print(f"{path} created")
      
            
def main(config_file="traffic_generator.json"):
    SceneGenerator(config_file)
    print("Generation finished.")

if __name__ == '__main__':
    main()