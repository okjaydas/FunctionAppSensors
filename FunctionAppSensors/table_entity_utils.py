from datetime import datetime, timezone
import random

def to_utc_datetime(iso_str: str) -> datetime:
    # Parse common ISO forms including 'Z' (Python 3.11+ supports 'Z'; else handle manually)
    # Fallback for 'Z' suffix handling across versions
    if iso_str.endswith("Z"):
        # remove 'Z' and set tzinfo=UTC
        dt = datetime.fromisoformat(iso_str[:-1])
        return dt.replace(tzinfo=timezone.utc)
    return datetime.fromisoformat(iso_str).astimezone(timezone.utc)

def create_table_entity(data, features, risk_pred, recommendation):
    # Decide event time
    if "TelemetryTimestamp" in data and data["TelemetryTimestamp"]:
        event_dt = to_utc_datetime(data["TelemetryTimestamp"])
    else:
        event_dt = datetime.now(timezone.utc)  

    # RowKey as ISO second with Z + 3-digit suffix to avoid collisions
    rowkey = f"{event_dt.strftime('%Y-%m-%dT%H:%M:%S')}Z_{random.randint(0, 999):03d}"


    return {
        "PartitionKey": data.get("location", "Unknown"),
        "RowKey": rowkey,
        "Period": event_dt.strftime("%Y-%m"),
        "TelemetryTimestamp": event_dt.strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "CreatedOn": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%f")[:-3] + "Z",
        "Rainfall_today": features["Rainfall_today"],
        "DrainLevel_today": features.get("DrainLevel_today"),
        "RoadLevel_today": features.get("RoadLevel_today"),
        "SoilMoisture_today": features.get("SoilMoisture_today"),
        "Rainfall_tomorrow": features["Rainfall_tomorrow"],
        "DrainLevel_tomorrow": risk_pred.get("DrainLevel_tomorrow"),
        "RoadLevel_tomorrow": risk_pred.get("RoadLevel_tomorrow"),
        "SoilMoisture_tomorrow": risk_pred.get("SoilMoisture_tomorrow"),
        "FloodProbability": risk_pred.get("FloodProbability"),
        "FloodRiskLevel": risk_pred.get("FloodRiskLevel"),
        "SLMResult": recommendation.get("slm_recommendation"),
        "Action": recommendation.get("action")
    }