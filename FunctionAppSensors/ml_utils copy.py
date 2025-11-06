import urllib.request
import json

def get_flood_risk(ml_endpoint, features_dict):
    data = {
        "input_data": {
            "columns": [
                "RowKey",
                "Created_on",
                "Rainfall_today",
                "DrainLevel_today",
                "RoadLevel_today",
                "SoilMoisture_today",
                "Rainfall_tomorrow",
                "location",
                "date",
                "RoadLevel_tomorrow",
                "SoilMoisture_tomorrow",
                "FloodProbability",
                "FloodRiskLevel",
                "EventSeverity",
                "AlertLevel"
            ],
            "index": [0],
            "data": [
                [
                    "2025-10-25T12:00:00",
                    "2025-10-25T12:00:00",
                    120.0,
                    3.4,
                    2.1,
                    44.2,
                    80.4,
                    "Delhi",
                    "2025-10-26",
                    2.4,
                    41.5,
                    None,
                    None,
                    None,
                    None
                ]
            ]
        }
    }

    body = str.encode(json.dumps(data))

    url = 'https://flood-analysis-drain-level.eastus2.inference.ml.azure.com/score'

    api_key = 'aa'
    if not api_key:
        raise Exception("A key should be provided to invoke the endpoint")


    headers = {'Content-Type':'application/json', 'Accept': 'application/json', 'Authorization':('Bearer '+ api_key)}

    req = urllib.request.Request(url, body, headers)

    try:
        response = urllib.request.urlopen(req)

        result = response.read()
        print(result)
    except urllib.error.HTTPError as error:
        print("The request failed with status code: " + str(error.code))

        # Print the headers - they include the requert ID and the timestamp, which are useful for debugging the failure
        print(error.info())
        print(error.read().decode("utf8", 'ignore'))

#### get_flood_risk("", {})

def get_flood_risk1(ml_endpoint, features_dict):
    # resp = requests.post(ml_endpoint, json=features_dict, timeout=8)
    # resp.raise_for_status()
    # return resp.json()

    # Simulated response for testing without actual ML endpoint
    risk_pred = {
        "DrainLevel_tomorrow": 8.2,
        "RoadLevel_tomorrow": 3.1,
        "SoilMoisture_tomorrow": 65.7,
        "FloodProbability": 0.67,
        "FloodRiskLevel": "HIGH",
        "EventSeverity": "Severe",
        "AlertLevel": "RED"
    }
    
    return risk_pred
