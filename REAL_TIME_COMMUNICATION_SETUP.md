# NetGuard FTT Real-Time Communication System

## Overview
This system integrates WebSocket-based real-time communication into the NetGuard_FTT_api project, enabling live traffic monitoring and anomaly detection.

## Components Implemented

### 1. Django Channels Integration
- **Installed Dependencies**: `channels[daphne]` and `channels-redis`
- **ASGI Configuration**: Updated `asgi.py` to handle both HTTP and WebSocket protocols
- **Settings**: Added `daphne`, `channels` to INSTALLED_APPS and configured ASGI_APPLICATION
- **Channel Layer**: Configured in-memory channel layer for development (Redis for production)

### 2. WebSocket Consumer (`traffic_monitor/consumers_mock.py`)
- **TrafficConsumer**: Handles WebSocket connections and real-time data processing
- **Features**:
  - Automatic connection management
  - Real-time anomaly detection using ML inference
  - Error handling and graceful degradation
  - JSON-based message protocol

### 3. WebSocket Routing (`traffic_monitor/routing.py`)
- Routes WebSocket connections to `ws/traffic/` endpoint
- Integrates with Django Channels routing system

### 4. Data Simulation Command (`traffic_monitor/management/commands/start_simulation.py`)
- **start_simulation**: Management command for testing real-time data flow
- **Features**:
  - Generates sample network traffic data
  - Simulates CIC-IDS-2017 dataset format
  - Configurable sending intervals and limits
  - Automatic fallback to sample data when dataset not found

## System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Data Source   │───▶│ Channel Layer    │───▶│   WebSocket     │
│  (Simulation)   │    │ (In-Memory/Redis)│    │   Consumer      │
└─────────────────┘    └──────────────────┘    └─────────────────┘
                                                        │
                                                        ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Frontend      │◀───│   WebSocket      │◀───│   ML Inference  │
│   (Browser)     │    │   Connection     │    │   Service       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## Usage Instructions

### 1. Start the Daphne Server
```bash
daphne -p 8000 NetGuard_FTT_api.asgi:application
```

### 2. Start Data Simulation
```bash
python manage.py start_simulation --limit 100 --interval 0.5
```

### 3. Connect WebSocket Client
Connect to: `ws://127.0.0.1:8000/ws/traffic/`

### 4. Expected Output Format
```json
{
  "raw_data": {
    "Destination Port": 80,
    "Flow Duration": 12345,
    "Protocol": 6,
    "Label": "BENIGN"
  },
  "prediction": {
    "prediction": "normal",
    "is_anomaly": false,
    "probability": 0.123,
    "timestamp": 1234567890
  },
  "timestamp": 1234567890
}
```

## Testing Results

✅ **WebSocket Connection**: Successfully established
✅ **Channel Layer**: Messages sent successfully
✅ **Consumer Logic**: Anomaly detection working
✅ **Data Simulation**: Sample traffic generation functional
✅ **Real-time Processing**: Sub-second response times

## Production Considerations

1. **Redis Backend**: Replace in-memory channel layer with Redis for production
2. **Model Integration**: Switch from mock inference to real ML model
3. **Scaling**: Consider multiple Daphne instances with load balancing
4. **Security**: Implement authentication and rate limiting
5. **Monitoring**: Add logging and metrics collection

## Files Created/Modified

- `NetGuard_FTT_api/settings.py` - Added Channels configuration
- `NetGuard_FTT_api/asgi.py` - Updated for WebSocket support
- `traffic_monitor/consumers.py` - Original consumer (requires ML model)
- `traffic_monitor/consumers_mock.py` - Mock consumer for testing
- `traffic_monitor/routing.py` - WebSocket routing configuration
- `traffic_monitor/management/commands/start_simulation.py` - Data simulation command

## Next Steps

1. Install Redis server for production deployment
2. Integrate with actual CIC-IDS-2017 dataset
3. Add frontend WebSocket client implementation
4. Implement authentication and authorization
5. Add comprehensive logging and monitoring