import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from frontend.app import StockApp  # noqa: E402
from frontend.backend_adapter import build_broker  # noqa: E402


def main():
    try:
        broker = build_broker()
    except Exception as exc:
        raise SystemExit("Unable to start the backend: {}\n"
                         "Check API_KEY, SECRET_KEY and TICKERS in .env (in the project root) "
                         "and your network connection.".format(exc))
    app = StockApp(broker)
    app.run()
    if app.return_code in (0, None):
        broker.autosave()


if __name__ == "__main__":
    main()
