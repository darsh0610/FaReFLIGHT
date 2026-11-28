"""
Fare Flight Predictor (v2) - Regression Project
===============================================
Predicts domestic flight ticket price (INR) across 30 Indian cities / 24 states & UTs.

Target (Y): price (Rs)
Features (X):
  - booking window  : days_left
  - route           : source_city, destination_city, source_state, destination_state,
                      distance_km (haversine), same_state, hub_to_hub
  - flight          : duration_h, stops, airline, departure_time
  - calendar/season : travel_month, day_of_week, is_weekend, peak_season
  - demand          : tourist_destination

Usage:
    python flight_fare_predictor.py                    # synthetic India dataset
    python flight_fare_predictor.py Clean_Dataset.csv  # real Kaggle data (6 metro cities)

NOTE: Synthetic data mimics real airline revenue-management behaviour. For your
final report, also run on a real dataset and compare results.
"""
import sys
import os
import warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import joblib

from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.compose import ColumnTransformer, TransformedTargetRegressor
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

warnings.filterwarnings("ignore")
try:
    from xgboost import XGBRegressor
except ImportError:
    XGBRegressor = None
try:
    from lightgbm import LGBMRegressor
except ImportError:
    LGBMRegressor = None

OUT = "outputs"
os.makedirs(OUT, exist_ok=True)
RNG = np.random.default_rng(42)

# ------------------------------------------------------------------ INDIA MASTER DATA
# city: (state / UT, latitude, longitude, is_major_hub, is_tourist_destination)
CITIES = {
    "Delhi":              ("Delhi",            28.61, 77.21, 1, 0),
    "Mumbai":             ("Maharashtra",      19.08, 72.88, 1, 0),
    "Pune":               ("Maharashtra",      18.52, 73.86, 0, 0),
    "Nagpur":             ("Maharashtra",      21.15, 79.09, 0, 0),
    "Bengaluru":          ("Karnataka",        12.97, 77.59, 1, 0),
    "Hyderabad":          ("Telangana",        17.39, 78.49, 1, 0),
    "Chennai":            ("Tamil Nadu",       13.08, 80.27, 1, 0),
    "Coimbatore":         ("Tamil Nadu",       11.02, 76.96, 0, 0),
    "Kolkata":            ("West Bengal",      22.57, 88.36, 1, 0),
    "Ahmedabad":          ("Gujarat",          23.02, 72.57, 1, 0),
    "Surat":              ("Gujarat",          21.17, 72.83, 0, 0),
    "Jaipur":             ("Rajasthan",        26.91, 75.79, 0, 1),
    "Udaipur":            ("Rajasthan",        24.58, 73.68, 0, 1),
    "Lucknow":            ("Uttar Pradesh",    26.85, 80.95, 0, 0),
    "Varanasi":           ("Uttar Pradesh",    25.32, 83.00, 0, 1),
    "Patna":              ("Bihar",            25.59, 85.14, 0, 0),
    "Bhubaneswar":        ("Odisha",           20.30, 85.82, 0, 0),
    "Guwahati":           ("Assam",            26.14, 91.74, 0, 0),
    "Kochi":              ("Kerala",            9.93, 76.27, 0, 1),
    "Thiruvananthapuram": ("Kerala",            8.52, 76.94, 0, 1),
    "Goa":                ("Goa",              15.38, 73.83, 0, 1),
    "Chandigarh":         ("Chandigarh",       30.73, 76.78, 0, 0),
    "Amritsar":           ("Punjab",           31.63, 74.87, 0, 1),
    "Srinagar":           ("Jammu & Kashmir",  34.08, 74.80, 0, 1),
    "Indore":             ("Madhya Pradesh",   22.72, 75.86, 0, 0),
    "Bhopal":             ("Madhya Pradesh",   23.26, 77.41, 0, 0),
    "Ranchi":             ("Jharkhand",        23.34, 85.31, 0, 0),
    "Raipur":             ("Chhattisgarh",     21.25, 81.63, 0, 0),
    "Visakhapatnam":      ("Andhra Pradesh",   17.69, 83.22, 0, 0),
    "Dehradun":           ("Uttarakhand",      30.32, 78.03, 0, 1),
    "Port Blair":         ("Andaman & Nicobar", 11.62, 92.73, 0, 1),
}
AIRPORT_CODES = {
    "Delhi": "DEL", "Mumbai": "BOM", "Pune": "PNQ", "Nagpur": "NAG",
    "Bengaluru": "BLR", "Hyderabad": "HYD", "Chennai": "MAA", "Coimbatore": "CJB",
    "Kolkata": "CCU", "Ahmedabad": "AMD", "Surat": "STV", "Jaipur": "JAI",
    "Udaipur": "UDR", "Lucknow": "LKO", "Varanasi": "VNS", "Patna": "PAT",
    "Bhubaneswar": "BBI", "Guwahati": "GAU", "Kochi": "COK", "Thiruvananthapuram": "TRV",
    "Goa": "GOI", "Chandigarh": "IXC", "Amritsar": "ATQ", "Srinagar": "SXR",
    "Indore": "IDR", "Bhopal": "BHO", "Ranchi": "IXR", "Raipur": "RPR",
    "Visakhapatnam": "VTZ", "Dehradun": "DED", "Port Blair": "IXZ",
}
AIRLINES = {"IndiGo": 1.00, "Air India": 1.25, "Akasa Air": 0.95,
            "Air India Express": 0.92, "SpiceJet": 0.88}
