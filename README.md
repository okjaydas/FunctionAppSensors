# Flood Prediction Function App

This Azure Function App processes sensor data to predict flood risks and provide recommendations using Azure Digital Twins and ML services.

## Prerequisites

- Python 3.x
- Node.js (for Azure Functions Core Tools)
- Azure CLI
- Azure subscription
- powershell

## Environment Setup

### 1. Python Virtual Environment

```powershell
# Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Update requirements file (if needed)
pip freeze > requirements.txt
```

### 2. Azure Functions Core Tools

```powershell
# Install Azure Functions Core Tools
npm i -g azure-functions-core-tools@4 --unsafe-perm true

# Verify installation
func --version
```

## Azure Configuration

### Previous Configuration
```powershell
# Legacy tenant configuration
az login --tenant ff3f2e99-6e63-4569-a366-787558316cfe
```

### Current Configuration

```powershell
# Current Azure subscription: b92ade2c-6780-46a1-95d9-374f88908c6f
# Tenant ID (from Entra/Directory): bea8cd9b-01db-4092-8ada-01054e3ee472

# Login to Azure
az login --tenant bea8cd9b-01db-4092-8ada-01054e3ee472
```

## Running the Function App

1. Navigate to the project directory:
```powershell
cd .\code\bestAlgoQuestions\python\FunctionAppSensors
```

2. Activate the virtual environment and start the function:
```powershell
.\.venv\Scripts\Activate.ps1
func start
```

## Testing with IoT Hub Messages

### Configure Azure CLI
```powershell
az config set extension.use_dynamic_install=yes_without_prompt
```

### Sample Test Messages

1. Water Level Test:
```powershell
az iot device send-d2c-message --hub-name iothubsimulatorforcollege --device-id MyCityBlockDigitalTwin --data '{"waterLevel":7.5}'
```

2. Drain Level Test:
```powershell
az iot device send-d2c-message --hub-name iothubsimulatorforcollege --device-id MyCityBlockDigitalTwin --data '{"DrainLevel":7.5}'
```

3. Combined Sensor Data (Legacy):
```powershell
az iot device send-d2c-message --hub-name iothubsimulatorforcollege --device-id MyCityBlockDigitalTwin --data '{"location": "Bangalore", "DrainLevel":7.5, "Rainfall":23.2, "Rainfall_tomorrow": 750.0, "SoilMoisture":56.8, "Temperature":26.1, "deviceId":"combined-sensor","TelemetryTimestamp":"2025-09-15T06:30:00Z"}'
```

4. Combined Sensor Data (Current):
```powershell
az iot device send-d2c-message --hub-name iothubsimulator-flood --device-id combined-sensor --data '{"location": "Bangalore", "RoadLevel":0.4, "DrainLevel":0.2, "Rainfall":23.2, "Rainfall_tomorrow": 750.0, "SoilMoisture":0.3, "Temperature":26.1, "deviceId":"combined-sensor","TelemetryTimestamp":"2025-09-15T06:30:00Z"}'

az iot device send-d2c-message --hub-name iothubsimulator-flood --device-id combined-sensor --data '{"location": "Bangalore", "RoadLevel":0.4, "DrainLevel":0.2, "Rainfall":23.2, "Rainfall_tomorrow": 750.0, "Temperature":26.1, "deviceId":"combined-sensor","TelemetryTimestamp":"2025-09-15T06:30:00Z"}'
```

## Notes

- Azure model fine-tuning is region-restricted. Supported regions:
  - eastus2
  - eastus
  - southcentralus
  - northcentralus
  - westus
  - westus3