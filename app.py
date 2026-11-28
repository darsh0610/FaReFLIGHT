import datetime as dt, os, joblib, pandas as pd, streamlit as st
from flight_fare_predictor import CITIES, AIRLINES, AIRPORT_CODES, predict_fare

st.set_page_config(page_title="Fare Flight Predictor", page_icon="✈️", layout="centered")
st.markdown("<style>div[data-testid='stMetricValue']{font-size:1.4rem!important;overflow:visible!important}</style>", unsafe_allow_html=True)
st.title("✈️ Fare Flight Predictor")
st.caption("AI-powered predictor calibrated to cheapest entry flight fares across 30 Indian cities with live booking portal comparisons")

MODEL_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs", "best_model.joblib")

@st.cache_resource
def get_model():
    if os.path.exists(MODEL_PATH):
        try: return joblib.load(MODEL_PATH)
        except Exception: pass
    from flight_fare_predictor import make_synthetic, build_pipeline, HistGradientBoostingRegressor
    df = make_synthetic()
    m = build_pipeline(HistGradientBoostingRegressor(max_iter=100, random_state=42)).fit(df.drop(columns=["price"]), df["price"])
    os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
    joblib.dump(m, MODEL_PATH)
    return m

model = get_model()
cities = sorted(CITIES)

# --- 1. ROUTE & TRAVEL SPECIFICATIONS ---
st.subheader("1. Route Details")
c1, c2 = st.columns(2)
src = c1.selectbox("From (Origin)", cities, index=cities.index("Ahmedabad") if "Ahmedabad" in cities else 0)
dst_opts = [c for c in cities if c != src]
dst = c2.selectbox("To (Destination)", dst_opts, index=dst_opts.index("Mumbai") if "Mumbai" in dst_opts else 0)

s_code, d_code = AIRPORT_CODES.get(src, "SRC"), AIRPORT_CODES.get(dst, "DST")
st.info(f"📍 **{src} ({s_code})**, {CITIES[src][0]} ➔ **{dst} ({d_code})**, {CITIES[dst][0]}")

st.subheader("2. Travel Specifications")
c_date, c_air, c_slot = st.columns(3)
today = dt.date.today()
travel = c_date.date_input("Travel Date", today + dt.timedelta(days=3), min_value=today)
airline = c_air.selectbox("Airline", list(AIRLINES), index=0)
slot = c_slot.selectbox("Departure Time", ["Day", "Night"], help="Day: 06:00 - 18:00 | Night: 18:00 - 06:00")
days_left = max((travel - today).days, 1)

# --- 3. PREDICTION & LIVE PORTAL COMPARISON ---
if st.button("🔍 Predict Cheapest Fare", type="primary", use_container_width=True):
    price = predict_fare(model, src, dst, days_left, str(travel), airline, slot)
    fair_min, fair_max = round(max(price - 250, 1800)), round(price + 350)

    st.markdown("---")
    st.subheader("🎯 Predicted Cheapest Available Fare")
    m1, m2, m3 = st.columns([1.0, 1.45, 0.9])
    m1.metric("Lowest Estimated Fare", f"₹ {price:,.0f}", help="Calibrated to lowest available entry ticket")
    m2.metric("Cheapest Fair Range", f"₹ {fair_min:,.0f} - ₹ {fair_max:,.0f}")
    m3.metric("Booking Window", f"{days_left} day{'s' if days_left != 1 else ''} left")

    d_slash, d_comp, d_iso = travel.strftime("%d/%m/%Y"), travel.strftime("%d%m%Y"), travel.strftime("%Y-%m-%d")
    urls = {
        "🏨 Check MakeMyTrip": f"https://www.makemytrip.com/flight/search?itinerary={s_code}-{d_code}-{d_slash}&tripType=O&paxType=A-1_C-0_I-0&intl=false&cabinClass=E",
        "✈️ Check Ixigo": f"https://www.ixigo.com/search/result/flight?from={s_code}&to={d_code}&date={d_comp}&adults=1&children=0&infants=0&class=e",
        "💳 Check EaseMyTrip": f"https://flight.easemytrip.com/FlightList/Index?srch={s_code}-{d_code}-{d_slash}&px=1-0-0&cbn=0&ar=undefined&isqs=0&lng=&",
        "🌐 Google Flights": f"https://www.google.com/travel/flights?q=Flights%20to%20{d_code}%20from%20{s_code}%20on%20{d_iso}"
    }

    st.subheader("🌐 Live Booking Portals & Fair Price Guide")
    st.caption("Compare live fares directly with top Indian flight booking portals:")
    st.table(pd.DataFrame([
        {"Portal": "MakeMyTrip (BookMyTrip)", "Expected Entry Fare": f"₹ {price:,.0f} - ₹ {price+300:,.0f}", "Convenience Fee": "₹ 350 - ₹ 399 (often waived via bank coupons)", "Live Deal Rating": f"🎯 Target deal: under ₹ {fair_max:,.0f}"},
        {"Portal": "Ixigo", "Expected Entry Fare": f"₹ {price:,.0f} - ₹ {price+250:,.0f}", "Convenience Fee": "₹ 0 (via UPI / Ixigo money) or ₹ 299", "Live Deal Rating": f"🎯 Target deal: under ₹ {fair_max:,.0f}"},
        {"Portal": "EaseMyTrip", "Expected Entry Fare": f"₹ {fair_min:,.0f} - ₹ {price+150:,.0f}", "Convenience Fee": "₹ 0 on select bank / netbanking payment modes", "Live Deal Rating": "💡 Often lowest final out-of-pocket price"}
    ]))

    st.write("**Click below to verify live prices & book directly:**")
    btn_cols = st.columns(4)
    for col, (name, link) in zip(btn_cols, urls.items()):
        col.link_button(name, link, use_container_width=True)

    with st.expander("💡 Understanding This Fair Price"):
        st.markdown(f"""
        - **Calibrated for Realism**: Targets cheapest available direct flights (IndiGo, Akasa, Air India Express, SpiceJet, Air India).
        - **Booking Window Effect**: Tickets booked 14–30+ days prior remain near baseline. Within 3–7 days, inventory surges 35%–65%.
        - **Fair Deal Check**: Any live ticket between **₹ {fair_min:,.0f}** and **₹ {fair_max:,.0f}** on MakeMyTrip or Ixigo is an optimal fair deal.
        """)

    st.subheader("📈 How the cheapest fare changes as departure nears")
    windows = [60, 45, 30, 21, 14, 7, 3, 1]
    prices = [predict_fare(model, src, dst, w, str(travel), airline, slot) for w in windows]
    st.line_chart(pd.DataFrame({"Days left": windows[::-1], "Fare (₹)": [round(p) for p in prices[::-1]]}), x="Days left", y="Fare (₹)")
