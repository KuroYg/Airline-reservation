import sqlite3

DB_PATH = "airline.db"

def search_flights(origin_code, destination_code, date_str):
    """
    Search flights between two airport codes on a given date.
    date_str format: 'YYYY-MM-DD'
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    query = """
        SELECT
            f.flight_id,
            f.flight_number,
            a1.code AS origin,
            a2.code AS destination,
            f.departure_time,
            f.arrival_time,
            f.base_price,
            f.total_seats
        FROM flights f
        JOIN airports a1 ON f.origin_id = a1.airport_id
        JOIN airports a2 ON f.destination_id = a2.airport_id
        WHERE a1.code = ?
          AND a2.code = ?
          AND DATE(f.departure_time) = ?
        ORDER BY f.departure_time;
    """

    cursor.execute(query, (origin_code, destination_code, date_str))
    rows = cursor.fetchall()
    conn.close()

    return rows

def print_flights(rows):
    """Nicely print the flights returned from the DB."""
    if not rows:
        print("No flights found for the given search.")
        return

    print("\nAvailable flights:\n")
    print(f"{'ID':<4} {'Flight':<8} {'From':<5} {'To':<5} {'Departure':<16} {'Arrival':<16} {'Price':<8} {'Seats':<5}")
    print("-" * 80)

    for row in rows:
        flight_id, flight_number, origin, dest, dep_time, arr_time, price, seats = row
        print(f"{flight_id:<4} {flight_number:<8} {origin:<5} {dest:<5} {dep_time:<16} {arr_time:<16} {price:<8} {seats:<5}")

if __name__ == "__main__":
    print("✈️  Flight Search")
    origin = input("Enter origin airport code (e.g. DEL): ").strip().upper()
    dest = input("Enter destination airport code (e.g. BOM): ").strip().upper()
    date = input("Enter date (YYYY-MM-DD): ").strip()

    results = search_flights(origin, dest, date)
    print_flights(results)
