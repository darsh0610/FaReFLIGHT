"""
Streamlit demo for the India Flight Fare Predictor.
Run:  pip install streamlit
      python flight_fare_predictor.py      # trains and saves outputs/best_model.joblib
      streamlit run app.py
"""
import datetime as dt
import joblib
import streamlit as st
from flight_fare_predictor import CITIES, AIRLINES, SLOTS, predict_fare

st.set_page_config(page_title="India Flight Fare Predictor", page_icon="✈️")
st.title("✈️ India Flight Fare Predictor")
st.caption("Regression model trained on Indian domestic routes (30 cities, 24 states/UTs)")


@st.cache_resource
def load_model():
    return joblib.load("outputs/best_model.joblib")


model = load_model()
cities = sorted(CITIES)

c1, c2 = st.columns(2)
src = c1.selectbox("From", cities, index=cities.index("Ahmedabad"))
dst = c2.selectbox("To", [c for c in cities if c != src], index=0)
st.write(f"**{CITIES[src][0]}** → **{CITIES[dst][0]}**")

travel = st.date_input("Travel date", dt.date.today() + dt.timedelta(days=30),
                       min_value=dt.date.today())
airline = st.selectbox("Airline", list(AIRLINES))
slot = st.selectbox("Departure time", list(SLOTS))
stops = st.radio("Stops", [0, 1, 2], horizontal=True)

days_left = (travel - dt.date.today()).days
if st.button("Predict fare"):
    price = predict_fare(model, src, dst, max(days_left, 1), str(travel), airline, slot, stops)
    st.metric("Estimated fare", f"₹ {price:,.0f}")
    st.caption(f"Booking window: {days_left} days before departure")

    st.subheader("How the fare changes as departure nears")
    windows = [60, 45, 30, 21, 14, 7, 3, 1]
    prices = [predict_fare(model, src, dst, w, str(travel), airline, slot, stops) for w in windows]
    st.line_chart({"Days left": windows[::-1], "Fare (₹)": prices[::-1]}, x="Days left", y="Fare (₹)")