AIRLINE_P = [0.50, 0.22, 0.08, 0.12, 0.08]
SLOTS = {"Day": 1.05, "Night": 0.95}

NUM_COLS = ["days_left", "distance_km", "duration_h", "stops", "travel_month",
            "day_of_week", "is_weekend", "peak_season", "same_state",
            "hub_to_hub", "tourist_destination"]
CAT_COLS = ["airline", "departure_time", "source_city", "destination_city",
            "source_state", "destination_state"]
TARGET = "price"


def haversine(lat1, lon1, lat2, lon2):
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dphi, dl = p2 - p1, np.radians(lon2 - lon1)
    a = np.sin(dphi / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return 2 * r * np.arcsin(np.sqrt(a))


def is_peak(dates):
    """Approximate Indian peak travel windows (replace with an exact holiday calendar if needed):
    Holi (Mar 1-25), summer vacation (May 10-Jun 15), Independence Day weekend (Aug 12-17),
    Dussehra-Durga Puja-Diwali (Oct 10-Nov 15), Christmas-New Year (Dec 20-Jan 3)."""
    m, d = dates.month, dates.day
    md = m * 100 + d
    return (((md >= 301) & (md <= 325)) | ((md >= 510) & (md <= 615)) |
            ((md >= 812) & (md <= 817)) | ((md >= 1010) & (md <= 1115)) |
            (md >= 1220) | (md <= 103)).astype(int)


# ------------------------------------------------------------------ 1. DATA
def make_synthetic(n=20000):
    names = list(CITIES)
    src, dst = [], []
    while len(src) < n:
        a, b = RNG.choice(names, 2, replace=False)
        # busier hubs appear more often
        w = 1 + 2 * (CITIES[a][3] + CITIES[b][3])
        if RNG.random() < w / 5:
            src.append(a); dst.append(b)
    df = pd.DataFrame({"source_city": src, "destination_city": dst})

    for side, col in (("source", "source_city"), ("destination", "destination_city")):
        df[f"{side}_state"] = df[col].map(lambda c: CITIES[c][0])
        df[f"{side}_lat"] = df[col].map(lambda c: CITIES[c][1])
        df[f"{side}_lon"] = df[col].map(lambda c: CITIES[c][2])
    df["distance_km"] = haversine(df.source_lat, df.source_lon,
                                  df.destination_lat, df.destination_lon).round(0)
    df["same_state"] = (df.source_state == df.destination_state).astype(int)
    df["hub_to_hub"] = (df.source_city.map(lambda c: CITIES[c][3]) &
                        df.destination_city.map(lambda c: CITIES[c][3])).astype(int)
    df["tourist_destination"] = df.destination_city.map(lambda c: CITIES[c][4])

    # stops: non-stop mostly hub-to-hub / big routes, connections for small-city pairs
    any_hub = df.source_city.map(lambda c: CITIES[c][3]) | df.destination_city.map(lambda c: CITIES[c][3])
    p_nonstop = np.where(df.hub_to_hub == 1, 0.85, np.where(any_hub == 1, 0.55, 0.15))
    r = RNG.random(len(df))
    df["stops"] = np.where(r < p_nonstop, 0, np.where(r < p_nonstop + (1 - p_nonstop) * 0.85, 1, 2))
    df["duration_h"] = (df.distance_km / 740 + 0.6 + df.stops * RNG.uniform(2.0, 3.5, len(df))
                        + RNG.normal(0, 0.15, len(df))).clip(0.8).round(2)

    df["airline"] = RNG.choice(list(AIRLINES), len(df), p=AIRLINE_P)
    df["departure_time"] = RNG.choice(list(SLOTS), len(df))
    df["days_left"] = np.minimum(RNG.geometric(0.045, len(df)), 90)

    dep = pd.Timestamp("2026-12-01") + pd.to_timedelta(RNG.integers(0, 365, len(df)), unit="D")
    df["travel_month"] = dep.month
    df["day_of_week"] = dep.dayofweek
    df["is_weekend"] = (dep.dayofweek >= 4).astype(int)       # Fri-Sun demand
    df["peak_season"] = is_peak(dep)

    base = 1500 + 3.0 * df.distance_km
    urgency = 1 + 2.3 * np.exp(-df.days_left / 7)              # non-linear booking-window curve
    price = (base * urgency
             * df.airline.map(AIRLINES) * df.departure_time.map(SLOTS)
             * (1 - 0.06 * df.stops)
             * np.where(df.peak_season == 1, 1.30, 1.0)
             * np.where(df.is_weekend == 1, 1.08, 1.0)
             * np.where(df.tourist_destination == 1, 1.12, 1.0)
             * np.where(df.hub_to_hub == 1, 0.92, 1.0)         # competition lowers fares
             * RNG.normal(1, 0.07, len(df)))
    df[TARGET] = price.clip(1800).round(0)
    return df


def load_data(path=None):
    if path and os.path.exists(path):
        df = pd.read_csv(path)
        df = df.drop(columns=[c for c in df.columns if c.startswith("Unnamed")], errors="ignore")
        if "class" in df.columns:
            df = df[df["class"] == "Economy"]
        df = df.rename(columns={"source_city": "source_city", "destination_city": "destination_city",
                                "duration": "duration_h"})
        df["stops"] = df["stops"].map({"zero": 0, "one": 1, "two_or_more": 2}).fillna(df["stops"])
        slot_map = {
            "Early_Morning": "Day", "Morning": "Day", "Afternoon": "Day",
            "Evening": "Night", "Night": "Night", "Late_Night": "Night",
            "Day": "Day", "Night": "Night"
        }
        df["departure_time"] = df["departure_time"].str.replace(" ", "_").map(slot_map).fillna("Day")
        df["source_city"] = df["source_city"].replace({"Bangalore": "Bengaluru"})
        df["destination_city"] = df["destination_city"].replace({"Bangalore": "Bengaluru"})
        for side in ("source", "destination"):
            c = f"{side}_city"
            df[f"{side}_state"] = df[c].map(lambda x: CITIES.get(x, ("Unknown",))[0])
            df[f"{side}_lat"] = df[c].map(lambda x: CITIES[x][1])
            df[f"{side}_lon"] = df[c].map(lambda x: CITIES[x][2])
        df["distance_km"] = haversine(df.source_lat, df.source_lon,
                                      df.destination_lat, df.destination_lon).round(0)
        df["same_state"] = (df.source_state == df.destination_state).astype(int)
        df["hub_to_hub"] = 1
        df["tourist_destination"] = df.destination_city.map(lambda c: CITIES[c][4])
        # real dataset has no travel date -> neutral calendar features
        for c in ("travel_month", "day_of_week", "is_weekend", "peak_season"):
            df[c] = 0
        print(f"Loaded real dataset: {df.shape}")
    else:
        df = make_synthetic()
        print(f"Using SYNTHETIC India dataset: {df.shape}")
    return df[NUM_COLS + CAT_COLS + [TARGET]].dropna().reset_index(drop=True)


# ------------------------------------------------------------------ 2. EDA
def run_eda(df):
    print("\n--- Head ---\n", df.head())
    print("\n--- Describe ---\n", df[["days_left", "distance_km", "duration_h", TARGET]].describe().round(1))

    fig, ax = plt.subplots(2, 3, figsize=(18, 9))
    df.groupby("days_left")[TARGET].mean().plot(ax=ax[0, 0])
    ax[0, 0].set(title="Avg fare vs days left (non-linear)", ylabel="Rs")

    ax[0, 1].scatter(df.distance_km, df[TARGET], s=3, alpha=0.2)
    ax[0, 1].set(title="Fare vs distance", xlabel="km", ylabel="Rs")

    df.groupby("airline")[TARGET].mean().sort_values().plot(kind="barh", ax=ax[0, 2], title="Avg fare by airline")

    df.groupby("source_state")[TARGET].mean().sort_values().tail(12).plot(
        kind="barh", ax=ax[1, 0], title="Avg fare by origin state (top 12)")
    df.groupby("travel_month")[TARGET].mean().plot(kind="bar", ax=ax[1, 1], title="Avg fare by travel month")
    df.groupby("peak_season")[TARGET].mean().rename({0: "Normal", 1: "Peak"}).plot(
        kind="bar", ax=ax[1, 2], title="Peak vs normal season")
    plt.tight_layout(); plt.savefig(f"{OUT}/eda.png", dpi=110); plt.close()


# ------------------------------------------------------------------ 3. MODELS
def build_pipeline(model, log_target=True):
    pre = ColumnTransformer([
        ("num", StandardScaler(), NUM_COLS),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CAT_COLS),
    ])
    pipe = Pipeline([("prep", pre), ("model", model)])
    if log_target:  # airline prices are right-skewed -> model log(price)
        return TransformedTargetRegressor(regressor=pipe, func=np.log1p, inverse_func=np.expm1)
    return pipe


