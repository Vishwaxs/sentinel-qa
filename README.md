# SentinelQA — Enterprise Test Automation Framework

[![SentinelQA CI](https://github.com/Vishwaxs/sentinel-qa/actions/workflows/ci.yml/badge.svg)](https://github.com/Vishwaxs/sentinel-qa/actions/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue.svg)](https://www.python.org/)
[![Playwright](https://img.shields.io/badge/UI-Playwright-2EAD33.svg)](https://playwright.dev/python/)
[![Tests](https://img.shields.io/badge/layers-UI%20%7C%20API%20%7C%20Perf-success.svg)](#test-strategy)
[![Code style: ruff](https://img.shields.io/badge/lint-ruff-261230.svg)](https://docs.astral.sh/ruff/)

A production-grade, **Python** test-automation framework that unifies **UI** (Playwright),
**API** (httpx + Pydantic contracts), and **performance** (Locust) testing behind one clean,
data-driven, CI-gated architecture. Built around the **Page Object Model**, environment-driven
configuration, automatic failure diagnostics (screenshots + traces), parallel cross-browser
execution, and Allure reporting.

> **Targets under test (out of the box):** the public [SauceDemo](https://www.saucedemo.com)
> web app for UI and the [FakeStore](https://fakestoreapi.com) REST API for API tests — so the
> suite runs green locally with zero setup. *(Note: in GitHub Actions, `fakestoreapi.com`
> returns Cloudflare 403 to cloud runner IPs, so CI overrides `API_BASE_URL` to run against the
> in-repo FakeStore-compatible contract server in `tests/mock_server.py`.)*
>
> **Live HTML Report (GitHub Pages):** https://vishwaxs.github.io/sentinel-qa/

---

## Table of Contents
- [Highlights](#highlights)
- [Architecture](#architecture)
- [Test Strategy](#test-strategy)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Getting Started](#getting-started)
- [Running Tests](#running-tests)
- [Reporting & Diagnostics](#reporting--diagnostics)
- [Performance Testing](#performance-testing)
- [Configuration](#configuration)
- [CI/CD Pipeline](#cicd-pipeline)
- [Design Decisions](#design-decisions)

---

## Highlights

| Capability | How it's implemented |
|---|---|
| **Page Object Model** | `src/pages/*` — one class per screen; tests never see raw selectors. |
| **API contract testing** | `src/api/` — every response validated against a Pydantic schema. |
| **Data-driven tests** | `testdata/*.csv` / `*.json` loaded via `src/utils/data_loader.py`; `@parametrize`. |
| **Auto failure diagnostics** | On failure: full-page **screenshot** + Playwright **trace** saved and attached to the report. |
| **Parallel & cross-browser** | `pytest -n auto` (pytest-xdist); CI matrix runs chromium · firefox · webkit. |
| **Resilient API client** | httpx + tenacity exponential-backoff retries on transient/5xx; single `ApiError` type. |
| **Performance smoke** | Locust user journey, headless in CI, fails on request errors. |
| **Env-driven config** | Pydantic `Settings` — same code runs locally, in Docker, and in CI. |
| **Rich reporting** | Allure + self-contained HTML report. |
| **Containerised** | Dockerfile on the official Playwright image; `docker compose run`. |

---

## Architecture

```mermaid
flowchart TD
    subgraph Tests["tests/ — declarative test cases"]
        UI["UI suites<br/>(ui/test_*.py)"]
        API["API suites<br/>(api/test_*.py)"]
        PERF["Perf<br/>(perf/locustfile.py)"]
    end

    subgraph Fixtures["conftest.py — fixtures & hooks"]
        FX["browser · context · page<br/>login_page · inventory_page<br/>api_client · failure hook"]
    end

    subgraph Framework["src/ — reusable framework"]
        POM["pages/ — Page Object Model"]
        APICLIENT["api/ — typed client + Pydantic models"]
        CORE["core/ — BrowserFactory · logger"]
        UTILS["utils/ — data loaders · soft asserts"]
        CONF["config/ — Settings (env-driven)"]
    end

    subgraph Targets["Systems under test"]
        WEB["SauceDemo Web App"]
        REST["FakeStore REST API"]
    end

    UI --> FX --> POM --> CORE --> WEB
    API --> FX --> APICLIENT --> REST
    PERF --> REST
    POM --> CONF
    APICLIENT --> CONF
    UTILS --> Tests
    FX -. "screenshot + trace on fail" .-> Reports[("reports/")]
```

**Separation of concerns** is the core idea: test files express *intent*, page objects and the
API client express *interaction*, and `core`/`config` express *infrastructure*. A selector change
touches exactly one page object; an environment change touches exactly one `.env`.

---

## Test Strategy

```mermaid
graph TD
    A["Perf / Load — Locust<br/>(few, broad journeys)"]:::perf
    B["UI E2E — Playwright<br/>(critical user flows)"]:::ui
    C["API — httpx + schema contracts<br/>(many, fast, stable)"]:::api
    A --- B --- C
    classDef perf fill:#fde2e2,stroke:#c0392b;
    classDef ui fill:#fff3cd,stroke:#b8860b;
    classDef api fill:#d4edda,stroke:#1e7e34;
```

Tests are tagged with markers so any slice can run independently:

| Marker | Meaning | Typical use |
|---|---|---|
| `smoke` | Fast critical-path checks | **CI merge gate**, every push |
| `regression` | Broader functional coverage | Nightly / pre-release |
| `ui` | Browser tests (Playwright) | Cross-browser matrix |
| `api` | REST API tests (httpx) | Fast feedback, no browser |
| `perf` | Load tests (Locust) | Performance smoke |

---

## Project Structure

```
sentinel-qa/
├── src/
│   ├── config/settings.py        # Pydantic env-driven settings (single source of truth)
│   ├── core/
│   │   ├── browser.py            # BrowserFactory: launch + context + tracing
│   │   └── logger.py             # one consistent logger for the whole framework
│   ├── pages/                    # Page Object Model
│   │   ├── base_page.py          # auto-waiting interaction vocabulary
│   │   ├── login_page.py
│   │   ├── inventory_page.py
│   │   └── cart_page.py
│   ├── api/
│   │   ├── client.py             # resilient httpx client (retries, ApiError)
│   │   └── models.py             # Pydantic response contracts
│   └── utils/
│       ├── data_loader.py        # CSV/JSON data-driven loaders
│       └── assertions.py         # SoftAssert
├── tests/
│   ├── conftest.py               # fixtures + failure-diagnostics hooks
│   ├── ui/  (test_login.py, test_cart.py)
│   ├── api/ (test_products_api.py, test_auth_api.py)
│   └── perf/locustfile.py
├── testdata/  (users.json, login_cases.csv)
├── reports/                      # HTML report, screenshots, traces, allure-results (gitignored)
├── pytest.ini · pyproject.toml · requirements.txt
├── Dockerfile · docker-compose.yml · Makefile
└── .github/workflows/ci.yml      # lint → api → ui (matrix) → perf
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| UI automation | Playwright (sync API) |
| API testing | httpx, Pydantic v2, tenacity |
| Performance | Locust |
| Test runner | pytest, pytest-xdist (parallel) |
| Reporting | Allure, pytest-html |
| Config | pydantic-settings, python-dotenv |
| Quality | ruff (lint + format) |
| Packaging | Docker (official Playwright image) |
| CI/CD | GitHub Actions |

---

## Getting Started

### Prerequisites
- Python **3.11+**
- (Optional) Docker, for containerised runs
- (Optional) [Allure CLI](https://allurereport.org/docs/install/) to view the Allure report

### Install
```bash
git clone https://github.com/Vishwaxs/sentinel-qa.git
cd sentinel-qa

python -m venv .venv
# Windows:  .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate

pip install -r requirements.txt
playwright install            # download browser binaries
cp .env.example .env          # optional: customise targets/creds
```
> On Windows PowerShell use `Copy-Item .env.example .env`.

---

## Running Tests

```bash
pytest                       # full suite (HTML + Allure report auto-generated)
pytest -m smoke              # smoke gate only (fast)
pytest -m api                # API tests only — no browser needed
pytest -m "ui and smoke"     # UI smoke
pytest -m regression         # regression suite
pytest -n auto               # run in parallel across CPU cores

# Cross-browser (env-driven):
BROWSER=firefox pytest -m ui
BROWSER=webkit  pytest -m ui

# Watch it run (non-headless, slowed down):
HEADLESS=false SLOW_MO_MS=300 pytest tests/ui/test_login.py
```

Or via the Makefile: `make smoke`, `make api`, `make parallel`, `make perf`, `make lint`.

---

## Reporting & Diagnostics

- **HTML report** — `reports/report.html` (self-contained, open in any browser).
- **Allure report** — `allure serve reports/allure-results` (interactive, history, attachments).
- **On every failure**, the framework automatically captures and stores:
  - a full-page **screenshot** → `reports/screenshots/<test>.png` (also attached to Allure),
  - a Playwright **trace** → `reports/traces/<test>.zip`
    (replay with `playwright show-trace reports/traces/<test>.zip` — DOM, network, console, timeline).

---

## Performance Testing

```bash
# Interactive UI at http://localhost:8089
locust -f tests/perf/locustfile.py -H https://fakestoreapi.com

# Headless smoke (as run in CI):
locust -f tests/perf/locustfile.py --headless -u 10 -r 2 -t 30s
```

---

## Configuration

All settings are environment variables (see [`.env.example`](.env.example)); the most useful:

| Variable | Default | Purpose |
|---|---|---|
| `UI_BASE_URL` | `https://www.saucedemo.com` | Web app under test |
| `API_BASE_URL` | `https://fakestoreapi.com` | REST API under test |
| `BROWSER` | `chromium` | `chromium` \| `firefox` \| `webkit` |
| `HEADLESS` | `true` | Headed mode for local debugging |
| `SLOW_MO_MS` | `0` | Slow actions down to watch them |
| `DEFAULT_TIMEOUT_MS` | `15000` | Playwright default timeout |
| `API_MAX_RETRIES` | `3` | Retry budget for idempotent reads |
| `CAPTURE_TRACE` | `true` | Save a Playwright trace on failure |

---

## CI/CD Pipeline

`.github/workflows/ci.yml` runs on every push/PR and is the **merge gate**:

```mermaid
flowchart LR
    L[lint · ruff] --> A[api-tests]
    L --> U["ui-tests (matrix:<br/>chromium · firefox · webkit)"]
    A --> P[perf-smoke · Locust]
    U --> R[(artefacts:<br/>reports, screenshots, traces)]
    A --> R
```

1. **lint** — `ruff check` fails the build on style/correctness issues.
2. **api-tests** — fast API suite, no browser.
3. **ui-tests** — smoke suite across all three browser engines in parallel (`fail-fast: false`).
4. **perf-smoke** — headless Locust journey; non-zero exit on any failed request.
5. Reports, screenshots, and traces are uploaded as build artefacts on every run.

---

## Design Decisions

- **Page Object Model + a thin `BasePage`** keep selectors and waits out of tests; Playwright's
  web-first auto-waiting removes flaky `sleep`s entirely.
- **Schema-as-contract**: validating responses with Pydantic turns "looks right" into a hard,
  type-checked contract — field drift fails immediately.
- **Env-driven `Settings`** means one codebase runs identically on a laptop, in Docker, and in CI;
  no real secret is ever committed (only `.env.example`).
- **Failure-first diagnostics**: a screenshot *and* a replayable trace are produced automatically,
  so a red CI run is debuggable without re-running locally.
- **Layered markers** let the same suite serve as a 30-second smoke gate or a full regression pass.

---

## License

MIT — see `LICENSE`.
