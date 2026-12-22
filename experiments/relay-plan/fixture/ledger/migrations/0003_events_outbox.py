def up(conn):
    conn.executescript("""
    CREATE TABLE events (id INTEGER PRIMARY KEY, type TEXT, data TEXT);
    CREATE TABLE outbox (
        id INTEGER PRIMARY KEY, body TEXT, signature TEXT, sent INTEGER DEFAULT 0
    );
    """)
