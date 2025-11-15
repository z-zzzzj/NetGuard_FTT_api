import numpy as np
import pandas as pd


class MockPreprocessorAdapter:
    def __init__(self, hash_dim: int = 8):
        self.hash_dim = int(hash_dim)
        self.num_continuous = 0
        self.categories = 0

    def transform(self, df: pd.DataFrame):
        df = df.copy()
        df.columns = df.columns.str.strip()
        num_cols = []
        cat_cols = []
        for col in df.columns:
            s = pd.to_numeric(df[col], errors="coerce")
            if s.notna().sum() > 0:
                df[col] = s.fillna(0.0)
                num_cols.append(col)
            else:
                df[col] = df[col].astype(str).fillna("")
                cat_cols.append(col)

        x_num = df[num_cols].astype(float).to_numpy(dtype=float) if len(num_cols) else np.zeros((len(df), 0), dtype=float)
        self.num_continuous = x_num.shape[1]

        if len(cat_cols) == 0:
            x_cat = np.zeros((len(df), 0), dtype=float)
        else:
            parts = []
            eye = np.eye(self.hash_dim, dtype=np.float64)
            for col in cat_cols:
                codes = df[col].apply(lambda v: hash(v) % self.hash_dim).to_numpy(dtype=np.int64)
                parts.append(eye[codes])
            x_cat = np.concatenate(parts, axis=1)

        self.categories = x_cat.shape[1]
        return x_cat, x_num


mock_preprocessor = MockPreprocessorAdapter()
