import datetime
from azure.digitaltwins.core import DigitalTwinsClient

def get_client(adt_url, credential):
    return DigitalTwinsClient(adt_url, credential)

def update_last_updated(client, twin_id, utc_time):
    patch = [{
        "op": "replace",
        "path": "/lastUpdated",
        "value": utc_time
    }]
    client.update_digital_twin(twin_id, patch)

def update_property(client, twin_id, prop, value):
    if value is not None:
        patch = [{
            "op": "replace",
            "path": f"/{prop}",
            "value": value
        },
        {
            "op": "replace",
            "path": "/missingSignal",
            "value": False
        }]
        client.update_digital_twin(twin_id, patch)
        current_utc_time = datetime.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"
        update_last_updated(client, twin_id, current_utc_time)

def send_missing_signal_alert(client, twin_id, is_missing):
    patch = [{
        "op": "replace",
        "path": "/missingSignal",
        "value": is_missing
    }]
    client.update_digital_twin(twin_id, patch)
