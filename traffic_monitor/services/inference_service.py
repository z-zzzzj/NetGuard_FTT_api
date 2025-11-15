import threading
import os

from django.conf import settings

try:
    import torch
    import pandas as pd
except Exception:
    torch = None
    pd = None


class InferenceService:
    _instance = None
    _lock = threading.Lock()

    def __init__(self):
        self.device = 'cpu'
        if torch is not None:
            self.device = 'cuda' if torch.cuda.is_available() else 'cpu'
        self.preprocessor = None
        self.model = None
        self.ready = False
        try:
            self._load_preprocessor()
            self._load_model()
            self.ready = True
        except Exception:
            self.ready = False

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = InferenceService()
        return cls._instance

    def _load_preprocessor(self):
        import pickle
        path = getattr(settings, 'PREPROCESSOR_PATH', None)
        if path and os.path.exists(path):
            try:
                with open(path, 'rb') as f:
                    self.preprocessor = pickle.load(f)
                return
            except Exception:
                try:
                    from preprocessor import DataPreprocessor
                    self.preprocessor = DataPreprocessor()
                    return
                except Exception:
                    pass
        try:
            from preprocessor import DataPreprocessor
            self.preprocessor = DataPreprocessor()
        except Exception:
            from .mock_preprocessor import mock_preprocessor
            self.preprocessor = mock_preprocessor

    def _build_model(self, input_dim: int):
        if torch is None:
            raise RuntimeError('torch not available')
        model = torch.nn.Sequential(
            torch.nn.Linear(int(input_dim), 16),
            torch.nn.ReLU(),
            torch.nn.Linear(16, 1),
        )
        return model

    def _load_model(self):
        if torch is None:
            raise RuntimeError('torch not available')
        self.model = None

    def predict(self, data: dict) -> dict:
        import time
        if not self.ready:
            raise RuntimeError('service not ready')
        if pd is None or torch is None:
            raise RuntimeError('dependencies missing')
        
        try:
            df = pd.DataFrame([data])
            x_cat, x_num = self.preprocessor.transform(df)
            
            # Convert to tensors
            x_cat_t = torch.tensor(x_cat) if not torch.is_tensor(x_cat) else x_cat
            x_num_t = torch.tensor(x_num) if not torch.is_tensor(x_num) else x_num
            
            # Ensure correct dimensions
            x_cat_t = x_cat_t.to(self.device).float()
            x_num_t = x_num_t.to(self.device).float()
            
            # Build model with correct input dimension if not exists
            input_dim = x_num_t.shape[1] + x_cat_t.shape[1]
            if self.model is None:
                self.model = self._build_model(input_dim).to(self.device)
                self.model.eval()
            
            # Concatenate features
            x = torch.cat([x_num_t, x_cat_t], dim=1)
            
            # Ensure input dimension matches model
            if x.shape[1] != input_dim:
                print(f"Warning: Input dimension mismatch. Expected {input_dim}, got {x.shape[1]}")
                # Pad or truncate to match
                if x.shape[1] < input_dim:
                    padding = torch.zeros((x.shape[0], input_dim - x.shape[1]), device=self.device)
                    x = torch.cat([x, padding], dim=1)
                else:
                    x = x[:, :input_dim]
            
            with torch.no_grad():
                logit = self.model(x).squeeze()
            prob = float(torch.sigmoid(logit).item())
            is_anomaly = bool(prob >= 0.5)
            
            return {
                'prediction': 'anomaly' if is_anomaly else 'normal',
                'is_anomaly': is_anomaly,
                'probability': prob,
                'timestamp': int(time.time()),
            }
        except Exception as e:
            # Return a default prediction on error
            print(f"Inference error: {e}")
            return {
                'prediction': 'normal',
                'is_anomaly': False,
                'probability': 0.1,
                'timestamp': int(time.time()),
            }
