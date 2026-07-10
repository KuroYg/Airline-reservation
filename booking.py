import sqlite3
from datetime import datetime

DB_PATH = "airline.db"

def get_connection():
    return sqlite3.connect(DB_PATH)

# ---------- 1. CHECK AVAILABLE SEATS ----------

def get_available_seats(flight_id):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT
            f.total_seats - COUNT(t.ticket_id) AS available_seats
        FROM flights f
        LEFT JOIN tickets t ON f.flight_id = t.flight_id
        LEFT JOIN bookings b ON t.booking_id = b.booking_id AND b.status = 'CONFIRMED'
        WHERE f.flight_id = ?
        GROUP BY f.total_seats;
    """
    cursor.execute(query, (flight_id,))
    row = cursor.fetchone()
    conn.close()

    # If no row found, flight doesn't exist
    if row is None:
        return None

    return row[0]

# ---------- 2. ADD OR GET CUSTOMER ----------

def get_or_create_customer(first_name, last_name, email, phone=None):
    conn = get_connection()
    cursor = conn.cursor()

    # Check if customer already exists by email
    cursor.execute("SELECT customer_id FROM customers WHERE email = ?", (email,))
    row = cursor.fetchone()

    if row:
        customer_id = row[0]
        print(f"Existing customer found with ID: {customer_id}")
    else:
        cursor.execute(
            "INSERT INTO customers (first_name, last_name, email, phone) VALUES (?, ?, ?, ?)",
            (first_name, last_name, email, phone)
        )
        conn.commit()
        customer_id = cursor.lastrowid
        print(f"New customer created with ID: {customer_id}")

    conn.close()
    return customer_id

# ---------- 3. CHECK IF SEAT IS ALREADY TAKEN ----------

def is_seat_taken(flight_id, seat_number):
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT t.ticket_id
        FROM tickets t
        JOIN bookings b ON t.booking_id = b.booking_id
        WHERE t.flight_id = ?
          AND t.seat_number = ?
          AND b.status = 'CONFIRMED';
    """
    cursor.execute(query, (flight_id, seat_number))
    row = cursor.fetchone()
    conn.close()

    return row is not None  # True if seat is already booked

# ---------- 4. CREATE BOOKING + TICKET ----------

def create_booking_with_ticket(first_name, last_name, email, phone,
                               flight_id, passenger_name, seat_number, price_paid=None):
    """
    1. Get or create customer
    2. Check seats available & seat not taken
    3. Create booking (CONFIRMED)
    4. Create ticket for that booking
    """
    # Step 1: Get or create customer
    customer_id = get_or_create_customer(first_name, last_name, email, phone)

    # Step 2: Check seat availability
    available = get_available_seats(flight_id)
    if available is None:
        print("❌ Flight not found.")
        return None

    if available <= 0:
        print("❌ No seats available on this flight.")
        return None

    if is_seat_taken(flight_id, seat_number):
        print(f"❌ Seat {seat_number} is already taken on this flight.")
        return None

    # If price not given, use base_price from flight
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT base_price FROM flights WHERE flight_id = ?", (flight_id,))
    row = cursor.fetchone()
    if row is None:
        conn.close()
        print("❌ Flight not found when fetching price.")
        return None

    base_price = row[0]
    if price_paid is None:
        price_paid = base_price

    # Step 3 & 4: Do booking + ticket in a transaction
    try:
        conn.execute("BEGIN")

        # Create booking
        booking_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "INSERT INTO bookings (customer_id, booking_date, status) VALUES (?, ?, 'CONFIRMED')",
            (customer_id, booking_date)
        )
        booking_id = cursor.lastrowid

        # Create ticket
        cursor.execute(
            """INSERT INTO tickets (booking_id, flight_id, passenger_name, seat_number, price_paid)
               VALUES (?, ?, ?, ?, ?)""",
            (booking_id, flight_id, passenger_name, seat_number, price_paid)
        )

        conn.commit()
        print(f"✅ Booking created! Booking ID: {booking_id}, Seat: {seat_number}")
        return booking_id

    except Exception as e:
        conn.rollback()
        print("❌ Error during booking:", e)
        return None

    finally:
        conn.close()

# ---------- 5. SMALL CLI DEMO ----------

