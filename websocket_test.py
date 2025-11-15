import asyncio
import json
import websockets

async def test_websocket():
    uri = 'ws://127.0.0.1:8000/ws/traffic/'
    print('🔌 连接到WebSocket服务器...')
    
    try:
        async with websockets.connect(uri) as websocket:
            print('✅ WebSocket连接成功！')
            
            # 接收连接消息
            message = await websocket.recv()
            data = json.loads(message)
            print(f'📡 连接响应: {data.get("message")}')
            
            # 监听实时数据
            print('⏳ 等待实时流量数据...')
            message_count = 0
            
            for i in range(10):  # 监听10条消息
                try:
                    message = await asyncio.wait_for(websocket.recv(), timeout=5.0)
                    result = json.loads(message)
                    message_count += 1
                    
                    print(f'\n📊 收到第{message_count}条消息:')
                    print(f'   📝 原始标签: {result["raw_data"]["Label"]}')
                    print(f'   🔍 预测结果: {result["prediction"]["prediction"]}')
                    print(f'   ⚠️  是否异常: {result["prediction"]["is_anomaly"]}')
                    print(f'   📈 异常概率: {result["prediction"]["probability"]:.4f}')
                    
                except asyncio.TimeoutError:
                    print(f'   ⏰ 第{i+1}次等待超时')
                    continue
                    
            print(f'\n✅ 测试完成！共收到{message_count}条消息')
            
    except Exception as e:
        print(f'❌ 连接错误: {e}')

if __name__ == '__main__':
    asyncio.run(test_websocket())