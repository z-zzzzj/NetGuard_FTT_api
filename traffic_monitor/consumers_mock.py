import json
import asyncio
from channels.generic.websocket import AsyncWebsocketConsumer
from asgiref.sync import sync_to_async
import pandas as pd
import random
import time

class MockInferenceService:
    """Mock inference service for testing when the real service is not available"""
    
    def predict(self, data: pd.Series) -> dict:
        """Mock prediction that randomly classifies traffic as normal or anomaly"""
        # Simulate processing time
        time.sleep(0.1)
        
        # Generate random prediction (90% normal, 10% anomaly for realistic distribution)
        is_anomaly = random.random() < 0.1
        probability = random.uniform(0.01, 0.99) if is_anomaly else random.uniform(0.01, 0.49)
        
        return {
            'prediction': 'anomaly' if is_anomaly else 'normal',
            'is_anomaly': is_anomaly,
            'probability': probability,
            'timestamp': int(time.time()),
        }

# Use mock service for testing
inference_service = MockInferenceService()

class TrafficConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        self.room_group_name = 'traffic_updates'
        
        # Add channel to the group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        # Accept the connection
        await self.accept()
        
        # Send initial connection message
        await self.send(text_data=json.dumps({
            'type': 'connection',
            'message': 'Connected to traffic monitoring service'
        }))

    async def disconnect(self, close_code):
        # Remove channel from the group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )

    async def receive(self, text_data):
        # Handle messages from client (if needed)
        data = json.loads(text_data)
        print(f"Received message from client: {data}")

    async def traffic_update(self, event):
        # Receive traffic data from channel layer
        traffic_data = event['data']
        
        try:
            # Convert to pandas Series for inference service
            traffic_series = pd.Series(traffic_data)
            
            # Perform online inference using sync_to_async to prevent blocking
            prediction_result = await sync_to_async(inference_service.predict)(traffic_series)
            
            pred_payload = {
                'is_anomaly': 1 if prediction_result.get('is_anomaly') else 0,
                'probability': float(prediction_result.get('probability', 0.0)),
            }
            message_to_send = {
                'raw_data': traffic_data,
                'prediction': pred_payload,
            }
            
            # Send the result via WebSocket
            await self.send(text_data=json.dumps(message_to_send))
            
        except Exception as e:
            # Handle inference errors gracefully
            error_message = {
                'type': 'error',
                'message': f'Inference error: {str(e)}',
                'raw_data': traffic_data
            }
            await self.send(text_data=json.dumps(error_message))
