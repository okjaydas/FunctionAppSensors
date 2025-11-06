def extract_sensor_payload(data):
    """
    Standardizes raw event/input dict to expected ML/ADT/Table fields.
    Returns dict and list of missing keys (only for sensor fields).
    """
    payload = {
        "Rainfall_today": data.get("Rainfall"),   # required
        "Rainfall_tomorrow": data.get("Rainfall_tomorrow"),  # required
        "DrainLevel_today": data.get("DrainLevel"),
        "RoadLevel_today": data.get("RoadLevel"),
        "SoilMoisture_today": data.get("SoilMoisture")
    }
    missing_sensors = []
    for key in ["DrainLevel_today", "RoadLevel_today", "SoilMoisture_today"]:
        if payload[key] is None:
            missing_sensors.append(key)
    return payload, missing_sensors

def simulate_sensors():  # Optional for dev/test only
    import random
    return {
        "Rainfall_today": round(random.uniform(0, 100), 1),
        "Rainfall_tomorrow": round(random.uniform(0, 100), 1),
        "DrainLevel_today": round(random.uniform(50, 200), 1),
        "RoadLevel_today": round(random.uniform(0, 50), 1),
        "SoilMoisture_today": round(random.uniform(15, 95), 1),
    }
