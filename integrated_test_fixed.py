import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetGuard_FTT_api.settings')
django.setup()

import asyncio
import json
import websockets
from channels.layers import get_channel_layer

async def integrated_test():
    """集成测试：同时运行WebSocket客户端和通道层消息发送"""
    
    uri = 'ws://127.0.0.1:8000/ws/traffic/'
    print('🚀 开始集成测试')
    print('=' * 50)
    
    try:
        # 连接WebSocket
        async with websockets.connect(uri) as websocket:
            print('✅ WebSocket连接成功')
            
            # 接收连接消息
            message = await websocket.recv()
            data = json.loads(message)
            print(f'📡 连接响应: {data.get("message")}')
            
            # 获取通道层
            channel_layer = get_channel_layer()
            print('📡 通道层连接成功')
            
            # 发送测试消息
            print('\n📊 发送测试流量数据...')
            test_data = {
                'Destination Port': 80,
                'Flow Duration': 12345,
                'Protocol': 6,
                'Label': 'BENIGN'
            }
            
            # 通过通道层发送消息（使用await）
            await channel_layer.group_send(
                'traffic_updates',
                {
                    'type': 'traffic.update',
                    'data': test_data
                }
            )
            print('📤 消息已发送到通道层')
            
            # 等待响应
            print('⏳ 等待WebSocket响应...')
            try:
                response = await asyncio.wait_for(websocket.recv(), timeout=3.0)
                result = json.loads(response)
                
                print('\n📥 收到WebSocket响应:')
                print(f'   📝 原始标签: {result["raw_data"]["Label"]}')
                print(f'   🔍 预测结果: {result["prediction"]["prediction"]}')
                print(f'   ⚠️  是否异常: {result["prediction"]["is_anomaly"]}')
                print(f'   📈 异常概率: {result["prediction"]["probability"]:.4f}')
                
                print('\n🎉 集成测试成功！')
                print('✅ WebSocket连接正常')
                print('✅ 通道层消息传递正常')
                print('✅ Mock推理服务正常')
                
            except asyncio.TimeoutError:
                print('❌ 未收到WebSocket响应')
                print('⚠️  可能原因：')
                print('   - 通道层配置问题（内存模式不支持多进程）')
                print('   - 消费者未正确处理消息')
                print('   - 消息路由问题')
                
    except Exception as e:
        print(f'❌ 测试失败: {e}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    asyncio.run(integrated_test())