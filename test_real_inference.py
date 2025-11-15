import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetGuard_FTT_api.settings')
django.setup()

from traffic_monitor.services.inference_service import InferenceService
import pandas as pd

print("🧠 测试真实推理服务")
print("=" * 40)

try:
    # 获取推理服务实例
    inference_service = InferenceService.get_instance()
    print(f"✅ 推理服务实例创建成功")
    print(f"   服务状态: {'就绪' if inference_service.ready else '未就绪'}")
    
    if inference_service.ready:
        # 创建测试数据
        test_data = pd.Series({
            'Destination Port': 80,
            'Flow Duration': 12345,
            'Protocol': 6,
            'Label': 'BENIGN'
        })
        
        print(f"\n📊 测试数据:")
        print(f"   目标端口: {test_data['Destination Port']}")
        print(f"   流持续时间: {test_data['Flow Duration']}")
        print(f"   协议: {test_data['Protocol']}")
        print(f"   标签: {test_data['Label']}")
        
        # 进行推理
        result = inference_service.predict(test_data)
        
        print(f"\n🔍 推理结果:")
        print(f"   预测: {result['prediction']}")
        print(f"   是否异常: {result['is_anomaly']}")
        print(f"   异常概率: {result['probability']:.4f}")
        print(f"   时间戳: {result['timestamp']}")
        
        print(f"\n🎉 真实推理服务测试成功！")
        
    else:
        print(f"❌ 推理服务未就绪")
        print(f"   预处理器路径: {settings.PREPROCESSOR_PATH}")
        print(f"   模型路径: {settings.MODEL_PATH}")
        print(f"   预处理器存在: {os.path.exists(settings.PREPROCESSOR_PATH)}")
        print(f"   模型存在: {os.path.exists(settings.MODEL_PATH)}")
        
except Exception as e:
    print(f"❌ 推理服务测试失败: {e}")
    import traceback
    traceback.print_exc()