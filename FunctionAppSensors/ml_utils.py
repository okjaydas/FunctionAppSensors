import json
import urllib.request
import urllib.error

from FunctionAppSensors.table_utils import get_latest_feature
from data.config import MOCK_ML_RESPONSE, TABLE_CONN, TABLE_NAME, ML_ENDPOINT_classifier, ML_ENDPOINT_Regressor

MOCK_REGRESSOR_RESPONSE = {
    "DrainLevel_tomorrow": 0.68,
    "FloodProbability": 1.00,
    "RoadLevel_tomorrow": 0.10,
    "SoilMoisture_tomorrow": 0.39
}
MOCK_CLASSIFIER_RESPONSE = {
    "FloodRiskLevel": "Severe"
}

def post_json(url, payload):
    body = json.dumps(payload).encode('utf-8')
    headers = {'Content-Type': 'application/json'}
    req = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            return json.loads(resp.read())
    except urllib.error.HTTPError as e:
        detail = e.read().decode()
        raise RuntimeError(f"HTTPError {e.code} for {url}: {detail}")
    except urllib.error.URLError as e:
        raise RuntimeError(f"URLError for {url}: {e.reason}")
    except Exception as e:
        raise RuntimeError(f"Request failed for {url}: {e}")

def get_flood_prediction(features, location):
    if MOCK_ML_RESPONSE:
        reg = MOCK_REGRESSOR_RESPONSE
        clf = MOCK_CLASSIFIER_RESPONSE
    else:
        reg_input = {
            "Rainfall_today": features["Rainfall_today"],
            "DrainLevel_today": features["DrainLevel_today"],
            "RoadLevel_today": features["RoadLevel_today"],
            "SoilMoisture_today": features["SoilMoisture_today"],
            "Rainfall_tomorrow": features["Rainfall_tomorrow"],
        }

        for feature in ['DrainLevel_today', 'RoadLevel_today', 'SoilMoisture_today']:
            if reg_input.get(feature) is None:
                reg_input[feature] = get_latest_feature(TABLE_CONN, TABLE_NAME, location, feature)


        reg = post_json(ML_ENDPOINT_Regressor, reg_input)
        clf_input = reg_input.copy()
        clf_input["FloodProbability"] = reg["FloodProbability"]
        clf = post_json(ML_ENDPOINT_classifier, clf_input)
    return {**reg, **clf}