import os
import django
from django.conf import settings

# Configure Django settings
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetGuard_FTT_api.settings')
django.setup()

import pickle
import pandas as pd
import torch

print("🔧 检查预处理器和模型文件")
print("=" * 50)

# 检查预处理器文件
preprocessor_path = settings.PREPROCESSOR_PATH
model_path = settings.MODEL_PATH

print(f"📁 预处理器路径: {preprocessor_path}")
print(f"📁 模型路径: {model_path}")
print(f"📊 预处理器存在: {os.path.exists(preprocessor_path)}")
print(f"🧠 模型存在: {os.path.exists(model_path)}")

try:
    print("\n🔍 尝试加载预处理器...")
    with open(preprocessor_path, 'rb') as f:
        preprocessor = pickle.load(f)
    print(f"✅ 预处理器加载成功")
    print(f"   类型: {type(preprocessor)}")
    print(f"   属性: {[attr for attr in dir(preprocessor) if not attr.startswith('_')]}")
    
    # 检查关键属性
    if hasattr(preprocessor, 'num_continuous'):
        print(f"   num_continuous: {preprocessor.num_continuous}")
    if hasattr(preprocessor, 'categories'):
        print(f"   categories: {preprocessor.categories}")
        
except Exception as e:
    print(f"❌ 预处理器加载失败: {e}")
    import traceback
    traceback.print_exc()

try:
    print(f"\n🔍 尝试加载模型...")
    # 先构建模型结构
    if hasattr(preprocessor, 'num_continuous') and hasattr(preprocessor, 'categories'):
        num_cont = preprocessor.num_continuous
        categories = preprocessor.categories
        total_cat = sum(int(c) for c in categories)
        input_dim = int(num_cont) + int(total_cat)
        
        print(f"📐 模型输入维度: {input_dim}")
        
        # 构建模型
        model = torch.nn.Sequential(
            torch.nn.Linear(input_dim, 16),
            torch.nn.ReLU(),
            torch.nn.Linear(16, 1),
        )
        
        # 加载权重
        state = torch.load(model_path, map_location='cpu')
        if isinstance(state, dict) and 'state_dict' in state:
            model.load_state_dict(state['state_dict'], strict=False)
        elif isinstance(state, dict):
            model.load_state_dict(state, strict=False)
        
        model.eval()
        print(f"✅ 模型构建和权重加载成功")
        
        # 测试推理
        print(f"\n🧪 测试推理...")
        test_df = pd.DataFrame([{
            'Destination Port': 80,
            'Flow Duration': 12345,
            'Protocol': 6,
            'Total Fwd Packets': 10,
            'Total Backward Packets': 5,
            'Label': 'BENIGN'
        }])
        
        x_cat, x_num = preprocessor.transform(test_df)
        x_cat_t = torch.tensor(x_cat).float()
        x_num_t = torch.tensor(x_num).float()
        x = torch.cat([x_num_t, x_cat_t], dim=1)
        
        with torch.no_grad():
            logit = model(x).squeeze()
            prob = float(torch.sigmoid(logit).item())
            is_anomaly = prob >= 0.5
            
        print(f"✅ 推理测试成功")
        print(f"   异常概率: {prob:.4f}")
        print(f"   是否异常: {is_anomaly}")
        
except Exception as e:
    print(f"❌ 模型测试失败: {e}")
    import traceback
    traceback.print_exc()