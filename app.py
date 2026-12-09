"""Dependency-free HTTP API for the Beep fresher job feed."""
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit
from wsgiref.simple_server import make_server

from jobfeed.feed import load, search

BASE_DIR = Path(__file__).resolve().parent


def application(environ, start_response):
    """WSGI application exposing GET /jobs and GET /health."""
    method = environ.get("REQUEST_METHOD", "GET").upper()
    parsed = urlsplit(environ.get("PATH_INFO", "") or "/")
    status = "200 OK"
    if method != "GET":
        status = "405 Method Not Allowed"
        payload = {"error": "Only GET requests are supported"}
    elif parsed.path == "/health":
        payload = {"status": "ok"}
    elif parsed.path == "/jobs":
        params = parse_qs(environ.get("QUERY_STRING", ""), keep_blank_values=False)
        city = params.get("city", [None])[0]
        role = params.get("q", [None])[0]
        fresher_value = params.get("fresher_only", ["true"])[0].strip().lower()
        fresher_only = fresher_value not in {"false", "0", "no"}
        jobs = load(BASE_DIR / "data" / "jobs.json")
        results = search(
            jobs,
            city=city,
            role_contains=role,
            fresher_only=fresher_only,
        )
        payload = {"count": len(results), "jobs": results}
    else:
        status = "404 Not Found"
        payload = {"error": "Not found"}

    body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    start_response(status, [
        ("Content-Type", "application/json; charset=utf-8"),
        ("Content-Length", str(len(body))),
    ])
    return [body]


if __name__ == "__main__":
    with make_server("127.0.0.1", 5000, application) as server:
        print("Serving Beep job API at http://127.0.0.1:5000")
        server.serve_forever()