def get_models():
    m = {
        "Linear Regression": LinearRegression(),
        "Ridge": Ridge(alpha=1.0),
        "Random Forest": RandomForestRegressor(n_estimators=200, min_samples_leaf=2, n_jobs=-1, random_state=42),
        "HistGradientBoosting": HistGradientBoostingRegressor(max_iter=400, learning_rate=0.08, random_state=42),
    }
    if XGBRegressor:
        m["XGBoost"] = XGBRegressor(n_estimators=500, learning_rate=0.06, max_depth=7,
                                    subsample=0.9, colsample_bytree=0.9, n_jobs=-1, random_state=42)
    if LGBMRegressor:
        m["LightGBM"] = LGBMRegressor(n_estimators=600, learning_rate=0.05, num_leaves=63,
                                      subsample=0.9, colsample_bytree=0.9, random_state=42, verbose=-1)
    return m


def evaluate(df):
    X, y = df[NUM_COLS + CAT_COLS], df[TARGET]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=42)

    rows, fitted = [], {}
    for name, m in get_models().items():
        pipe = build_pipeline(m).fit(X_tr, y_tr)
        pred = pipe.predict(X_te)
        cv = cross_val_score(build_pipeline(m), X_tr, y_tr, cv=3, scoring="r2").mean()
        rows.append({
            "Model": name,
            "MAE (Rs)": mean_absolute_error(y_te, pred),
            "RMSE (Rs)": np.sqrt(mean_squared_error(y_te, pred)),
            "MAPE %": np.mean(np.abs((y_te - pred) / y_te)) * 100,
            "R2": r2_score(y_te, pred),
            "CV R2": cv,
        })
        fitted[name] = pipe
    results = pd.DataFrame(rows).sort_values("R2", ascending=False).round(3)
    print("\n--- Model comparison ---\n", results.to_string(index=False))
    results.to_csv(f"{OUT}/model_results.csv", index=False)
    return results, fitted, X_te, y_te


