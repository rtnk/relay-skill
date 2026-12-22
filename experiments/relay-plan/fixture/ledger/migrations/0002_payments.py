def up(conn):
    conn.executescript("""
    CREATE TABLE payments (
        id INTEGER PRIMARY KEY, invoice_id INTEGER REFERENCES invoices(id),
        amount REAL, paid_on TEXT, dedup_key TEXT UNIQUE
    );
    """)
