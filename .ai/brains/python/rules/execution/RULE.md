---
name: execution
description: "Execution rules for Python/FastAPI: CLI commands, startup scripts, and argument parsing. Load when running the API or modifying startup configurations."
---

# Execution (Python / FastAPI)

> **Primary rule: Always run the API via the Python entrypoint directly.**
> Never use the `uvicorn` command-line tool to start the server.

---

## 1. Running the API

**Important:** You must run the API using the Python interpreter directly:

```bash
python api.py
```

## 2. Forbidden Execution Pattern

Do **not** run the API using the `uvicorn` CLI command:

```bash
# FORBIDDEN
uvicorn api:app --reload
```

## 3. Architecture Reasoning

`api.py` parses CLI arguments at import time. As a result, using the standard `uvicorn` CLI will often fail with “unrecognized arguments” errors. Running via `python api.py` ensures that all argparse and dynamic configurations are correctly initialized before the ASGI server starts.
