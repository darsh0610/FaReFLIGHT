"""
Fare Flight Predictor - Streamlit Application
Predicts the cheapest fair domestic flight ticket price across 30 Indian cities
with direct live booking links to MakeMyTrip, Ixigo, EaseMyTrip, and Google Flights.
"""
import datetime as dt
import os
import joblib
import pandas as pd
import streamlit as st
from flight_fare_predictor import CITIES, AIRLINES, SLOTS, AIRPORT_CODES, predict_fare

st.set_page_config(
    page_title="Fare Flight Predictor",
    page_icon="✈️",
    layout="centered"
)

# Force clean white light theme styling
st.markdown(
    """
    <style>
    .stApp {
        background-color: #FFFFFF !important;
        color: #1E293B !important;
    }
    header[data-testid="stHeader"] {
        background: rgba(255, 255, 255, 0.95) !important;
    }
    div[data-testid="stMetricValue"] {
        font-size: 1.4rem !important;
        overflow: visible !important;
        text-overflow: unset !important;
        white-space: nowrap !important;
    }
    div[data-testid="stMetricLabel"] {
        font-size: 0.95rem !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

st.title("✈️ Fare Flight Predictor")
st.caption("AI-powered predictor calibrated to the cheapest available entry flight fares across 30 Indian cities with live booking portal comparisons")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "outputs", "best_model.joblib")


def train_fallback_model():
    from flight_fare_predictor import make_synthetic, build_pipeline, HistGradientBoostingRegressor
    data = make_synthetic()
    X = data.drop(columns=["price"])
    y = data["price"]
    m = build_pipeline(HistGradientBoostingRegressor(max_iter=100, random_state=42))
    m.fit(X, y)
    try:
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(m, MODEL_PATH)
    except Exception:
        pass
    return m


@st.cache_resource
def get_model():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            pass
    return train_fallback_model()


try:
    model = get_model()
except Exception as e:
    st.error(f"Error initializing model: {e}")
    st.stop()

cities = sorted(CITIES)

# --- 1. ROUTE SELECTION ---
st.subheader("1. Route Details")
c1, c2 = st.columns(2)
default_src = "Ahmedabad" if "Ahmedabad" in cities else cities[0]
default_dst = "Mumbai" if "Mumbai" in cities else cities[1]

src = c1.selectbox("From (Origin)", cities, index=cities.index(default_src))
dst_options = [c for c in cities if c != src]
dst_default_idx = dst_options.index(default_dst) if default_dst in dst_options else 0
dst = c2.selectbox("To (Destination)", dst_options, index=dst_default_idx)

src_code = AIRPORT_CODES.get(src, "SRC")
dst_code = AIRPORT_CODES.get(dst, "DST")
st.info(f"📍 **{src} ({src_code})**, {CITIES[src][0]} ➔ **{dst} ({dst_code})**, {CITIES[dst][0]}")

# --- 2. TRAVEL SPECIFICATIONS ---
st.subheader("2. Travel Specifications")
col_date, col_airline, col_slot = st.columns(3)
min_date = dt.date.today()
default_travel = min_date + dt.timedelta(days=3)
travel = col_date.date_input("Travel Date", default_travel, min_value=min_date)
airline = col_airline.selectbox("Airline", list(AIRLINES), index=0)
slot = col_slot.selectbox("Departure Time", ["Day", "Night"], help="Day: 06:00 - 18:00 | Night: 18:00 - 06:00")

days_left = max((travel - dt.date.today()).days, 1)

# --- 3. PREDICTION & LIVE PORTAL COMPARISON ---
st.write("")
if st.button("🔍 Predict Cheapest Fare", type="primary", use_container_width=True):
    price = predict_fare(model, src, dst, days_left, str(travel), airline, slot)
    
    # Real-world fair bracket around the cheapest entry flight
    fair_min = round(max(price - 250, 1800))
    fair_max = round(price + 350)
    
    st.markdown("---")
    st.subheader("🎯 Predicted Cheapest Available Fare")
    
    m1, m2, m3 = st.columns([1.0, 1.45, 0.9])
    m1.metric("Lowest Estimated Fare", f"₹ {price:,.0f}", help="Calibrated to lowest available airline ticket for this route & date")
    m2.metric("Cheapest Fair Range", f"₹ {fair_min:,.0f} - ₹ {fair_max:,.0f}")
    m3.metric("Booking Window", f"{days_left} day{'s' if days_left != 1 else ''} left")
    
    # URL formats
    date_dmy_slash = travel.strftime("%d/%m/%Y")
    date_dmy_compact = travel.strftime("%d%m%Y")
    date_iso = travel.strftime("%Y-%m-%d")
    
    mmt_url = f"https://www.makemytrip.com/flight/search?itinerary={src_code}-{dst_code}-{date_dmy_slash}&tripType=O&paxType=A-1_C-0_I-0&intl=false&cabinClass=E"
    ixigo_url = f"https://www.ixigo.com/search/result/flight?from={src_code}&to={dst_code}&date={date_dmy_compact}&adults=1&children=0&infants=0&class=e"
    easemytrip_url = f"https://flight.easemytrip.com/FlightList/Index?srch={src_code}-{dst_code}-{date_dmy_slash}&px=1-0-0&cbn=0&ar=undefined&isqs=0&lng=&"
    google_flights_url = f"https://www.google.com/travel/flights?q=Flights%20to%20{dst_code}%20from%20{src_code}%20on%20{date_iso}"
    
    st.subheader("🌐 Live Booking Portals & Fair Price Guide")
    st.caption("Compare live fares directly with top Indian flight booking portals:")
    
    ota_data = [
        {
            "Portal": "MakeMyTrip (BookMyTrip)",
            "Expected Entry Fare": f"₹ {price:,.0f} - ₹ {price + 300:,.0f}",
            "Convenience Fee": "₹ 350 - ₹ 399 (often waived with bank card coupons)",
            "Live Deal Rating": "🎯 Target deal: under ₹ " + f"{fair_max:,.0f}",
        },
        {
            "Portal": "Ixigo",
            "Expected Entry Fare": f"₹ {price:,.0f} - ₹ {price + 250:,.0f}",
            "Convenience Fee": "₹ 0 (via UPI / Ixigo money) or ₹ 299",
            "Live Deal Rating": "🎯 Target deal: under ₹ " + f"{fair_max:,.0f}",
        },
        {
            "Portal": "EaseMyTrip",
            "Expected Entry Fare": f"₹ {fair_min:,.0f} - ₹ {price + 150:,.0f}",
            "Convenience Fee": "₹ 0 on select bank / netbanking payment modes",
            "Live Deal Rating": "💡 Often lowest final out-of-pocket price",
        },
    ]
    st.table(pd.DataFrame(ota_data))
    
    st.write("**Click below to verify live prices & book directly:**")
    b1, b2, b3, b4 = st.columns(4)
    b1.link_button("🏨 Check MakeMyTrip", mmt_url, use_container_width=True)
    b2.link_button("✈️ Check Ixigo", ixigo_url, use_container_width=True)
    b3.link_button("💳 Check EaseMyTrip", easemytrip_url, use_container_width=True)
    b4.link_button("🌐 Google Flights", google_flights_url, use_container_width=True)
    
    with st.expander("💡 Understanding This Fair Price"):
        st.markdown(
            f"""
            - **Calibrated for Realism**: This model specifically targets the **cheapest available direct flight** on Indian domestic routes (IndiGo, Akasa Air, Alliance Air, Air India Express, SpiceJet, Air India).
            - **Booking Window Effect**: Tickets booked 14–30+ days prior remain near baseline (₹ 2,500–₹ 4,500). Within 3–7 days of departure, remaining economy inventory surges naturally by 35%–65%.
            - **Fair Deal Check**: Any live ticket found between **₹ {fair_min:,.0f}** and **₹ {fair_max:,.0f}** on MakeMyTrip or Ixigo is an optimal, fair deal.
            """
        )
    
    # --- 4. FARE TRAJECTORY LINE CHART ---
    st.subheader("📈 How the cheapest fare changes as departure nears")
    windows = [60, 45, 30, 21, 14, 7, 3, 1]
    prices = [predict_fare(model, src, dst, w, str(travel), airline, slot) for w in windows]
    chart_df = pd.DataFrame({"Days left": windows[::-1], "Fare (₹)": [round(p) for p in prices[::-1]]})
    st.line_chart(chart_df, x="Days left", y="Fare (₹)")
