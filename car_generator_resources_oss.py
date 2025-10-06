class CarGeneratorResources:
    SETTINGS={
        "SettingsVersion": 1.2,
        "SimMode": "Car",
        "ViewMode": "SpringArmChase",
        "ClockSpeed": 1.0,    
    }
    
    PHYSXCAR={
        "PhysXCar": {
            "VehicleType": "PhysXCar",
            "AutoCreate": True,
            "X": 0,
            "Y": 0,
            "Z": -1,
            "Yaw": 0
        }
    }
        
    VEHICLE_TYPES =[
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle07_Car/Mesh/SM_vehCar_vehicle07_No_wheel.SM_vehCar_vehicle07_No_wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle07_Car/Mesh/SM_Wheel_Generic_vehCar_vehicle07.SM_Wheel_Generic_vehCar_vehicle07'",
            "DistanceBetweenAxes": 275,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 30,
            "MaterialElementIndex": 3
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/VehicleAdv/SUV/SUV_chassis.SUV_chassis'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/VehicleAdv/SUV/suv_wheel.suv_wheel'",
            "DistanceBetweenAxes": 235,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 35,
            "MaterialElementIndex": 1
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle01_Van/Mesh/SM_vehVan_vehicle01_No_Wheel.SM_vehVan_vehicle01_No_Wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle01_Van/Mesh/SM_Wheel_Generic_vehVan_vehicle01.SM_Wheel_Generic_vehVan_vehicle01'",
            "DistanceBetweenAxes": 310,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 35,
            "MaterialElementIndex": 3
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle13_Car/Mesh/SM_vehCar_vehicle13_No_wheel.SM_vehCar_vehicle13_No_wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle13_Car/Mesh/SM_Wheel_Generic_vehCar_vehicle13.SM_Wheel_Generic_vehCar_vehicle13'",
            "DistanceBetweenAxes": 305,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 30,
            "MaterialElementIndex": 2
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/Game/Shelby/Shelby_chassis.Shelby_chassis'",
            "WheelMesh": "/Script/Engine.StaticMesh'/Game/Shelby/Shelby_wheel.Shelby_wheel'",
            "DistanceBetweenAxes": 380,
            "DistanceBetweenWheels": 200,
            "Scale": 0.6,
            "MaterialElementIndex": 8
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle12_Car/Mesh/SM_vehCar_vehicle12_No_wheel.SM_vehCar_vehicle12_No_wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle12_Car/Mesh/SM_Wheel_Generic_vehCar_vehicle12.SM_Wheel_Generic_vehCar_vehicle12'",
            "DistanceBetweenAxes": 305,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 25,
            "MaterialElementIndex": 1
        },
        {
 
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle02_Car/Mesh/SM_vehCar_vehicle02_No_Wheel.SM_vehCar_vehicle02_No_Wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle02_Car/Mesh/SM_Wheel_Generic_vehCar_vehicle02.SM_Wheel_Generic_vehCar_vehicle02'",
            "DistanceBetweenAxes": 275,
            "DistanceBetweenWheels": 180,
            "ChassisMeshZOffset": 35,
            "MaterialElementIndex": 1
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle06_Car/Mesh/SM_vehCar_vehicle06_No_wheel.SM_vehCar_vehicle06_No_wheel'",
            "WheelMesh": "/Script/Engine.StaticMesh'/AirSim/CitySampleVehicles/vehicle06_Car/Mesh/SM_Wheel_Generic_vehCar_vehicle06.SM_Wheel_Generic_vehCar_vehicle06'",
            "DistanceBetweenAxes": 245,
            "DistanceBetweenWheels": 160,
            "ChassisMeshZOffset": 30,
            "MaterialElementIndex": 2
        },
        {
            "ChassisMesh": "/Script/Engine.StaticMesh'/Game/Shelby/Shelby_chassis.Shelby_chassis'",
            "WheelMesh": "/Script/Engine.StaticMesh'/Game/Shelby/Shelby_wheel.Shelby_wheel'",
            "DistanceBetweenAxes": 380,
            "DistanceBetweenWheels": 200,
            "Scale": 0.6,
            "MaterialElementIndex": 8
        }
    ]
    
    MATERIAL_TYPES = [
        {"MaterialPath": "/Script/Engine.Material'/AirSim/VehicleAdv/SUV/AutomotiveMaterials/Materials/CarPaint/M_Carpaint_blue.M_Carpaint_blue'"},
        {"MaterialPath": "/Script/Engine.Material'/AirSim/VehicleAdv/SUV/AutomotiveMaterials/Materials/CarPaint/M_Carpaint_yellow.M_Carpaint_yellow'"},
        {"MaterialPath": "/Script/Engine.Material'/AirSim/VehicleAdv/SUV/AutomotiveMaterials/Materials/CarPaint/M_Carpaint_red.M_Carpaint_red'"},
        {"MaterialPath": "/Script/Engine.Material'/AirSim/VehicleAdv/SUV/AutomotiveMaterials/Materials/CarPaint/M_Carpaint_orange.M_Carpaint_orange'"},
    ] 
 