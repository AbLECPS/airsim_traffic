class CarGeneratorResources:    
    DRONE = {    
        "id": "SceneDroneSensors",
        "actors": [
            {
                "type": "robot",
                "name": "Drone1",
                "origin": {
                    "xyz": "0.0 0.0 0.0",
                    "rpy-deg": "0.0 0.0 0.0"
                },
                "robot-config": "robot_quadrotor_fastphysics_sensors.jsonc"
            }
        ],
        "clock": {
            "type": "steppable",
            "step-ns": 3000000,
            "real-time-update-rate": 3000000,
            "pause-on-start": False
        },
        "home-geo-point": {
            "latitude": 47.641468,
            "longitude": -122.140165,
            "altitude": 122.0
        },
        "segmentation": {
            "initialize-ids": True,
            "ignore-existing": False,
            "use-owner-name": True
        },
        "scene-type": "UnrealNative"
    }
    ENVIRONMENT_ACTORS = {
        "environment-actors": []
        }
    
    VEHICLE_TYPES =[
        "env_actor_car_coupe.jsonc",
        "env_actor_car_minivan.jsonc",
        "env_actor_car_shelby.jsonc",
        "env_actor_car_suv2.jsonc",
        "env_actor_car_vehicle01_van.jsonc",
        "env_actor_car_vehicle03_car.jsonc",
        "env_actor_car_vehicle04_truck.jsonc",
        "env_actor_car_vehicle07_car.jsonc",
        "env_actor_car_vehicle08_truck.jsonc",
        "env_actor_car_vehicle09_van.jsonc",
        "env_actor_car_vehicle10_bus.jsonc",
        "env_actor_car_vehicle11_truck.jsonc",
        "env_actor_car_vehicle12_taxi.jsonc",
        "env_actor_car_vehicle13_police.jsonc",

    ]
    
    MATERIAL_TYPES = [
        "env_actor_car_color_blue.jsonc",
        "env_actor_car_color_dark_black.jsonc",
        "env_actor_car_color_dark_blue.jsonc",
        "env_actor_car_color_dark_green.jsonc",
        "env_actor_car_color_green.jsonc",
        "env_actor_car_color_orange.jsonc",
        "env_actor_car_color_purple.jsonc",
        "env_actor_car_color_red.jsonc",
        "env_actor_car_color_silver.jsonc",
        "env_actor_car_color_violet.jsonc",
        "env_actor_car_color_white.jsonc",
        "env_actor_car_color_yellow.jsonc",

    ] 
 