import app
from flight_fare_predictor import predict_fare

def test_fare_prediction():
    model = app.get_model()
    # Direct short haul
    p1 = predict_fare(model, "Ahmedabad", "Mumbai", 14, "2026-12-15", "IndiGo", "Day")
    assert 2000 <= p1 <= 15000, f"Expected normal fare, got {p1}"
    # Last-minute surge
    p2 = predict_fare(model, "Delhi", "Bengaluru", 1, "2026-12-02", "Air India", "Night")
    assert p2 > 3000, f"Expected surge fare, got {p2}"
    # Long haul domestic
    p3 = predict_fare(model, "Chennai", "Port Blair", 30, "2027-01-20", "SpiceJet", "Day")
    assert 3000 <= p3 <= 25000, f"Expected island flight fare, got {p3}"
    print("✅ All fare prediction tests passed successfully!")

if __name__ == "__main__":
    test_fare_prediction()
