# 🧪 Sandboxed Signal Agent

### LLM-driven trading signal research with isolated execution and held-out evaluation

> A full-stack system where a local LLM proposes trading signal formulas, which run in a Docker sandbox and are compared with a machine learning baseline.

## 🌐 Live Demo
**Dashboard:**  https://sandboxed-signal-agent.onrender.com (view-only, saved results)

> The free server sleeps when idle, so the first load can be slow.

## 📸 Screenshot
![Dashboard](docs/dashboard.png)

## 📌 Table of Contents
- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Results](#results)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [API](#api)
- [Limitations](#limitations)

## Overview
The LLM writes a one-line formula. The system turns it into Python, runs it in a sandbox, checks it for use of future data and scores it. The best formula on validation data is then scored once on test data.

## Features
- Local LLM (no paid API)
- Docker sandbox with no network and memory, CPU and process limits
- Future-data check
- Train, validation and test splits
- Linear regression baseline
- C++ order book used from Python through pybind11

## Architecture
```
Synthetic data -> C++ order book -> features
                                      |
Ollama LLM -> formula -> Docker sandbox -> scoring -> SQLite -> FastAPI -> dashboard
```

## Tech Stack
| Area | Tools |
|---|---|
| Languages | Python, C++17, JavaScript |
| AI / ML | Ollama (qwen2.5-coder:3b), NumPy |
| Backend | FastAPI, SQLite |
| Frontend | HTML, CSS, JavaScript |
| Infrastructure | Docker, Render |
| Testing | pytest |

## Results
Score is the correlation between the signal and the next price move.

| Approach | Train | Valid | Test |
|---|---|---|---|
| ML baseline | 0.270 | 0.282 | 0.256 |
| AI round 1 | 0.226 | 0.217 | - |
| AI round 2 | 0.226 | 0.217 | - |
| AI round 3 | 0.226 | 0.217 | - |
| Best signal | 0.226 | 0.217 | 0.186 |


## Project Structure
```
cpp/            C++ order book and bindings
static/         dashboard
tests/          tests
agent.py        research loop
sandbox.py      isolated execution
market.py       synthetic data
scoring.py      evaluation
ml.py           baseline
app.py, db.py   backend and database
```

## Getting Started
Requires macOS, Python 3, Docker Desktop and Ollama.
```bash
git clone https://github.com/rodosheemajumder/sandboxed-signal-agent.git
cd sandboxed-signal-agent
python3 -m venv .venv && source .venv/bin/activate
pip install fastapi uvicorn pybind11 numpy pytest
c++ -O2 -std=c++17 -shared -fPIC -undefined dynamic_lookup -Icpp $(python -m pybind11 --includes) cpp/bindings.cpp -o orderbook$(python -c "import sysconfig;print(sysconfig.get_config_var('EXT_SUFFIX'))")
docker pull python:3.12-slim
ollama pull qwen2.5-coder:3b
python agent.py
ALLOW_RUN=1 uvicorn app:app
```

## API
| Method | Path | Purpose |
|---|---|---|
| GET | `/` | Dashboard |
| GET | `/api/runs` | Saved results |
| POST | `/api/run` | Start research (local only) |

## Limitations
- Data is synthetic with a planted pattern, so results say nothing about real markets.
- The prompt tells the model that buying pressure matters.
- A formula with a negative training score has its sign flipped.
- Results vary between runs.
- The future-data check does not catch all cheating.

## Credits
Order book reused from [low-latency-feed-handler](https://github.com/rodosheemajumder/low-latency-feed-handler).