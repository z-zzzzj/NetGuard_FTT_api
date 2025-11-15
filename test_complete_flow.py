import asyncio
import json
import websockets
import time

async def test_websocket_with_simulation():
    uri = "ws://127.0.0.1:8000/ws/traffic/"
    
    try:
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connection established successfully!")
            
            # Wait for messages
            print("Waiting for messages...")
            message_count = 0
            start_time = time.time()
            valid_messages = 0
            invalid_messages = 0
            
            while message_count < 10:  # Receive first 10 messages
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=15)
                    message_count += 1
                    
                    # Parse JSON
                    try:
                        data = json.loads(message)
                        print(f"\n📨 Message {message_count} received:")
                        
                        # Skip connection messages
                        if data.get('type') == 'connection':
                            print(f"ℹ️ Connection message: {data.get('message')}")
                            continue
                            
                        # Check for error messages
                        if data.get('type') == 'error':
                            print(f"❌ Error message: {data.get('message')}")
                            print(f"Raw data sample: {str(data.get('raw_data', {}))[:100]}...")
                            invalid_messages += 1
                            continue
                            
                        # Check data structure
                        if 'raw_data' in data and 'prediction' in data:
                            print(f"✅ Correct structure: raw_data + prediction")
                            print(f"Raw data keys count: {len(data['raw_data'])}")
                            print(f"Prediction content: {data['prediction']}")
                            
                            # Validate prediction format
                            prediction = data['prediction']
                            if isinstance(prediction, dict):
                                if 'is_anomaly' in prediction and 'probability' in prediction:
                                    print(f"✅ Valid prediction format")
                                    print(f"  - is_anomaly: {prediction['is_anomaly']} (type: {type(prediction['is_anomaly'])})")
                                    print(f"  - probability: {prediction['probability']} (type: {type(prediction['probability'])})")
                                    valid_messages += 1
                                else:
                                    print(f"❌ Invalid prediction structure")
                                    invalid_messages += 1
                            else:
                                print(f"❌ Prediction is not a dict")
                                invalid_messages += 1
                        else:
                            print(f"❌ Incorrect structure. Keys: {list(data.keys())}")
                            invalid_messages += 1
                            
                    except json.JSONDecodeError as e:
                        print(f"❌ JSON parse error: {e}")
                        print(f"Raw message: {message[:100]}...")
                        invalid_messages += 1
                        
                except asyncio.TimeoutError:
                    print("⏰ Timeout waiting for message")
                    break
                    
            duration = time.time() - start_time
            print(f"\n📊 Test Summary:")
            print(f"  - Total messages: {message_count}")
            print(f"  - Valid messages: {valid_messages}")
            print(f"  - Invalid messages: {invalid_messages}")
            print(f"  - Duration: {duration:.2f} seconds")
            print(f"  - Message rate: {message_count/duration:.2f} msg/sec")
            
            # Determine test result
            if valid_messages > 0:
                print(f"\n✅ SUCCESS: WebSocket data flow working correctly!")
                return True
            else:
                print(f"\n❌ FAILED: No valid messages received")
                return False
            
    except websockets.exceptions.WebSocketException as e:
        print(f"❌ WebSocket error: {e}")
        return False
    except Exception as e:
        print(f"❌ Connection error: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_websocket_with_simulation())
    exit(0 if success else 1)