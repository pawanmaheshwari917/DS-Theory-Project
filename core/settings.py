"""Settings for one plan: battery, inverter, solar, weather, grid charging, unit price, cuts."""


class Settings:
    """All user inputs except the house.

    cuts: list of (start_hour, end_hour) ranges, end NOT included.
          (20, 22) means the power is cut at 20:00 and 21:00.
          (23, 1) wraps past midnight.
    unit_price_pkr is typed in by the user — no hard-coded tariffs.
    """

    def __init__(self, battery_wh=2400, battery_start_percent=80, inverter_max_w=2000,
                 solar_panel_w=1500, weather="sunny", grid_charge_rate_w=300,
                 unit_price_pkr=60.0, cuts=None):
        self.battery_wh = int(battery_wh)
        self.battery_start_percent = float(battery_start_percent)
        self.inverter_max_w = int(inverter_max_w)
        self.solar_panel_w = int(solar_panel_w)
        self.weather = weather
        self.grid_charge_rate_w = int(grid_charge_rate_w)
        self.unit_price_pkr = float(unit_price_pkr)
        if cuts is None:
            cuts = []
        self.cuts = []
        for start, end in cuts:
            self.cuts.append((int(start), int(end)))

    def to_dict(self):
        return {
            "battery_wh": self.battery_wh,
            "battery_start_percent": self.battery_start_percent,
            "inverter_max_w": self.inverter_max_w,
            "solar_panel_w": self.solar_panel_w,
            "weather": self.weather,
            "grid_charge_rate_w": self.grid_charge_rate_w,
            "unit_price_pkr": self.unit_price_pkr,
            "cuts": [[s, e] for s, e in self.cuts],
        }

    @staticmethod
    def from_dict(d):
        return Settings(
            d.get("battery_wh", 2400),
            d.get("battery_start_percent", 80),
            d.get("inverter_max_w", 2000),
            d.get("solar_panel_w", 1500),
            d.get("weather", "sunny"),
            d.get("grid_charge_rate_w", 300),
            d.get("unit_price_pkr", 60.0),
            [(c[0], c[1]) for c in d.get("cuts", [])],
        )

    def copy(self):
        return Settings.from_dict(self.to_dict())

    def load_from(self, d):
        """Overwrite every field of THIS object from a dict (used by Undo)."""
        fresh = Settings.from_dict(d)
        self.battery_wh = fresh.battery_wh
        self.battery_start_percent = fresh.battery_start_percent
        self.inverter_max_w = fresh.inverter_max_w
        self.solar_panel_w = fresh.solar_panel_w
        self.weather = fresh.weather
        self.grid_charge_rate_w = fresh.grid_charge_rate_w
        self.unit_price_pkr = fresh.unit_price_pkr
        self.cuts = fresh.cuts


def validate_settings_input(form):
    """Check raw form values (strings). Returns (clean_dict, errors_list)."""
    errors = []
    clean = {}
    rules = [
        ("battery_wh", "Battery size", 100, 100000),
        ("battery_start_percent", "Battery start %", 0, 100),
        ("inverter_max_w", "Inverter limit", 100, 20000),
        ("solar_panel_w", "Solar panel size", 0, 50000),
        ("grid_charge_rate_w", "Grid charge rate", 0, 10000),
        ("unit_price_pkr", "Unit price", 0, 1000),
    ]
    for key, label, low, high in rules:
        raw = str(form.get(key, "")).strip()
        try:
            value = float(raw)
        except ValueError:
            errors.append("%s must be a number." % label)
            continue
        if value < low or value > high:
            errors.append("%s must be between %g and %g." % (label, low, high))
            continue
        clean[key] = value
    weather = form.get("weather", "sunny")
    if weather not in ("sunny", "cloudy"):
        errors.append("Weather must be sunny or cloudy.")
    clean["weather"] = weather
    return clean, errors
