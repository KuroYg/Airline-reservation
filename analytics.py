"""
analytics.py

Usage examples (run from project folder):
    python analytics.py --revenue_by_route
    python analytics.py --load_factor
    python analytics.py --revenue_over_time --interval month
    python analytics.py --top_customers --n 5

This script assumes your SQLite DB file is "airline.db".
"""

import argparse
from sqlalchemy import create_engine, text
import pandas as pd

DB_URL = "sqlite:///airline.db"
engine = create_engine(DB_URL, echo=False)  


# 1) Revenue by route

REVENUE_BY_ROUTE_SQL = """
SELECT
    a1.code AS origin,
    a2.code AS destination,
    COUNT(t.ticket_id) AS tickets_sold,
    SUM(t.price_paid) AS total_revenue
FROM tickets t
JOIN flights f ON t.flight_id = f.flight_id
JOIN airports a1 ON f.origin_id = a1.airport_id
JOIN airports a2 ON f.destination_id = a2.airport_id
JOIN bookings b ON t.booking_id = b.booking_id
WHERE b.status = 'CONFIRMED'
GROUP BY a1.code, a2.code
ORDER BY total_revenue DESC;
"""

def revenue_by_route():
    df = pd.read_sql(text(REVENUE_BY_ROUTE_SQL), engine)
    return df


# 2) Load factor (occupancy) per flight

LOAD_FACTOR_SQL = """
SELECT
    f.flight_id,
    f.flight_number,
    f.total_seats,
    COUNT(t.ticket_id) AS booked_seats,
    ROUND(100.0 * COUNT(t.ticket_id) / f.total_seats, 2) AS load_factor_percent
FROM flights f
LEFT JOIN tickets t ON f.flight_id = t.flight_id
LEFT JOIN bookings b ON t.booking_id = b.booking_id AND b.status = 'CONFIRMED'
GROUP BY f.flight_id, f.flight_number, f.total_seats
ORDER BY load_factor_percent DESC;
"""

def load_factor():
    df = pd.read_sql(text(LOAD_FACTOR_SQL), engine)
    return df


# 3) Revenue over time (daily / monthly)


REVENUE_OVER_TIME_SQL = """
SELECT
    DATE(b.booking_date) AS day,
    STRFTIME(:group_format, b.booking_date) AS period,  -- for SQLite: '%Y-%m' or '%Y-%m-%d'
    SUM(t.price_paid) AS revenue,
    COUNT(t.ticket_id) AS tickets_sold
FROM tickets t
JOIN bookings b ON t.booking_id = b.booking_id
WHERE b.status = 'CONFIRMED'
GROUP BY period
ORDER BY period;
"""

def revenue_over_time(interval='month'):
    """
    interval: 'day' or 'month' (default 'month')
    """
    if interval == 'day':
        group_format = '%Y-%m-%d'
    elif interval == 'month':
        group_format = '%Y-%m'
    else:
        raise ValueError("interval must be 'day' or 'month'")

    df = pd.read_sql(text(REVENUE_OVER_TIME_SQL), engine, params={"group_format": group_format})
    return df


# 4) Top customers by revenue

TOP_CUSTOMERS_SQL = """
SELECT
    c.customer_id,
    c.first_name || ' ' || c.last_name AS name,
    c.email,
    COUNT(t.ticket_id) AS tickets_count,
    SUM(t.price_paid) AS total_spent
FROM customers c
JOIN bookings b ON c.customer_id = b.customer_id
JOIN tickets t ON b.booking_id = t.booking_id
WHERE b.status = 'CONFIRMED'
GROUP BY c.customer_id
ORDER BY total_spent DESC
LIMIT :n;
"""

def top_customers(n=10):
    df = pd.read_sql(text(TOP_CUSTOMERS_SQL), engine, params={"n": n})
    return df


# 5) Bookings count by status

BOOKINGS_BY_STATUS_SQL = """
SELECT status, COUNT(*) AS count
FROM bookings
GROUP BY status;
"""

def bookings_by_status():
    df = pd.read_sql(text(BOOKINGS_BY_STATUS_SQL), engine)
    return df

# 6) Helper: export DataFrame to CSV

def export_df_to_csv(df: pd.DataFrame, filename: str):
    df.to_csv(filename, index=False)
    print(f"✅ Exported to {filename}")


# CLI runner

def cli():
    parser = argparse.ArgumentParser(description="Airline analytics helpers")
    parser.add_argument("--revenue_by_route", action="store_true")
    parser.add_argument("--load_factor", action="store_true")
    parser.add_argument("--revenue_over_time", action="store_true")
    parser.add_argument("--interval", choices=["day", "month"], default="month")
    parser.add_argument("--top_customers", action="store_true")
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--bookings_status", action="store_true")
    parser.add_argument("--export", type=str, help="Export the last result to CSV filename")
    args = parser.parse_args()

    last_df = None

    if args.revenue_by_route:
        df = revenue_by_route()
        print("\n=== Revenue by route ===")
        print(df.to_string(index=False))
        last_df = df

    if args.load_factor:
        df = load_factor()
        print("\n=== Load factor per flight ===")
        print(df.to_string(index=False))
        last_df = df

    if args.revenue_over_time:
        df = revenue_over_time(interval=args.interval)
        print(f"\n=== Revenue over time ({args.interval}) ===")
        print(df.to_string(index=False))
        last_df = df

    if args.top_customers:
        df = top_customers(n=args.n)
        print(f"\n=== Top {args.n} customers by revenue ===")
        print(df.to_string(index=False))
        last_df = df

    if args.bookings_status:
        df = bookings_by_status()
        print("\n=== Bookings by status ===")
        print(df.to_string(index=False))
        last_df = df

    if args.export:
        if last_df is None:
            print("No data to export. Run an analytics command first.")
        else:
            export_df_to_csv(last_df, args.export)

if __name__ == "__main__":
    cli()
