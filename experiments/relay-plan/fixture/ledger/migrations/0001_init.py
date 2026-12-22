def up(conn):
    conn.executescript("""
    CREATE TABLE invoices (
        id INTEGER PRIMARY KEY, number TEXT UNIQUE, customer TEXT, currency TEXT,
        due TEXT, status TEXT, net REAL, vat REAL, total REAL, paid REAL DEFAULT 0
    );
    CREATE TABLE lines (
        id INTEGER PRIMARY KEY, invoice_id INTEGER REFERENCES invoices(id),
        name TEXT, qty REAL, unit_price REAL, vat_rate REAL, net REAL
    );
    """)
