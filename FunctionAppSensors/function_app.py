import json
import azure.functions as func
from azure.identity import DefaultAzureCredential, ManagedIdentityCredential

from ..data.logger_setup import get_logger
from ..data.config import ADT_URL, AZURE_FUNCTIONS_ENVIRONMENT, TABLE_CONN, TABLE_NAME
from .adt_utils import get_client, send_missing_signal_alert, update_property
from .ml_utils import get_flood_prediction
from .slm_utils import get_local_recommendation, get_recommendation
from .table_utils import update_table
from .sensor_utils import extract_sensor_payload
from .table_entity_utils import create_table_entity

logger = get_logger()

TELEMETRY_TWIN_MAP = {
    'DrainLevel_today':  ('DrainSensor1', 'waterLevel'),
    'RoadLevel_today':   ('RoadSensor1', 'waterLevel'),
    'SoilMoisture_today':('SoilSensor1', 'soilMoisture'),
}

def process_sensor_telemetry(client, features):
    for feature_key, (twin_id, property_name) in TELEMETRY_TWIN_MAP.items():
        value = features.get(feature_key)
        if value is not None:
            update_property(client, twin_id, property_name, value)
            logger.info(f"Sent telemetry triggered for twinId {twin_id} and property {property_name}")
            logger.info("================================")
        else:
            # If missing, send alert regarding the specific sensor/type
            send_missing_signal_alert(client, twin_id, True)
            logger.info(f"Sent Missing alert triggered for twinId {twin_id} and property {property_name}")
            logger.info("================================")

def main(event: func.EventHubEvent):
    credential = DefaultAzureCredential() if AZURE_FUNCTIONS_ENVIRONMENT == "Development" else ManagedIdentityCredential()
    client = get_client(ADT_URL, credential)
    logger.info("\n\nFunction triggered ================================\n\n")
    ## print("Function triggered ================================ ******")


    events_data = event.get_body().decode().splitlines()
    for evt_str in events_data:
        data = json.loads(evt_str)
        logger.info(f"Event data received: {evt_str}")

        # Standardize input, check missing
        features, missing_sensors = extract_sensor_payload(data)

        # Always require rainfall and rainfall_tomorrow for ML/table
        if features["Rainfall_today"] is None or features["Rainfall_tomorrow"] is None:
            logger.warning("Rainfall or Rainfall_tomorrow missing – cannot proceed")
            continue

        # Process sensor telemetry and alerts
        process_sensor_telemetry(client, features)

        ml_features = features.copy()
        risk_pred = get_flood_prediction(ml_features, data.get("location", "Unknown"))
        logger.info("\n\n Flood Prediction Done ================================\n\n")

        slm_payload = {**features, **risk_pred}
        user_prompt = json.dumps(slm_payload)
        recommendation = get_recommendation(user_prompt)

        table_entity = create_table_entity(data, features, risk_pred, recommendation)
        update_table(TABLE_CONN, TABLE_NAME, table_entity)

        logger.info(f"\n\nProcessed: ML prediction={risk_pred}, AI reco={recommendation} \n\n")
