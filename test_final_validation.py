import asyncio
import json
import websockets
import time
import threading

async def test_complete_flow():
    uri = "ws://127.0.0.1:8000/ws/traffic/"
    
    try:
        print(f"Connecting to {uri}...")
        async with websockets.connect(uri) as websocket:
            print("✅ WebSocket connection established successfully!")
            
            # Wait for connection message
            message = await asyncio.wait_for(websocket.recv(), timeout=5)
            data = json.loads(message)
            if data.get('type') == 'connection':
                print(f"ℹ️ Connection message: {data.get('message')}")
            
            # Now wait for data messages
            print("Waiting for data messages...")
            message_count = 0
            valid_messages = 0
            start_time = time.time()
            
            while message_count < 5:
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=10)
                    message_count += 1
                    
                    data = json.loads(message)
                    print(f"\n📨 Message {message_count} received:")
                    print(f"Full data keys: {list(data.keys())}")
                    
                    # Check for the expected format
                    if 'raw_data' in data and 'prediction' in data:
                        print(f"✅ Correct structure found!")
                        print(f"Raw data keys count: {len(data['raw_data'])}")
                        print(f"Prediction: {data['prediction']}")
                        
                        # Validate prediction format
                        pred = data['prediction']
                        if isinstance(pred, dict) and 'is_anomaly' in pred and 'probability' in pred:
                            print(f"✅ Valid prediction format:")
                            print(f"  - is_anomaly: {pred['is_anomaly']} ({type(pred['is_anomaly'])})")
                            print(f"  - probability: {pred['probability']} ({type(pred['probability'])})")
                            valid_messages += 1
                        else:
                            print(f"❌ Invalid prediction structure")
                    else:
                        print(f"❌ Incorrect structure. Expected raw_data + prediction")
                        print(f"Actual data: {data}")
                        
                except asyncio.TimeoutError:
                    print("⏰ Timeout waiting for message")
                    break
                    
            duration = time.time() - start_time
            print(f"\n📊 Test Summary:")
            print(f"  - Total messages: {message_count}")
            print(f"  - Valid messages: {valid_messages}")
            print(f"  - Duration: {duration:.2f} seconds")
            
            return valid_messages > 0
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    success = asyncio.run(test_complete_flow())
    if success:
        print("\n✅ SUCCESS: Complete flow working correctly!")
    else:
        print("\n❌ FAILED: Issues detected in data flow")
    exit(0 if success else 1)