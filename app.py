"""
Fare Flight Predictor - Streamlit Application
Interactive domestic flight fare predictor with fair market pricing
and direct booking links (Ixigo, MakeMyTrip, EaseMyTrip, Google Flights).
"""
import datetime as dt
import joblib
import pandas as pd
import streamlit as st
from flight_fare_predictor import CITIES, AIRLINES, SLOTS, AIRPORT_CODES, predict_fare

st.set_page_config(
    page_title="Fare Flight Predictor",
    page_icon="✈️",
    layout="centered"
)

st.title("✈️ Fare Flight Predictor")
st.caption("AI-powered fair domestic flight fare prediction across 30 Indian cities with live booking portal comparisons")


@st.cache_resource
def load_model():
    return joblib.load("outputs/best_model.joblib")


try:
    model = load_model()
except Exception as e:
    st.error(f"Error loading model: {e}. Please run 'python flight_fare_predictor.py' first.")
    st.stop()

cities = sorted(CITIES)

# --- ROUTE SELECTION ---
st.subheader("1. Route Details")
c1, c2 = st.columns(2)
default_src = "Ahmedabad" if "Ahmedabad" in cities else cities[0]
default_dst = "Goa" if "Goa" in cities else cities[1]

src = c1.selectbox("From (Origin)", cities, index=cities.index(default_src))
dst_options = [c for c in cities if c != src]
dst_default_idx = dst_options.index(default_dst) if default_dst in dst_options else 0
dst = c2.selectbox("To (Destination)", dst_options, index=dst_default_idx)

src_code = AIRPORT_CODES.get(src, "SRC")
dst_code = AIRPORT_CODES.get(dst, "DST")
st.info(f"📍 **{src} ({src_code})**, {CITIES[src][0]} ➔ **{dst} ({dst_code})**, {CITIES[dst][0]}")

# --- FLIGHT SPECIFICATIONS ---
st.subheader("2. Travel Specifications")
col_date, col_airline = st.columns(2)
min_date = dt.date.today()
default_travel = min_date + dt.timedelta(days=14)
travel = col_date.date_input("Travel Date", default_travel, min_value=min_date)
airline = col_airline.selectbox("Airline", list(AIRLINES), index=0)

col_slot, col_stops = st.columns(2)
# Only Day and Night flights as requested
slot = col_slot.selectbox("Departure Time", ["Day", "Night"], help="Day: 06:00 - 18:00 | Night: 18:00 - 06:00")
stops = col_stops.radio("Stops", [0, 1, 2], horizontal=True, format_func=lambda x: "Non-stop" if x == 0 else f"{x} Stop{'s' if x > 1 else ''}")

days_left = max((travel - dt.date.today()).days, 1)

