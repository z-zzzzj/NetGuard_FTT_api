import os
import django
import pandas as pd

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'NetGuard_FTT_api.settings')
django.setup()

from traffic_monitor.services.inference_service import InferenceService

def test_inference_service():
    print("Testing Inference Service...")
    
    try:
        # Get inference service instance
        inference_service = InferenceService.get_instance()
        print(f"Inference service ready: {inference_service.ready}")
        
        if not inference_service.ready:
            print("❌ Inference service is not ready")
            return False
            
        # Create sample data
        sample_data = {
            'Destination Port': 80,
            'Flow Duration': 1000,
            'Total Fwd Packets': 10,
            'Total Backward Packets': 5,
            'Total Length of Fwd Packets': 1000,
            'Total Length of Bwd Packets': 500,
            'Fwd Packet Length Max': 100,
            'Fwd Packet Length Min': 50,
            'Fwd Packet Length Mean': 75,
            'Fwd Packet Length Std': 10,
        }
        
        print(f"Sample data: {sample_data}")
        
        # Test prediction
        result = inference_service.predict(sample_data)
        print(f"✅ Prediction result: {result}")
        return True
        
    except Exception as e:
        print(f"❌ Inference service error: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_inference_service()
    exit(0 if success else 1)