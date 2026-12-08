"""Train the thesis prediction models (EPA LDV, Test Procedure 21) and save them for the app.
CO  -> Random Forest ; NOx -> Histogram-Based Gradient Boosting (selected in thesis Table 4.7)
Splits/CV are grouped by 'Certified Test Group' (never a predictor), as in the thesis.
"""
import json, joblib, numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import GroupShuffleSplit, GroupKFold, cross_val_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

XLSX = "EPA_LDV_Final_Pollutant_Wise_Datasets.xlsx"
SEED = 42
NUM = ["Model Year", "Displacement (L)", "Curb Weight (lbs.)", "Equivalent Test Weight (lbs.)", "Number of Gears"]
CAT = ["Certificate Manufacturer Name", "Represented Test Vehicle Make", "Vehicle Class",
       "Hybrid Yes/No?", "Transmission Type", "Test Fuel", "Emission Standard Level Description",
       "Certification Region"]
FEATURES = NUM + CAT
GROUP = "Certified Test Group"

def make_pipe(kind):
    pre = ColumnTransformer([
        ("num", SimpleImputer(strategy="median"), NUM),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="Unknown")),
                          ("oh", OneHotEncoder(handle_unknown="ignore", sparse_output=False))]), CAT)])
    if kind == "rf":
        est = RandomForestRegressor(n_estimators=400, min_samples_leaf=1, n_jobs=-1, random_state=SEED)
    else:
        est = HistGradientBoostingRegressor(learning_rate=0.05, max_iter=400, random_state=SEED)
    return Pipeline([("pre", pre), ("model", est)])

def load(sheet, target):
    d = pd.read_excel(XLSX, sheet_name=sheet)
    d["Test Fuel"] = d["Test Fuel"].astype(str)
    d = d.dropna(subset=[target]).reset_index(drop=True)
    return d

def run(name, sheet, target, kind):
    d = load(sheet, target)
    X, y, g = d[FEATURES], d[target], d[GROUP]
    tr, te = next(GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=SEED).split(X, y, g))
    cv = -cross_val_score(make_pipe(kind), X.iloc[tr], y.iloc[tr], groups=g.iloc[tr],
                          cv=GroupKFold(5), scoring="neg_root_mean_squared_error").mean()
    p = make_pipe(kind).fit(X.iloc[tr], y.iloc[tr]); pr = p.predict(X.iloc[te])
    m = dict(pollutant=name, model="Random Forest" if kind == "rf" else "Hist. Gradient Boosting",
             n_records=len(d), n_groups=int(g.nunique()), cv_rmse=cv,
             test_mae=mean_absolute_error(y.iloc[te], pr),
             test_rmse=mean_squared_error(y.iloc[te], pr) ** 0.5, test_r2=r2_score(y.iloc[te], pr))
    # residual spread on held-out data -> approximate prediction band shown in the app
    res = y.iloc[te].values - pr
    m["resid_q05"], m["resid_q95"] = float(np.quantile(res, .05)), float(np.quantile(res, .95))
    final = make_pipe(kind).fit(X, y)            # deployed model uses all Procedure 21 records
    joblib.dump(final, f"model_{name.lower()}.joblib", compress=3)
    return m, d

SPECS = {"CO": ("CO_Procedure_21", "CO", "rf"), "NOx": ("NOX_Procedure_21", "NOX", "hgb")}

def fit_final(name):
    """Fit the deployed model on all Procedure 21 records (used when saved files cannot be loaded)."""
    sheet, target, kind = SPECS[name]
    d = load(sheet, target)
    pipe = make_pipe(kind).fit(d[FEATURES], d[target])
    try: joblib.dump(pipe, f"model_{name.lower()}.joblib", compress=3)
    except Exception: pass
    return pipe

if __name__ == "__main__":
    out, frames = [], {}
    for name, sheet, target, kind in [("CO", "CO_Procedure_21", "CO", "rf"),
                                      ("NOx", "NOX_Procedure_21", "NOX", "hgb")]:
        m, d = run(name, sheet, target, kind); out.append(m); frames[name] = d
        print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()})
    json.dump(out, open("replicated_metrics.json", "w"), indent=2)
    # lookup tables for the app's dropdowns (observed values only)
    d = frames["CO"]
    opts = {c: sorted(d[c].dropna().astype(str).unique().tolist()) for c in CAT}
    opts["make_by_manufacturer"] = {k: sorted(v.astype(str).unique().tolist())
                                    for k, v in d.groupby("Certificate Manufacturer Name")["Represented Test Vehicle Make"]}
    opts["ranges"] = {c: [float(d[c].min()), float(d[c].median()), float(d[c].max())] for c in NUM}
    json.dump(opts, open("options.json", "w"), indent=1)
    keep = [GROUP, "Vehicle ID", "Represented Test Vehicle Model"] + FEATURES
    both = d[keep + ["CO"]].merge(frames["NOx"][keep + ["NOX"]], on=keep, how="outer")
    both.to_csv("epa_p21_reference.csv", index=False)
