#!/usr/bin/env python
import os
import sys
import django
from pathlib import Path

# Setup Django
sys.path.append(str(Path(__file__).parent))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetGuard_FTT_api.settings')
django.setup()

from traffic_monitor.services.inference_service import InferenceService
import pickle
import torch

def debug_preprocessor():
    """调试预处理器加载"""
    print("🔍 调试预处理器加载...")
    preprocessor_path = Path("artifacts/preprocessor_v2.pkl")
    
    if not preprocessor_path.exists():
        print(f"❌ 预处理器文件不存在: {preprocessor_path}")
        return False
    
    try:
        with open(preprocessor_path, 'rb') as f:
            preprocessor = pickle.load(f)
        
        print(f"✅ 预处理器加载成功")
        print(f"   预处理器类型: {type(preprocessor)}")
        
        # 检查必要的属性
        required_attrs = ['num_continuous', 'categories']
        for attr in required_attrs:
            if hasattr(preprocessor, attr):
                value = getattr(preprocessor, attr)
                print(f"   {attr}: {value}")
            else:
                print(f"   ❌ 缺少属性: {attr}")
        
        return True
        
    except Exception as e:
        print(f"❌ 预处理器加载失败: {e}")
        print(f"   错误类型: {type(e)}")
        return False

def debug_model():
    """调试模型构建"""
    print("\n🔍 调试模型构建...")
    
    try:
        # 首先加载预处理器以获取元数据
        preprocessor_path = Path("artifacts/preprocessor_v2.pkl")
        with open(preprocessor_path, 'rb') as f:
            preprocessor = pickle.load(f)
        
        # 获取模型输入维度
        num_cont = getattr(preprocessor, 'num_continuous', None)
        categories = getattr(preprocessor, 'categories', None)
        
        if num_cont is None or categories is None:
            print(f"❌ 预处理器缺少必要元数据")
            return False
        
        print(f"   连续特征数量: {num_cont}")
        print(f"   类别特征: {categories}")
        
        # 计算总类别数
        try:
            total_cat = sum(int(c) for c in categories)
        except Exception:
            total_cat = int(categories) if categories is not None else 0
        
        input_dim = int(num_cont) + int(total_cat)
        print(f"   模型输入维度: {input_dim}")
        
        # 构建模型
        model = torch.nn.Sequential(
            torch.nn.Linear(input_dim, 16),
            torch.nn.ReLU(),
            torch.nn.Linear(16, 1),
        )
        
        print(f"✅ 模型构建成功")
        print(f"   模型结构: {model}")
        
        return True
        
    except Exception as e:
        print(f"❌ 模型构建失败: {e}")
        print(f"   错误类型: {type(e)}")
        return False

def test_full_inference_service():
    """测试完整的推理服务"""
    print("\n🔍 测试完整推理服务...")
    
    try:
        service = InferenceService()
        print(f"服务状态: {'就绪' if service.ready else '未就绪'}")
        
        if not service.ready:
            print("正在尝试重新初始化服务...")
            # 手动调用加载方法
            try:
                service._load_preprocessor()
                print("✅ 预处理器加载成功")
            except Exception as e:
                print(f"❌ 预处理器加载失败: {e}")
            
            try:
                service._load_model()
                print("✅ 模型加载成功")
            except Exception as e:
                print(f"❌ 模型加载失败: {e}")
        
        return service.ready
        
    except Exception as e:
        print(f"❌ 推理服务初始化失败: {e}")
        print(f"   错误类型: {type(e)}")
        return False

if __name__ == "__main__":
    print("🧠 详细推理服务调试")
    print("=" * 50)
    
    # 逐步调试
    preprocessor_ok = debug_preprocessor()
    model_ok = debug_model()
    service_ok = test_full_inference_service()
    
    print(f"\n📊 调试结果汇总:")
    print(f"   预处理器: {'✅' if preprocessor_ok else '❌'}")
    print(f"   模型构建: {'✅' if model_ok else '❌'}")
    print(f"   完整服务: {'✅' if service_ok else '❌'}")