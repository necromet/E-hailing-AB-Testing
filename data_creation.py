# Generate a realistic A/B testing dataset for an e-hailing business
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import uuid
import random

np.random.seed(42)
random.seed(42)

N = 80000  # number of ride requests

# --- Helper lookups ---
cities = [
    ("Jakarta", -6.2088, 106.8456),
    ("Surabaya", -7.2575, 112.7521),
    ("Bandung", -6.9175, 107.6191),
    ("Medan", 3.5952, 98.6722),
    ("Bali", -8.3405, 115.0920),
]
platforms = ["Android", "iOS"]
payment_methods = ["Cash", "Card", "E-Wallet"]
cohorts = pd.date_range("2025-05-01", "2025-09-01", freq="W-MON").strftime("%Y-%m-%d").tolist()
weather_states = ["clear", "cloudy", "rain", "heavy_rain"]
service_types = ["Bike", "Car", "CarPlus"]
hour_weights = np.array([
    0.5, 0.4, 0.35, 0.3, 0.25, 0.25, 0.35, 0.6, 1.0, 1.2, 1.4, 1.3,
    1.2, 1.1, 1.0, 1.1, 1.3, 1.6, 1.7, 1.8, 1.6, 1.2, 0.8, 0.6
])

# Experiment windows
start_date = datetime(2025, 7, 1)
end_date = datetime(2025, 9, 15)
date_range = pd.date_range(start_date, end_date, freq="min")
sampled_times = np.random.choice(date_range, size=N, replace=True)

# Random base features
city_idx = np.random.choice(len(cities), size=N, p=[0.55, 0.15, 0.15, 0.1, 0.05])
city = [cities[i][0] for i in city_idx]
city_lat = np.array([cities[i][1] for i in city_idx]) + np.random.normal(0, 0.05, N)
city_lon = np.array([cities[i][2] for i in city_idx]) + np.random.normal(0, 0.05, N)

hour = pd.to_datetime(sampled_times).hour
hour_weighted = hour_weights[hour]

weather = np.random.choice(weather_states, size=N, p=[0.55, 0.25, 0.15, 0.05])
is_rain = np.isin(weather, ["rain", "heavy_rain"]).astype(int)

platform = np.random.choice(platforms, size=N, p=[0.75, 0.25])
payment = np.random.choice(payment_methods, size=N, p=[0.25, 0.35, 0.40])
service = np.random.choice(service_types, size=N, p=[0.5, 0.35, 0.15])

# User cohorts & identities (repeat riders)
unique_riders = 30000
rider_ids = [f"r_{i:06d}" for i in range(unique_riders)]
rider = np.random.choice(rider_ids, size=N, replace=True)
is_new_user = (np.random.rand(N) < 0.18).astype(int)
cohort = np.random.choice(cohorts, size=N)

# Surge multiplier influenced by hour, rain, and city
base_surge = 1 + 0.4*(hour_weighted/np.max(hour_weighted)) + 0.3*is_rain
city_surge_adjust = np.array([
    0.20 if c=="Jakarta" else 0.05 if c in ["Surabaya","Bandung"] else 0.0
    for c in city
])
service_surge_adjust = np.array([0.0 if s=="Bike" else 0.15 if s=="Car" else 0.28 for s in service])
surge = np.clip(1 + city_surge_adjust + service_surge_adjust + (base_surge-1) + np.random.normal(0, 0.05, N), 1.0, 3.5)

# Distance & duration
distance_km = np.clip(
    np.random.gamma(shape=2.0, scale=3.0, size=N) * (1 + 0.15*(service == "CarPlus")),
    0.5, 60
)
speed_kmph = np.clip(np.random.normal(24 - 6*(hour_weighted/np.max(hour_weighted)) - 2*is_rain, 3, N), 8, 50)
duration_min = np.clip(distance_km / speed_kmph * 60, 5, 120)

# Fare quote and final fare
base_price_per_km = np.where(service=="Bike", 3500, np.where(service=="Car", 6000, 8500))
base_price_per_min = np.where(service=="Bike", 400, np.where(service=="Car", 650, 850))
booking_fee = np.where(service=="Bike", 2000, 3000)
quoted_fare = (base_price_per_km * distance_km) + (base_price_per_min * duration_min) + booking_fee
quoted_fare = quoted_fare * surge
quoted_fare = np.round(quoted_fare / 100) * 100  # round to 100s of IDR

# Experiments
# 1) Pricing algorithm A/B (unit: rider). B aims to reduce cancellations by lowering upfront price ~3% and smoothing ETA
# 2) Driver incentive (control/test). Test increases accept rate +5% esp. in peak hours and rain.
rider_hash = pd.util.hash_pandas_object(pd.Series(rider), index=False).values
variant_pricing = np.where((rider_hash % 2)==0, "A", "B")

# Variant B: 3% lower quote on average
quoted_fare_adj = quoted_fare * np.where(variant_pricing=="B", 0.97, 1.00)
quoted_fare_adj = np.round(quoted_fare_adj / 100) * 100

# Incentive randomization at request-level (to simulate guardrails)
variant_incentive = np.where(np.random.rand(N) < 0.5, "Control", "Test")

