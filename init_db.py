import sqlite3

def create_database():
    # Connect 
    conn = sqlite3.connect("airline.db")
    cursor = conn.cursor()

    # Read 
    with open("schema.sql", "r", encoding="utf-8") as f:
        schema_sql = f.read()

    # Execute the SQL script 
    cursor.executescript(schema_sql)

    conn.commit()
    conn.close()
    print("✅ Database 'airline.db' created and tables initialized.")

if __name__ == "__main__":
    create_database()