# ------------------------------------------------------------------ 4. PLOTS + ANALYSIS
def make_plots(results, fitted, X_te, y_te):
    best_name = results.iloc[0]["Model"]
    best = fitted[best_name]
    pred = best.predict(X_te)

    plt.figure(figsize=(6, 6))
    plt.scatter(y_te, pred, s=4, alpha=0.3)
    lim = [y_te.min(), y_te.max()]
    plt.plot(lim, lim, "r--"); plt.xlabel("Actual (Rs)"); plt.ylabel("Predicted (Rs)")
    plt.title(f"Actual vs Predicted - {best_name}")
    plt.tight_layout(); plt.savefig(f"{OUT}/actual_vs_pred.png", dpi=110); plt.close()

    plt.figure(figsize=(7, 4))
    plt.hist(y_te - pred, bins=60); plt.title("Residuals (Rs)")
    plt.tight_layout(); plt.savefig(f"{OUT}/residuals.png", dpi=110); plt.close()

    plt.figure(figsize=(8, 4))
    plt.bar(results["Model"], results["R2"]); plt.xticks(rotation=25, ha="right")
    plt.ylim(max(0, results["R2"].min() - 0.05), 1); plt.title("R2 by model")
    plt.tight_layout(); plt.savefig(f"{OUT}/model_comparison.png", dpi=110); plt.close()

    # permutation importance on ORIGINAL features (works for every model, readable names)
    sample = X_te.sample(min(3000, len(X_te)), random_state=0)
    imp = permutation_importance(best, sample, y_te.loc[sample.index], n_repeats=5,
                                 random_state=0, scoring="r2", n_jobs=-1)
    s = pd.Series(imp.importances_mean, index=sample.columns).sort_values()
    s.plot(kind="barh", figsize=(7, 6), title=f"Permutation importance - {best_name}")
    plt.tight_layout(); plt.savefig(f"{OUT}/feature_importance.png", dpi=110); plt.close()

    # error by origin state: where does the model struggle?
    err = pd.DataFrame({"state": X_te["source_state"], "ae": np.abs(y_te - pred)})
    err.groupby("state")["ae"].mean().sort_values().plot(kind="barh", figsize=(7, 8),
                                                        title="MAE by origin state (Rs)")
    plt.tight_layout(); plt.savefig(f"{OUT}/error_by_state.png", dpi=110); plt.close()

    joblib.dump(best, f"{OUT}/best_model.joblib")
    print(f"\nBest model: {best_name} -> {OUT}/best_model.joblib")
    return best