# Supply/acceptance model
base_supply = 0.72 + 0.12*(hour_weighted<0.6) - 0.10*(hour_weighted>1.6) - 0.05*is_rain
base_supply += np.where(service=="Bike", 0.05, 0) + np.where(city=="Jakarta", -0.02, 0)
base_supply = np.clip(base_supply, 0.35, 0.9)

# Incentive effect: +5pp overall, +8pp if rain or peak hours
peak = (hour_weighted > 1.4).astype(int)
incentive_effect = 0.05 + 0.03*(is_rain | peak)
accept_prob = np.clip(base_supply + incentive_effect*(variant_incentive=="Test"), 0.05, 0.98)

accepted = (np.random.rand(N) < accept_prob).astype(int)

# ETA predictions vs actuals
eta_pred = np.clip(
    duration_min * (0.15 + 0.05*(hour_weighted/np.max(hour_weighted)) + 0.04*is_rain) + np.random.normal(0, 1.0, N),
    2, 25
)
# Pricing B slightly improves dispatch/ETA by 7%
eta_pred *= np.where(variant_pricing=="B", 0.93, 1.0)
eta_actual = np.clip(eta_pred * np.random.normal(1.05 + 0.03*is_rain, 0.08, N), 2, 35)

# Wait time until pickup (only if accepted; depends on supply & rain)
wait_time_sec = np.where(
    accepted==1,
    np.clip(np.random.gamma(shape=2, scale=60*(1/base_supply)) * (1 + 0.25*is_rain) * (1 + 0.10*(hour_weighted>1.5)), 30, 1800),
    np.nan
)

# Cancellations and completions
# Riders more likely to cancel with higher prices, longer wait, rain; Pricing B reduces rider cancels a bit
price_sensitivity = (quoted_fare_adj / np.percentile(quoted_fare_adj, 75))  # >1 means pricey
rider_cancel_prob = np.clip(0.08*price_sensitivity + 0.10*(wait_time_sec/600) + 0.05*is_rain - 0.02*(variant_pricing=="B"), 0.01, 0.6)
driver_cancel_prob = np.clip(0.04 + 0.02*is_rain - 0.03*(variant_incentive=="Test"), 0.005, 0.25)

canceled_by = np.where(accepted==0, "no_driver",
                np.where(np.random.rand(N) < rider_cancel_prob, "rider",
                np.where(np.random.rand(N) < driver_cancel_prob, "driver", "none")))

completed = (accepted==1) & (canceled_by=="none")

# Final fare (discounts & promotions; free cancel if not completed)
discount = np.where(completed, np.round(np.maximum(0, np.random.normal(0.06, 0.03, N))*quoted_fare_adj/100)*100, 0)
final_fare = np.where(completed, quoted_fare_adj - discount, 0)

# Ratings (if completed)
rating = np.where(completed, np.clip(np.random.normal(4.75 - 0.10*is_rain - 0.05*(wait_time_sec>600), 0.25, N), 1, 5), np.nan)

# Take rate (platform commission) ~ 20% with noise
take_rate = np.clip(np.random.normal(0.20, 0.02, N), 0.12, 0.30)
platform_revenue = final_fare * take_rate

# IDs
request_id = [str(uuid.uuid4()) for _ in range(N)]
driver_ids = [f"d_{i:06d}" for i in range(60000)]
driver = np.where(accepted==1, np.random.choice(driver_ids, size=N), None)

# Assemble dataframe
df = pd.DataFrame({
    "request_id": request_id,
    "request_ts": pd.to_datetime(sampled_times),
    "city": city,
    "pickup_lat": np.round(city_lat, 6),
    "pickup_lon": np.round(city_lon, 6),
    "rider_id": rider,
    "driver_id": driver,
    "platform": platform,
    "payment_method": payment,
    "service_type": service,
    "weather": weather,
    "is_new_user": is_new_user,
    "cohort_week": cohort,
    "hour": hour,
    "surge_multiplier": np.round(surge, 2),
    "distance_km": np.round(distance_km, 2),
    "duration_min": np.round(duration_min, 1),
    "eta_pred_min": np.round(eta_pred, 1),
    "eta_actual_min": np.round(eta_actual, 1),
    "wait_time_sec": np.round(wait_time_sec, 0),
    "quoted_fare_idr": quoted_fare,
    "quoted_fare_adj_idr": quoted_fare_adj,
    "discount_idr": discount,
    "final_fare_idr": final_fare,
    "accepted": accepted,
    "canceled_by": canceled_by,
    "completed": completed.astype(int),
    "rating": np.round(rating, 2),
    "variant_pricing": variant_pricing,
    "variant_incentive": variant_incentive,
    "platform_revenue_idr": np.round(platform_revenue, 0)
})

# Add a couple of analysis-ready columns
df["gb"] = df["final_fare_idr"]
df["take_rate"] = np.round(df["platform_revenue_idr"] / df["final_fare_idr"].replace(0, np.nan), 4)

# Save
csv_path = "ehailing_ab_test_data.csv"
df.to_csv(csv_path, index=False)
