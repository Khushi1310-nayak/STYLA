"""Start the STYLA API.

Usage (from the repository root):

    python run_api.py

Then open http://127.0.0.1:8000/docs for the interactive API docs.
"""

from __future__ import annotations

import logging

import uvicorn

from styla.api.app import build_default_app


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s - %(message)s")
    app = build_default_app()
    uvicorn.run(app, host="127.0.0.1", port=8000)


if __name__ == "__main__":
    main()
