#!/usr/bin/env python
import pickle
import pandas as pd
from pathlib import Path

def analyze_preprocessor():
    """分析预处理器pickle文件的结构"""
    preprocessor_path = Path("artifacts/preprocessor_v2.pkl")
    
    print("🔍 分析预处理器pickle文件...")
    print(f"文件路径: {preprocessor_path}")
    print(f"文件存在: {preprocessor_path.exists()}")
    
    if not preprocessor_path.exists():
        return
    
    try:
        # 使用自定义的Unpickler来处理缺失的模块
        import sys
        from types import ModuleType
        
        # 创建虚拟的preprocessor模块
        class VirtualPreprocessor:
            def __init__(self, original_obj):
                # 复制原始对象的所有属性
                for attr_name in dir(original_obj):
                    if not attr_name.startswith('_'):
                        try:
                            setattr(self, attr_name, getattr(original_obj, attr_name))
                        except:
                            pass
                
                # 确保有所需的方法
                self.transform = getattr(original_obj, 'transform', None)
                self.num_continuous = getattr(original_obj, 'num_continuous', None)
                self.categories = getattr(original_obj, 'categories', None)
        
        # 创建模块映射
        class CustomUnpickler(pickle.Unpickler):
            def find_class(self, module, name):
                if module == 'preprocessor':
                    # 返回一个可以处理任何属性的类
                    return type('VirtualPreprocessor', (), {})
                return super().find_class(module, name)
        
        with open(preprocessor_path, 'rb') as f:
            preprocessor = CustomUnpickler(f).load()
        
        print(f"✅ 预处理器加载成功")
        print(f"   类型: {type(preprocessor)}")
        print(f"   模块: {preprocessor.__class__.__module__}")
        print(f"   名称: {preprocessor.__class__.__name__}")
        
        # 分析属性
        print("\n📋 可用属性:")
        for attr in sorted(dir(preprocessor)):
            if not attr.startswith('_'):
                try:
                    value = getattr(preprocessor, attr)
                    if not callable(value):
                        print(f"   {attr}: {value} (类型: {type(value)})")
                except Exception as e:
                    print(f"   {attr}: <无法访问: {e}>")
        
        # 分析方法
        print("\n🔧 可用方法:")
        for attr in sorted(dir(preprocessor)):
            if not attr.startswith('_'):
                try:
                    value = getattr(preprocessor, attr)
                    if callable(value):
                        print(f"   {attr}(): {value.__doc__ or '无文档'}")
                except Exception as e:
                    print(f"   {attr}(): <无法访问: {e}>")
        
        # 测试关键属性
        key_attrs = ['num_continuous', 'categories', 'transform']
        print("\n🔑 关键属性检查:")
        for attr in key_attrs:
            if hasattr(preprocessor, attr):
                try:
                    value = getattr(preprocessor, attr)
                    print(f"   ✅ {attr}: {value}")
                except Exception as e:
                    print(f"   ❌ {attr}: 无法访问 - {e}")
            else:
                print(f"   ❌ {attr}: 不存在")
        
        return preprocessor
        
    except Exception as e:
        print(f"❌ 分析失败: {e}")
        print(f"   错误类型: {type(e)}")
        import traceback
        traceback.print_exc()
        return None

def test_transform(preprocessor):
    """测试预处理器的transform方法"""
    print("\n🧪 测试transform方法...")
    
    # 创建一些示例数据（模拟CIC-IDS格式）
    sample_data = {
        'Destination Port': 80,
        'Flow Duration': 1000,
        'Total Fwd Packets': 10,
        'Total Backward Packets': 5,
        'Total Length of Fwd Packets': 1000,
        'Total Length of Bwd Packets': 500,
        'Fwd Packet Length Max': 200,
        'Fwd Packet Length Min': 50,
        'Bwd Packet Length Max': 150,
        'Bwd Packet Length Min': 30,
        'Flow Bytes/s': 1000.0,
        'Flow Packets/s': 10.0,
        'Flow IAT Mean': 100.0,
        'Flow IAT Std': 20.0,
        'Fwd IAT Total': 500,
        'Bwd IAT Total': 300,
        'Fwd PSH Flags': 0,
        'Bwd PSH Flags': 0,
        'Fwd URG Flags': 0,
        'Bwd URG Flags': 0,
        'Fwd Header Length': 20,
        'Bwd Header Length': 20,
        'Packet Length Mean': 100.0,
        'Packet Length Std': 25.0,
        'Packet Length Variance': 625.0,
        'FIN Flag Count': 1,
        'SYN Flag Count': 1,
        'RST Flag Count': 0,
        'PSH Flag Count': 0,
        'ACK Flag Count': 1,
        'URG Flag Count': 0,
        'CWE Flag Count': 0,
        'ECE Flag Count': 0,
        'Down/Up Ratio': 1.0,
        'Average Packet Size': 100.0,
        'Avg Fwd Segment Size': 100.0,
        'Avg Bwd Segment Size': 100.0,
        'Fwd Avg Bytes/Bulk': 0,
        'Fwd Avg Packets/Bulk': 0,
        'Fwd Avg Bulk Rate': 0,
        'Bwd Avg Bytes/Bulk': 0,
        'Bwd Avg Packets/Bulk': 0,
        'Bwd Avg Bulk Rate': 0,
        'Subflow Fwd Packets': 10,
        'Subflow Fwd Bytes': 1000,
        'Subflow Bwd Packets': 5,
        'Subflow Bwd Bytes': 500,
        'Init_Win_bytes_forward': 1000,
        'Init_Win_bytes_backward': 500,
        'act_data_pkt_fwd': 10,
        'min_seg_size_forward': 50,
        'Active Mean': 0.0,
        'Active Std': 0.0,
        'Active Max': 0.0,
        'Active Min': 0.0,
        'Idle Mean': 0.0,
        'Idle Std': 0.0,
        'Idle Max': 0.0,
        'Idle Min': 0.0,
        'Label': 'BENIGN'
    }
    
    try:
        df = pd.DataFrame([sample_data])
        print(f"输入数据形状: {df.shape}")
        
        # 尝试调用transform方法
        result = preprocessor.transform(df)
        
        if isinstance(result, tuple) and len(result) == 2:
            x_cat, x_num = result
            print(f"✅ transform方法成功")
            print(f"   类别特征形状: {x_cat.shape if hasattr(x_cat, 'shape') else '未知'}")
            print(f"   数值特征形状: {x_num.shape if hasattr(x_num, 'shape') else '未知'}")
            print(f"   类别特征类型: {type(x_cat)}")
            print(f"   数值特征类型: {type(x_num)}")
        else:
            print(f"⚠️ transform返回意外格式: {type(result)}")
            print(f"   返回值: {result}")
        
        return result
        
    except Exception as e:
        print(f"❌ transform方法失败: {e}")
        print(f"   错误类型: {type(e)}")
        import traceback
        traceback.print_exc()
        return None

if __name__ == "__main__":
    print("🔬 预处理器分析工具")
    print("=" * 50)
    
    preprocessor = analyze_preprocessor()
    
    if preprocessor:
        test_transform(preprocessor)