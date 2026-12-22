import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENV = os.environ["LEDGER_ENV"]
CONFIG_DIR = Path(os.environ.get("LEDGER_CONFIG", ROOT / "config"))
WEBHOOK_SECRET = os.environ.get("LEDGER_WEBHOOK_SECRET", "dev-secret").encode()


def load(name):
    return json.loads((CONFIG_DIR / f"{name}.json").read_text())
