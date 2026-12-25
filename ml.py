import numpy as np
from scoring import moves

def features(rows):
    return np.array([[1.0,
                      (r["bid_qty"] - r["ask_qty"]) / (r["bid_qty"] + r["ask_qty"]),
                      r["shock"]] for r in rows])

def train_model(rows):
    """Linear regression baseline, fitted on training data only."""
    weights, *_ = np.linalg.lstsq(features(rows)[:-1], np.array(moves(rows)), rcond=None)
    return weights

def predict(weights, rows):
    return (features(rows) @ weights).tolist()