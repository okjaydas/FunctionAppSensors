import os

ADT_URL = os.environ["ADT_URL"] 
TABLE_CONN = os.environ.get("TABLE_CONN")
TABLE_NAME = os.environ.get("TABLE_NAME", "processedflooddatatable")
ML_ENDPOINT_Regressor = os.environ.get("ML_ENDPOINT_Regressor")
ML_ENDPOINT_classifier = os.environ.get("ML_ENDPOINT_classifier")
SLM_ENDPOINT = os.environ.get("SLM_ENDPOINT")
MOCK_ML_RESPONSE = os.environ.get("MOCK_ML_RESPONSE", "False").lower() == "true"
MOCK_SLM_RESPONSE = os.environ.get("MOCK_SLM_RESPONSE", "False").lower() == "true"

AZURE_FUNCTIONS_ENVIRONMENT = os.getenv("AZURE_FUNCTIONS_ENVIRONMENT", "Production")
AZURE_INFERENCE_CREDENTIAL = os.getenv("AZURE_INFERENCE_CREDENTIAL", '')