# --- PREDICTION BUTTON ---
st.write("")
if st.button("🔍 Predict Fair Fare", type="primary", use_container_width=True):
    price = predict_fare(model, src, dst, days_left, str(travel), airline, slot, stops)
    
    # Fair price benchmarks across booking platforms
    # Platform convenience fees range between Rs 0 (UPI/promos) and Rs 399
    fair_min = round(max(price - 350, 1800))
    fair_max = round(price + 450)
    
    st.markdown("---")
    st.subheader("🎯 Estimated Fair Fare")
    
    m1, m2, m3 = st.columns(3)
    m1.metric("Predicted Fair Fare", f"₹ {price:,.0f}")
    m2.metric("Fair Market Range", f"₹ {fair_min:,.0f} - ₹ {fair_max:,.0f}")
    m3.metric("Booking Window", f"{days_left} day{'s' if days_left != 1 else ''} left")
    
    # --- FAIR COMPARISON ACROSS BOOKING WEBSITES ---
    st.subheader("🌐 Fair Booking Portal Price Comparison")
    st.write(
        "Airline base fares fluctuate dynamically across OTAs (Online Travel Agencies) based on convenience fees and active coupon codes. "
        "Here is what to expect on top booking sites for this flight:"
    )
    
    # URL formats
    date_dmy_slash = travel.strftime("%d/%m/%Y")
    date_dmy_compact = travel.strftime("%d%m%Y")
    date_iso = travel.strftime("%Y-%m-%d")
    
    ixigo_url = f"https://www.ixigo.com/search/result/flight?from={src_code}&to={dst_code}&date={date_dmy_compact}&adults=1&children=0&infants=0&class=e"
    mmt_url = f"https://www.makemytrip.com/flight/search?itinerary={src_code}-{dst_code}-{date_dmy_slash}&tripType=O&paxType=A-1_C-0_I-0&intl=false&cabinClass=E"
    easemytrip_url = f"https://flight.easemytrip.com/FlightList/Index?srch={src_code}-{dst_code}-{date_dmy_slash}&px=1-0-0&cbn=0&ar=undefined&isqs=0&lng=&"
    google_flights_url = f"https://www.google.com/travel/flights?q=Flights%20to%20{dst_code}%20from%20{src_code}%20on%20{date_iso}"
    
    ota_data = [
        {
            "Platform": "Ixigo",
            "Expected Fare": f"₹ {price:,.0f} - ₹ {price + 299:,.0f}",
            "Convenience Fee": "₹ 0 (via UPI / Ixigo money) or ₹ 299",
            "Verdict": "Fair deal if under ₹ " + f"{fair_max:,.0f}",
        },
        {
            "Platform": "MakeMyTrip (BookMyTrip)",
            "Expected Fare": f"₹ {price + 100:,.0f} - ₹ {price + 399:,.0f}",
            "Convenience Fee": "₹ 350 - ₹ 399 (often offsets with bank cards)",
            "Verdict": "Fair deal with instant bank coupons",
        },
        {
            "Platform": "EaseMyTrip",
            "Expected Fare": f"₹ {price:,.0f} - ₹ {price + 150:,.0f}",
            "Convenience Fee": "₹ 0 convenience fee on select payment modes",
            "Verdict": "Fairest total out-of-pocket price",
        },
    ]
    st.table(pd.DataFrame(ota_data))
    
    st.write("**Direct Links to Check & Book Live:**")
    b1, b2, b3, b4 = st.columns(4)
    b1.link_button("✈️ Book on Ixigo", ixigo_url, use_container_width=True)
    b2.link_button("🏨 Book on MakeMyTrip", mmt_url, use_container_width=True)
    b3.link_button("💳 Book on EaseMyTrip", easemytrip_url, use_container_width=True)
    b4.link_button("🌐 Google Flights", google_flights_url, use_container_width=True)
    
    with st.expander("💡 Price Transparency & Fairness Breakdown"):
        base_component = round(price * 0.72)
        taxes_component = round(price * 0.28)
        st.markdown(
            f"""
            - **Base Fare & Fuel Surcharge (~72%)**: Approx. ₹ {base_component:,.0f}
            - **Aviation Security Fee, UDF & 5% GST (~28%)**: Approx. ₹ {taxes_component:,.0f}
            - **Platform Convenience Surcharge**: ₹ 0 – ₹ 399 (charged during final payment on booking portals)
            - **Fairest Deal Rule**: If a flight on **Ixigo** or **MakeMyTrip** is listed between **₹ {fair_min:,.0f}** and **₹ {fair_max:,.0f}**, you are getting a genuine fair market price.
            """
        )
    
    # --- FARE TRAJECTORY LINE CHART ---
    st.subheader("📈 How the fare changes as departure nears")
    windows = [60, 45, 30, 21, 14, 7, 3, 1]
    prices = [predict_fare(model, src, dst, w, str(travel), airline, slot, stops) for w in windows]
    chart_df = pd.DataFrame({"Days left": windows[::-1], "Fare (₹)": [round(p) for p in prices[::-1]]})
    st.line_chart(chart_df, x="Days left", y="Fare (₹)")
