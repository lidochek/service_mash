import random
from services.common import fetch_peer, identified, make_app, serve

app = make_app("exchange-api")


@app.get("/god-number")
def god_number():
    return identified(number=random.randint(1, 999_999) / 1_000_000)


@app.get("/exchange-rate")
def exchange_rate():
    return fetch_peer("/analyze-rate")


if __name__ == "__main__":
    serve(app)
