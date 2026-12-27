# Weather API Hub

A clean, industry-standard Python (Flask) backend wrapping **6 OpenWeatherMap endpoints**, paired with a lightweight vanilla **HTML / CSS / JS** dashboard.

See the full design specification in [docs/design-doc.html](docs/design-doc.html).

## Project Structure

```text
weather-api-project/
├── backend/
│   ├── app/
│   │   ├── __init__.py                # Flask app factory & static UI serving
│   │   ├── config.py                  # Environment-driven configuration
│   │   ├── routes/                    # Blueprints for health + 6 endpoints
│   │   ├── services/                  # TTL cache & OpenWeather HTTP client
│   │   └── utils/                     # Unified errors & input validators
│   ├── tests/                         # Mocked pytest suite
│   ├── requirements.txt
│   └── run.py
├── frontend/
│   ├── index.html
│   ├── css/styles.css
│   └── js/{api,ui,app}.js
├── docs/design-doc.html
├── .env.example
├── .gitignore
└── README.md
```

## Setup & Run

1. **Create and activate a virtual environment** (Python 3.10+ recommended):
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r backend\requirements.txt
   ```

3. **Configure environment variables:**
   Copy `.env.example` to `.env` and ensure `OPENWEATHER_API_KEY` is set.
   *(Never commit `.env` to git.)*

4. **Start the server:**
   ```powershell
   python backend\run.py
   ```
   Open [http://127.0.0.1:5000/](http://127.0.0.1:5000/) in your browser.

## API Endpoints

| # | Local Backend Route | Upstream OpenWeatherMap Route | Notes |
|---|---------------------|-------------------------------|-------|
| 1 | `GET /api/weather/current` | `GET /data/2.5/weather` | Supports `q`, `id`, `zip`, or `lat`+`lon` |
| 2 | `GET /api/weather/forecast` | `GET /data/2.5/forecast` | 5-day / 3-hour forecast (`cnt` 1–40) |
| 3 | `GET /api/weather/onecall` | `GET /data/3.0/onecall` | Requires One Call 3.0 subscription |
| 4 | `GET /api/air-pollution` | `GET /data/2.5/air_pollution[/forecast|/history]` | `mode=current|forecast|history` |
| 5 | `GET /api/geo/direct` & `/api/geo/reverse` | `GET /geo/1.0/direct` & `/geo/1.0/reverse` | Direct city lookup & reverse coords |
| 6 | `GET /api/maps/{layer}/{z}/{x}/{y}.png` | `GET tile.openweathermap.org/map/{layer}/{z}/{x}/{y}.png` | Proxied PNG tile stream |
| — | `GET /api/health` | — | Readiness check (never exposes key) |

## Quick curl Examples

```powershell
curl "http://127.0.0.1:5000/api/health"
curl "http://127.0.0.1:5000/api/weather/current?q=London&units=metric"
curl "http://127.0.0.1:5000/api/weather/forecast?q=London&cnt=8"
curl "http://127.0.0.1:5000/api/weather/onecall?lat=51.5085&lon=-0.1257&exclude=minutely"
curl "http://127.0.0.1:5000/api/air-pollution?lat=51.5085&lon=-0.1257&mode=current"
curl "http://127.0.0.1:5000/api/geo/direct?q=Tokyo&limit=5"
curl "http://127.0.0.1:5000/api/geo/reverse?lat=35.6828&lon=139.7595&limit=5"
curl "http://127.0.0.1:5000/api/maps/temp_new/2/1/1.png" --output tile.png
```

## Running Tests

```powershell
pytest backend\tests -v
```

All tests mock upstream HTTP requests so they run quickly without consuming API quota.
# Wheather-API-Backend-Project-
