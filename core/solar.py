"""Solar generation model: hourly factor array times panel size and weather.

solar_w(hour) = solar_panel_w x factor[hour] x (1.0 if sunny else 0.4)
The factors are a plain ARRAY indexed by hour: O(1) lookup.
"""

# index = hour of day (0..23)
SOLAR_FACTORS = [
    0, 0, 0, 0, 0, 0,                    # 00-05 night
    0.10, 0.25, 0.45, 0.65, 0.80, 0.95,  # 06-11 morning
    1.00, 0.95, 0.85, 0.65, 0.45, 0.20,  # 12-17 afternoon
    0.05, 0, 0, 0, 0, 0,                 # 18-23 evening
]

WEATHER_FACTOR = {"sunny": 1.0, "cloudy": 0.4}


def solar_w(hour, panel_w, weather="sunny"):
    """Solar power (watts) during `hour`. O(1) — one array lookup."""
    factor = SOLAR_FACTORS[hour % 24]
    return round(panel_w * factor * WEATHER_FACTOR.get(weather, 1.0))


def solar_curve(panel_w, weather="sunny"):
    """The 24 hourly solar values as an array."""
    curve = []
    for hour in range(24):
        curve.append(solar_w(hour, panel_w, weather))
    return curve
