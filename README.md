# ✈️ FaReFLIGHT: Domestic Flight Fare Regression Predictor

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://fareflight.streamlit.app)  
**🌐 Live Web Application:** [https://fareflight.streamlit.app](https://fareflight.streamlit.app)

An end-to-end **Regression Modeling** project ($R^2 = 0.985$, $\text{MAE} = ₹193.60$) and interactive **Streamlit** dashboard predicting fair domestic flight ticket prices across **30 Indian cities** spanning **24 States and Union Territories** with live booking website integrations (Ixigo, MakeMyTrip, EaseMyTrip, Google Flights).

FaReFLIGHT models realistic airline revenue-management dynamics, incorporating non-linear booking window urgency curves, geospatial distance, festive seasons, weekend peaks, Day/Night flight demand, and airline pricing tiers.

---

## 🌟 Key Features

- **Geospatial & Route Modeling**: Computes great-circle flight distance using the Haversine formula across 30 major Indian domestic hubs.
- **Dynamic Pricing & Urgency Curves**: Models ticket escalation as departure approaches using exponential urgency curves.
- **Day & Night Flight Options**: Departure timing tailored to Day (06:00 - 18:00) and Night (18:00 - 06:00) flight schedules.
- **Indian Holiday & Peak Season Calendar**: Identifies peak travel windows (Holi, Summer vacation, Independence Day, Diwali/Dussehra, Christmas/New Year).
- **Multiple Regression Algorithms**: Evaluates Linear Regression, Ridge, Random Forest, HistGradientBoosting, LightGBM, and XGBoost with automated hyperparameter tuning.
- **Sklearn Pipeline**: Target transformation with $\log(1 + y)$ and $\exp(y) - 1$ handling price skewness, along with standardized numeric scaling and categorical one-hot encoding.
- **Fair Booking Portal Comparison**: Compares fair prices against major Indian flight portals (**Ixigo**, **MakeMyTrip / BookMyTrip**, **EaseMyTrip**) with pre-filled direct search links and fair price transparency breakdowns.
- **Interactive Streamlit Web App**: Select origin/destination, travel dates, airlines, and departure slots to get instant fair fare estimates and a dynamic price trajectory graph.

---

## 📊 Model Performance Comparison

Trained and cross-validated across domestic routes targeting lowest market entry fares:

| Model | MAE (₹) | RMSE (₹) | MAPE (%) | $R^2$ Score | CV $R^2$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **HistGradientBoosting** *(Selected)* | **₹193.60** | **₹267.26** | **3.48%** | **0.985** | **0.985** |
| **LightGBM** | ₹194.22 | ₹267.87 | 3.50% | 0.985 | 0.985 |
| **XGBoost** | ₹195.21 | ₹270.41 | 3.52% | 0.985 | 0.984 |
| **Random Forest** | ₹246.60 | ₹352.27 | 4.32% | 0.974 | 0.971 |
| **Ridge** | ₹716.40 | ₹975.57 | 12.51% | 0.804 | 0.804 |
| **Linear Regression** | ₹716.40 | ₹975.57 | 12.51% | 0.804 | 0.804 |

---

## 📈 Visualizations & Diagnostics

| Exploratory Data Analysis | Model Performance Comparison |
| :---: | :---: |
| ![EDA](eda.png) | ![Model Comparison](model_comparison.png) |

| Feature Importance | Error by State |
| :---: | :---: |
| ![Feature Importance](feature_importance.png) | ![Error by State](error_by_state.png) |

---

## 🚀 Quick Start

### 1. Installation

Clone this repository and install the dependencies:

```bash
git clone https://github.com/<your-username>/FaReFLIGHT.git
cd FaReFLIGHT
pip install -r requirements.txt
```

### 2. Train the Model

To train the regression models, run EDA, generate plots, and export the best model:

```bash
python flight_fare_predictor.py
```

*Note: You can also pass a real Kaggle dataset (e.g., `Clean_Dataset.csv`):*
```bash
python flight_fare_predictor.py Clean_Dataset.csv
```

### 3. Run the Streamlit Web Application

Launch the interactive web UI:

```bash
streamlit run app.py
```

The app will start at `http://localhost:8501`.

---

## 📂 Project Structure

```text
FaReFLIGHT/
├── app.py                     # Streamlit frontend app
├── flight_fare_predictor.py   # Machine learning pipeline, feature engineering, and model training
├── requirements.txt           # Project dependencies
├── .gitignore                 # Git ignore rules
├── README.md                  # Project documentation
├── outputs/
│   ├── best_model.joblib      # Serialized trained model
│   ├── model_results.csv      # Model metrics comparison
│   ├── actual_vs_pred.png     # Prediction accuracy scatter plot
│   └── residuals.png          # Residual error distribution
├── eda.png                    # Exploratory Data Analysis plots
├── model_comparison.png       # R2 performance comparison bar chart
├── feature_importance.png     # Permutation feature importance analysis
└── error_by_state.png         # Mean absolute error by origin state
```

---

## 📜 License

MIT License. Feel free to use and adapt this project!
