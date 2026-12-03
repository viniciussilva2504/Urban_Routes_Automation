# Urban Routes | UI Automation Portfolio

[![Tests](https://github.com/viniciussilva2504/Urban_Routes_Automation/actions/workflows/tests.yml/badge.svg)](https://github.com/viniciussilva2504/Urban_Routes_Automation/actions/workflows/tests.yml)

End-to-end UI automation for a ride-booking web app, built with **Python, pytest, Selenium, and the Page Object Model**. The suite covers route validation, ride selection, phone confirmation, payment, ride requirements, and booking review. It includes both successful flows and negative checks.

> Portfolio adaptation of an educational test project. The suite targets an authorized, environment-specific Urban Routes instance. All sample phone, card, and route values are demo data.

## Booking flow

The animation below shows the complete booking scenario. It uses the sample data configured for this project.

![Urban Routes booking flow](docs/assets/urban-routes-booking.gif)

## Coverage

| Area | Scenarios |
| --- | --- |
| Route | Enter origin and destination; reject a missing origin or destination |
| Ride selection | Select Personal mode and Comfort tariff |
| Phone | Submit a phone number, retrieve the test SMS code from Chrome performance logs, and reject an altered code |
| Payment | Add demo card details and verify that an empty card form does not advance |
| Ride options | Add a driver note, request a blanket, and set the ice cream quantity |
| Booking | Complete the flow and verify that the order dialog appears |

The suite currently collects **12 cases**, including two parametrized missing-route checks.

## How to run locally / in CI

Requirements: Python 3.10+, Google Chrome, and an active authorized test instance. If the instance is missing or does not return HTTP 200, pytest **skips** the suite with a short reason instead of pretending the checks passed.

### Locally

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
# Update URBAN_ROUTES_URL in .env if the test instance URL has changed.
python -m pytest -v
```

Selenium Manager resolves a compatible ChromeDriver. The environment URL can change when a new test instance is created; update `URBAN_ROUTES_URL` in `.env` before running the suite. The sample SMS lookup depends on the test app's network response and Chrome performance logs.

Run one scenario:

```powershell
python -m pytest -v main.py::TestUrbanRoutes::test_set_route
```

Run the negative scenarios:

```powershell
python -m pytest -v main.py::TestUrbanRoutes::test_incomplete_route_is_rejected main.py::TestUrbanRoutes::test_rejects_invalid_sms_code main.py::TestUrbanRoutes::test_rejects_empty_card_details
```

Set `HEADLESS=1` to start Chrome headless, which is what CI does. The same HTML report CI uploads is:

```powershell
$env:HEADLESS = "1"
New-Item -ItemType Directory -Force artifacts/reports | Out-Null
python -m pytest -v --html=artifacts/reports/report.html --self-contained-html
```

Pytest saves a final **browser viewport screenshot** for each case under `artifacts/screenshots/`. These local run artifacts are ignored by Git. To create a JUnit report:

```powershell
New-Item -ItemType Directory -Force artifacts/reports | Out-Null
python -m pytest -v --junitxml=artifacts/reports/results.xml
```

### In GitHub Actions

`.github/workflows/tests.yml` runs on pull requests, on pushes to `master` or `main`, and when you start it by hand (**Actions → Tests → Run workflow**). The job installs Python 3.12 and Google Chrome, then runs pytest in headless Chrome. Selenium Manager downloads a matching ChromeDriver.

The server address is not stored in the workflow. Add a repository **variable** named `SERVER_URL` (**Settings → Secrets and variables → Actions → Variables**) with the Urban Routes URL. A **secret** with the same name works too. A manual run can type the URL into the optional `server_url` input. `URBAN_ROUTES_URL` from a local `.env` is not uploaded; `SERVER_URL` wins when both are set.

When `SERVER_URL` is empty, or the server does not answer with HTTP 200, every test is **skipped** and the job **fails**. That keeps a dead server from looking like a green pass. The original TripleTen sample often returns 404, so a red run with all tests skipped is expected until `SERVER_URL` points at a live instance. A green run means the suite actually executed. Download the `pytest-html-report` artifact from the run to open the HTML report. The status badge at the top of this page follows the default branch.

## Refresh the portfolio animation

The committed GIF is a compact recording from a successful local run. To regenerate it against the current test instance:

```powershell
python scripts/record_demo.py
```

The script saves browser viewport screenshots as an animated GIF at `docs/assets/urban-routes-booking.gif`. It requires the test app to be reachable and uses Pillow, which is already listed in `requirements.txt`. Review the GIF before publishing if you change the sample data.

## Configuration and privacy

Set the server with `SERVER_URL` or `URBAN_ROUTES_URL`. CI reads `SERVER_URL` from a repository variable or secret. A local `.env` usually sets `URBAN_ROUTES_URL`. When both are set, `SERVER_URL` wins.

Also set `ADDRESS_FROM`, `ADDRESS_TO`, `PHONE_NUMBER`, `CARD_NUMBER`, `CARD_CODE`, and `MESSAGE_FOR_DRIVER` in `.env`. Never put real credentials, personal information, or payment details in `.env`, screenshots, or the portfolio GIF. `.env` is excluded from Git.

## Project structure

```text
.github/workflows/tests.yml   headless Chrome run and HTML report
main.py                       pytest scenarios
pages.py                      Page Object and UI actions
locators.py                   centralized UI selectors
helpers.py                    test-environment SMS helper
data.py                       environment-based test configuration
conftest.py                   browser fixture, skip guard, screenshots
scripts/record_demo.py        browser-only portfolio GIF recorder
docs/assets/                  committed portfolio animation
```

## License

See [`LICENSE.chromedriver`](LICENSE.chromedriver) and [`THIRD_PARTY_NOTICES.chromedriver`](THIRD_PARTY_NOTICES.chromedriver) for the ChromeDriver notices. The ChromeDriver binary is not included.
