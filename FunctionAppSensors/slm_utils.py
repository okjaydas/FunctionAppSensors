import json
import os
import requests
from azure.ai.inference import ChatCompletionsClient
from azure.core.credentials import AzureKeyCredential

from data.config import AZURE_INFERENCE_CREDENTIAL, MOCK_SLM_RESPONSE, SLM_ENDPOINT

def get_mock_recommendation(user_prompt):
    try:
        input_data = json.loads(user_prompt)
        flood_risk = input_data.get('FloodRiskLevel', 'LOW')
        
        mock_responses = {
            'HIGH': {
                "slm_recommendation": "URGENT: High flood risk detected. Immediate evacuation recommended. Emergency services have been notified. Ensure drains are clear and sandbags are in place.",
                "action": "EVACUATE"
            },
            'MEDIUM': {
                "slm_recommendation": "ALERT: Medium flood risk. Monitor water levels closely. Have emergency supplies ready. Clear any blocked drains.",
                "action": "PREPARE"
            },
            'LOW': {
                "slm_recommendation": "NOTICE: Low flood risk. Normal operations can continue. Regular monitoring in place.",
                "action": "MONITOR"
            }
        }
        return mock_responses.get(flood_risk, mock_responses['LOW'])
    except json.JSONDecodeError:
        return {
            "slm_recommendation": "Mock response for development: Standard monitoring advised.",
            "action": "MONITOR"
        }

def get_recommendation(user_prompt):
    # Return mock data if in development environment
    if MOCK_SLM_RESPONSE:
        return get_mock_recommendation(user_prompt)

    client = ChatCompletionsClient(
        endpoint=SLM_ENDPOINT,
        credential=AzureKeyCredential(AZURE_INFERENCE_CREDENTIAL),
    )

    payload = {
        "messages": [
            {
            "role": "system",
            "content": "You are an expert Flood Risk Assessment System. Your sole function is to process the provided input data and output a single JSON object.\n\n**STRICT OUTPUT INSTRUCTIONS:**\n1.  **Your entire response MUST be ONLY the JSON object.** Do not include any text, markdown formatting (like ```json), explanations, preambles, or conversational filler before or after the JSON.\n2.  The JSON object MUST strictly adhere to the provided schema below.\n3.  The 'slm_recommendation' field MUST be exactly **two complete sentences**.\n4.  The 'action' field MUST be a single, non-hyphenated, actionable **verb** (e.g., EVACUATE, MONITOR, PREPARE, SECURE, REPORT).\n\n**JSON Schema:**\n{\n  \"type\": \"object\",\n  \"properties\": {\n    \"slm_recommendation\": {\n      \"type\": \"string\",\n      \"description\": \"The main recommendation about flood risk based on input data in 2 sentences\"\n    },\n    \"action\": {\n      \"type\": \"string\",\n      \"description\": \"A short one word, actionable step the user should perform\",\n      \"maxLength\": 15\n    }\n  },\n  \"required\": [\n    \"slm_recommendation\",\n    \"action\"\n  ]\n}\n\n**Example Input Data to Process:**\nFloodProbability=float 0 to 1\nFloodRiskLevel=String\nRoadLevel_today=float 0 to 1\nSoilMoisture_today=float 0 to 1\nDrainLevel_today=float 0 to 1\nRainfall_tomorrow=in mm\nDrainLevel_tomorrow=float 0 to 1\nRoadLevel_tomorrow=float 0 to 1\nSoilMoisture_tomorrow=float 0 to 1\nRainfall=in mm\n\nAssess flood risk and recommend actions:"
            },
            {"role": "user", "content": user_prompt}
        ]
    }

    model_info = client.get_model_info()
    print("Model name:", model_info.model_name)
    print("Model type:", model_info.model_type)
    print("Model provider name:", model_info.model_provider_name)

    try:
        response = client.complete(payload)
        content = response.choices[0].message.content

        # If response is JSON, parse it
        rec_dict = json.loads(content)
    except Exception:
        rec_dict = {"slm_recommendation": content, "action": None}

    return {
        "slm_recommendation": rec_dict.get("slm_recommendation"),
        "action": rec_dict.get("action")
    }


def get_local_recommendation(user_prompt):
    local_endpoint = os.getenv("LOCAL_SLM_ENDPOINT", SLM_ENDPOINT)
    if not local_endpoint:
        raise ValueError("No local SLM endpoint configured. Set LOCAL_SLM_ENDPOINT or SLM_ENDPOINT.")

    headers = {"Content-Type": "application/json"}
    payload = {"messages": [{"role": "user", "content": user_prompt}]}

    try:
        resp = requests.post(local_endpoint, json=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()

        # Try to extract textual content from common response shapes
        content = None
        if isinstance(data, dict):
            if "choices" in data and isinstance(data["choices"], list) and data["choices"]:
                # Chat-style: choices[0].message.content
                choice = data["choices"][0]
                content = None
                if isinstance(choice, dict):
                    content = (choice.get("message", {}) or {}).get("content") or choice.get("text")
            elif "message" in data:
                content = (data.get("message") or {}).get("content") or data.get("content")
            elif "slm_recommendation" in data:
                return {"slm_recommendation": data.get("slm_recommendation"), "action": data.get("action")}
            else:
                # Unknown dict shape: stringify
                content = json.dumps(data)
        else:
            content = str(data)

        # If we have content, try to parse JSON string responses
        try:
            rec_dict = json.loads(content) if content is not None else {"slm_recommendation": None, "action": None}
        except Exception:
            rec_dict = {"slm_recommendation": content, "action": None}

    except Exception as e:
        # Return a safe message describing the failure
        rec_dict = {"slm_recommendation": f"Local request failed: {str(e)}", "action": None}

    return {"slm_recommendation": rec_dict.get("slm_recommendation"), "action": rec_dict.get("action")}
