import json, joblib, pandas as pd
from train_models import FEATURES, fit_final

_models, _metrics = {}, {m["pollutant"]: m for m in json.load(open("replicated_metrics.json"))}

def _model(p):
    if p not in _models:
        try:
            _models[p] = joblib.load(f"model_{p.lower()}.joblib")
        except Exception:                       # saved file built with another numpy/scikit-learn: retrain here
            _models[p] = fit_final(p)
    return _models[p]

def predict(pollutant, **vehicle):
    """vehicle: dict keyed by the 13 predictor column names. Returns (point, low, high)."""
    row = pd.DataFrame([{c: vehicle[c] for c in FEATURES}])
    y = float(_model(pollutant).predict(row)[0])
    m = _metrics[pollutant]
    return max(y, 0.0), max(y + m["resid_q05"], 0.0), max(y + m["resid_q95"], 0.0)
