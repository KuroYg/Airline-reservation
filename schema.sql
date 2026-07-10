--AIRPORTS 
CREATE TABLE IF NOT EXISTS airports (
    airport_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    code            TEXT UNIQUE NOT NULL,      
    name            TEXT NOT NULL,
    city            TEXT NOT NULL,
    country         TEXT NOT NULL
);

--FLIGHTS
CREATE TABLE IF NOT EXISTS flights (
    flight_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    flight_number   TEXT NOT NULL,            
    origin_id       INTEGER NOT NULL,
    destination_id  INTEGER NOT NULL,
    departure_time  TEXT NOT NULL,          
    arrival_time    TEXT NOT NULL,
    base_price      REAL NOT NULL,
    total_seats     INTEGER NOT NULL,
    FOREIGN KEY (origin_id) REFERENCES airports(airport_id),
    FOREIGN KEY (destination_id) REFERENCES airports(airport_id)
);

--CUSTOMERS
CREATE TABLE IF NOT EXISTS customers (
    customer_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name      TEXT NOT NULL,
    last_name       TEXT NOT NULL,
    email           TEXT UNIQUE NOT NULL,
    phone           TEXT
);

--BOOKINGS 
CREATE TABLE IF NOT EXISTS bookings (
    booking_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id     INTEGER NOT NULL,
    booking_date    TEXT NOT NULL,             
    status          TEXT NOT NULL,             
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
);

--TICKETS 
CREATE TABLE IF NOT EXISTS tickets (
    ticket_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    booking_id      INTEGER NOT NULL,
    flight_id       INTEGER NOT NULL,
    passenger_name  TEXT NOT NULL,
    seat_number     TEXT NOT NULL,
    price_paid      REAL NOT NULL,
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id),
    FOREIGN KEY (flight_id) REFERENCES flights(flight_id)
);

INSERT INTO airports (code, name, city, country) VALUES
('DEL', 'Indira Gandhi International Airport', 'Delhi', 'India'),
('BOM', 'Chhatrapati Shivaji Maharaj International Airport', 'Mumbai', 'India'),
('DXB', 'Dubai International Airport', 'Dubai', 'UAE'),
('LHR', 'Heathrow Airport', 'London', 'UK'),
('FRA', 'Frankfurt Airport', 'Frankfurt', 'Germany');


INSERT INTO flights (flight_number, origin_id, destination_id, departure_time, arrival_time, base_price, total_seats)
VALUES
('AI101', 1, 2, '2025-12-10 09:00', '2025-12-10 11:00', 5000, 180), 
('AI102', 2, 1, '2025-12-10 15:00', '2025-12-10 17:00', 4800, 180), 
('EK501', 1, 3, '2025-12-11 02:00', '2025-12-11 04:30', 15000, 220), 
('BA256', 1, 4, '2025-12-12 01:00', '2025-12-12 06:00', 32000, 250), 
('LH761', 1, 5, '2025-12-12 02:30', '2025-12-12 07:10', 29000, 240); 


INSERT INTO customers (first_name, last_name, email, phone)
VALUES
('Yash', 'Gaur', 'yash@example.com', '9876543210'),
('Sayon', 'Gaur', 'aarav@example.com', '9876500000'),
('Emily', 'Brown', 'emily@example.com', '5551234567');

SELECT * FROM airports;
SELECT * FROM flights;
SELECT * FROM customers;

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
WHERE a1.code = 'DEL'
  AND a2.code = 'BOM'
  AND DATE(f.departure_time) = '2025-12-10'
ORDER BY f.departure_time;


SELECT
    f.total_seats - COUNT(t.ticket_id) AS available_seats
FROM flights f
LEFT JOIN tickets t ON f.flight_id = t.flight_id
LEFT JOIN bookings b ON t.booking_id = b.booking_id AND b.status = 'CONFIRMED'
WHERE f.flight_id = 1;


SELECT * FROM bookings;
SELECT * FROM tickets;