if __name__ == "__main__":
    print("✈️  Create a new booking")

    # Input basic customer info
    first_name = input("First name: ").strip()
    last_name = input("Last name: ").strip()
    email = input("Email: ").strip()
    phone = input("Phone (optional): ").strip() or None

    # Flight & passenger info
    flight_id = int(input("Flight ID to book (e.g. 1): ").strip())
    passenger_name = input("Passenger full name (for ticket): ").strip()
    seat_number = input("Seat number (e.g. 12A): ").strip().upper()

    booking_id = create_booking_with_ticket(
        first_name=first_name,
        last_name=last_name,
        email=email,
        phone=phone,
        flight_id=flight_id,
        passenger_name=passenger_name,
        seat_number=seat_number
    )

    if booking_id:
        print(f"🎉 Booking successful! Your booking ID is {booking_id}")
    else:
        print("Booking failed.")

def get_booking_details(booking_id):
    """
    Return booking info + tickets for a given booking_id.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Fetch booking + customer
    booking_sql = """
        SELECT b.booking_id, b.booking_date, b.status,
               c.first_name, c.last_name, c.email, c.phone
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        WHERE b.booking_id = ?;
    """
    cursor.execute(booking_sql, (booking_id,))
    booking_row = cursor.fetchone()

    if booking_row is None:
        conn.close()
        return None, []

    # Fetch tickets for this booking
    tickets_sql = """
        SELECT t.ticket_id, t.flight_id, t.passenger_name, t.seat_number, t.price_paid,
               f.flight_number, f.departure_time, f.arrival_time
        FROM tickets t
        JOIN flights f ON t.flight_id = f.flight_id
        WHERE t.booking_id = ?;
    """
    cursor.execute(tickets_sql, (booking_id,))
    tickets = cursor.fetchall()

    conn.close()
    return booking_row, tickets


def print_booking_details(booking_row, tickets):
    if booking_row is None:
        print("❌ Booking not found.")
        return

    (booking_id, booking_date, status,
     first_name, last_name, email, phone) = booking_row

    print("\n📄 Booking Details")
    print("-" * 40)
    print(f"Booking ID : {booking_id}")
    print(f"Name       : {first_name} {last_name}")
    print(f"Email      : {email}")
    print(f"Phone      : {phone}")
    print(f"Date       : {booking_date}")
    print(f"Status     : {status}")
    print("-" * 40)
    print("Tickets:")

    if not tickets:
        print("  (No tickets found for this booking)")
        return

    for t in tickets:
        (ticket_id, flight_id, passenger_name, seat_number, price_paid,
         flight_number, dep_time, arr_time) = t

        print(f"\n  Ticket ID   : {ticket_id}")
        print(f"  Flight      : {flight_number} (ID: {flight_id})")
        print(f"  Passenger   : {passenger_name}")
        print(f"  Seat        : {seat_number}")
        print(f"  Price       : {price_paid}")
        print(f"  Departure   : {dep_time}")
        print(f"  Arrival     : {arr_time}")

def get_bookings_by_email(email):
    """
    Get a list of bookings (basic info) for a customer by email.
    """
    conn = get_connection()
    cursor = conn.cursor()

    sql = """
        SELECT b.booking_id, b.booking_date, b.status
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        WHERE c.email = ?
        ORDER BY b.booking_date DESC;
    """
    cursor.execute(sql, (email,))
    rows = cursor.fetchall()
    conn.close()
    return rows


def print_bookings_list(email, bookings):
    print(f"\n📚 Bookings for {email}:")
    if not bookings:
        print("  No bookings found.")
        return

    print(f"{'Booking ID':<12} {'Date':<20} {'Status':<10}")
    print("-" * 45)
    for b in bookings:
        booking_id, booking_date, status = b
        print(f"{booking_id:<12} {booking_date:<20} {status:<10}")

def cancel_booking(booking_id):
    """
    Mark a booking as CANCELLED.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Check if booking exists and its current status
    cursor.execute("SELECT status FROM bookings WHERE booking_id = ?", (booking_id,))
    row = cursor.fetchone()

    if row is None:
        conn.close()
        print("❌ Booking not found.")
        return False

    current_status = row[0]
    if current_status == "CANCELLED":
        conn.close()
        print("ℹ️  Booking is already cancelled.")
        return False

    cursor.execute(
        "UPDATE bookings SET status = 'CANCELLED' WHERE booking_id = ?",
        (booking_id,)
    )
    conn.commit()
    conn.close()
    print("✅ Booking cancelled successfully.")
    return True

