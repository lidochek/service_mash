import os
from services.common import fetch_peer, make_app, serve

app = make_app("rate-analyst")


def normalize_rate(number):
    rate = round(80.0 + 5.0 * number, 2)
    if rate.is_integer():
        rate = round(rate + .01, 2) if rate < 85 else 84.99
    return rate


@app.get("/analyze-rate")
def analyze_rate():
    source = fetch_peer("/god-number")
    return {
        "rate": normalize_rate(source["number"]),
        "rate_analyst": os.environ["REPLICA"],
        "exchange_api": source["replica"],
    }


if __name__ == "__main__":
    serve(app)
