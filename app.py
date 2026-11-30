#!/usr/bin/env python3
"""MobiusDM Console — Full Web Application Launcher.

Start the Web Console and open http://localhost:8080 in your browser:
  python app.py
"""

from __future__ import annotations

import os
import uvicorn

from mobiusdm_console.engine import EngineManager
from mobiusdm_console.server import create_app


def main() -> None:
    host = os.environ.get("MOBIUSDM_HOST", "0.0.0.0")
    port = int(os.environ.get("MOBIUSDM_PORT", "8080"))
    autoload_model = os.environ.get("MOBIUSDM_MODEL", "").strip()
    quant = os.environ.get("MOBIUSDM_QUANT", "bf16").strip()
    device = os.environ.get("MOBIUSDM_DEVICE", "auto").strip()

    manager = EngineManager()
    if autoload_model:
        print(f"[MobiusDM Console] Auto-loading model '{autoload_model}' (quant={quant}, device={device})...", flush=True)
        manager.load_async(autoload_model, device=device, quant=quant)

    app = create_app(manager)
    print(f"[MobiusDM Console] Web Console running -> http://{host}:{port}", flush=True)
    uvicorn.run(app, host=host, port=port, log_level="info")


if __name__ == "__main__":
    main()
