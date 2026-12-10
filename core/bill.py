"""Bill calculator: grid kWh used times the user-entered unit price (PKR)."""

DAYS_PER_MONTH = 30


def daily_bill(grid_kwh, unit_price_pkr):
    """Cost of one day's grid energy. O(1)."""
    return round(grid_kwh * unit_price_pkr, 2)


def monthly_bill(grid_kwh, unit_price_pkr):
    """Rough monthly estimate = one day x 30. O(1)."""
    return round(grid_kwh * unit_price_pkr * DAYS_PER_MONTH, 2)


def format_pkr(amount):
    """1234.5 -> 'Rs 1,235'."""
    return "Rs {:,.0f}".format(amount)
