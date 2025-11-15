import asyncio
import json
import websockets
import time

async def test_websocket_connection():
    uri = "ws://127.0.0.1:8000/ws/traffic/"
    
    try:
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connection established successfully!")
            
            # Wait for messages
            print("Waiting for messages...")
            message_count = 0
            start_time = time.time()
            
            while message_count < 5:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=10)
                    message_count += 1
                    
                    # Parse JSON
                    data = json.loads(message)
                    print(f"\n📨 Message {message_count} received:")
                    print(f"Raw data keys: {list(data.get('raw_data', {}).keys())[:5]}...")
                    print(f"Prediction: {data.get('prediction', {})}")
                    if 'raw_data' in data and 'prediction' in data:
                        pred = data['prediction']
                        ok = isinstance(data['raw_data'], dict) and isinstance(pred, dict) and isinstance(pred.get('is_anomaly', None), int) and isinstance(pred.get('probability', None), (int, float)) and 0 <= float(pred.get('probability', -1)) <= 1
                        print(f"Schema valid: {ok}")
                    
                except asyncio.TimeoutError:
                    print("⏰ Timeout waiting for message")
                    break
                except json.JSONDecodeError as e:
                    print(f"❌ JSON parse error: {e}")
                    print(f"Raw message: {message}")
                    break
            
            print(f"\n📊 Summary: Received {message_count} messages in {time.time() - start_time:.2f} seconds")
            
    except websockets.exceptions.WebSocketException as e:
        print(f"❌ WebSocket error: {e}")
    except Exception as e:
        print(f"❌ Connection error: {e}")

async def test_invalid_path():
    uri = "ws://127.0.0.1:8000/ws/invalid_path/"
    try:
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("Unexpectedly connected")
    except Exception as e:
        print(f"❌ Invalid path connection failed: {e.__class__.__name__}")

if __name__ == "__main__":
    asyncio.run(test_websocket_connection())
    asyncio.run(test_invalid_path())
