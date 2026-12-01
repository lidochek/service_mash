import json
import os
from urllib.request import build_opener, ProxyHandler
from flask import Flask, current_app

HTTP = build_opener(ProxyHandler({}))


def identified(**data):
    return {"service": current_app.name, "replica": os.environ["REPLICA"], **data}


def fetch_peer(path):
    url = f'http://127.0.0.1:{os.environ["PROXY_PORT"]}{path}'
    with HTTP.open(url, timeout=5) as response:
        return json.load(response)


def make_app(service):
    app = Flask(service, static_folder=None)

    @app.get("/")
    @app.get("/health")
    def health():
        return identified(status="ok")

    @app.errorhandler(OSError)
    def peer_unavailable(error):
        return identified(error="Peer unavailable"), 502

    return app


def serve(app):
    app.run(host="127.0.0.1", port=int(os.environ["PORT"]), threaded=True,
            debug=False, use_reloader=False, load_dotenv=False)
