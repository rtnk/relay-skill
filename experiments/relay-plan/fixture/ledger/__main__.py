import os
import sys

from . import bank_import, db, events, reports, webhooks


def main(argv):
    conn = db.connect(os.environ["LEDGER_DB"])
    cmd, args = argv[0], argv[1:]
    if cmd == "migrate":
        db.migrate(conn)
    elif cmd == "report":
        sys.stdout.write(reports.render(conn, args[0]))
    elif cmd == "overdue":
        sys.stdout.write(reports.overdue(conn, args[0]))
    elif cmd == "import-bank":
        print(bank_import.import_file(conn, args[0]))
    elif cmd == "rebuild":
        events.rebuild(conn)
    elif cmd == "outbox":
        for body, signature in webhooks.pending(conn):
            print(signature, body)
    else:
        sys.exit(f"nieznane polecenie: {cmd}")


main(sys.argv[1:])