# ------------------------------------------------------------------ 5. PREDICTION API
def predict_fare(model, source, destination, days_left, travel_date, airline="IndiGo",
                 departure_time="Day", stops=None):
    """Predict fare (Rs) for an Indian domestic route."""
    s, d = CITIES[source], CITIES[destination]
    dist = float(haversine(s[1], s[2], d[1], d[2]))
    hub = int(s[3] and d[3])
    if stops is None:
        stops = 0 if hub else 1
    dt = pd.Timestamp(travel_date)
    row = pd.DataFrame([{
        "days_left": days_left, "distance_km": round(dist), "duration_h": round(dist / 740 + 0.6 + stops * 2.7, 2),
        "stops": stops, "travel_month": dt.month, "day_of_week": dt.dayofweek,
        "is_weekend": int(dt.dayofweek >= 4), "peak_season": int(is_peak(pd.DatetimeIndex([dt]))[0]),
        "same_state": int(s[0] == d[0]), "hub_to_hub": hub, "tourist_destination": d[4],
        "airline": airline, "departure_time": departure_time,
        "source_city": source, "destination_city": destination,
        "source_state": s[0], "destination_state": d[0],
    }])
    return float(model.predict(row)[0])


def demo(model):
    print("\n--- Demo: Ahmedabad -> Delhi, IndiGo, Day, travel 15 Jan 2027 ---")
    for dl in [60, 30, 14, 7, 3, 1]:
        p = predict_fare(model, "Ahmedabad", "Delhi", dl, "2027-01-15", departure_time="Day")
        print(f"  {dl:>2} days before -> Rs {p:,.0f}")
    print("\n--- Same booking window (14 days) on popular Indian routes ---")
    for a, b in [("Delhi", "Mumbai"), ("Ahmedabad", "Goa"), ("Kolkata", "Guwahati"),
                 ("Bengaluru", "Kochi"), ("Delhi", "Srinagar"), ("Chennai", "Port Blair")]:
        print(f"  {a:>10} -> {b:<12} Rs {predict_fare(model, a, b, 14, '2027-03-10'):>7,.0f}")


if __name__ == "__main__":
    data = load_data(sys.argv[1] if len(sys.argv) > 1 else None)
    run_eda(data)
    res, fitted, X_te, y_te = evaluate(data)
    best = make_plots(res, fitted, X_te, y_te)
    demo(best)
    print(f"\nPlots + model saved in ./{OUT}/")
