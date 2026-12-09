# Beep Engineering Task — Backend Track

A small Python job feed with fresher filtering and a dependency-free WSGI search API.

## Setup

```bash
python -m venv .venv
# Windows:
.venv\\Scripts\\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt  # installs pytest for the supplied tests
```

## Run tests

From the project root:

```bash
python -m pytest -q
```

## Start the API

```bash
python app.py
```

The server runs at `http://127.0.0.1:5000`.

## API

- `GET /jobs` — returns fresher jobs by default, newest first.
- `GET /jobs?city=Pune` — filters by city (case-insensitive and alias-aware).
- `GET /jobs?q=analyst` — searches job titles.
- `GET /jobs?city=Pune&q=analyst` — combines both filters.
- `GET /jobs?fresher_only=false` — includes all experience levels.
- `GET /health` — health check.

Responses are JSON objects containing `count` and `jobs`.

## Notes

See [NOTES.md](NOTES.md) for a concise summary of fixes and limitations.
