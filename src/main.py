from frontend.app import StockApp
from frontend.backend_adapter import build_broker


def main():
    try:
        broker = build_broker()
    except Exception as exc:
        raise SystemExit("Unable to start the backend: {}\n"
                         "Check API_KEY and SECRET_KEY in backend/.env and your network "
                         "connection.".format(exc))
    app = StockApp(broker)
    app.run()
    if app.return_code in (0, None):
        broker.autosave()


if __name__ == "__main__":
    main()