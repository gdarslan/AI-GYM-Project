"""Starts the whole AI Gym Coach with one command: Ollama (the AI model), the API and the screens.

    python launch.py          # what start_app.bat runs
    python launch.py --dev    # the API restarts itself when you change the code

Each part is started only if it is not already running, and the browser opens once the screens are ready.
Close the window (or press Ctrl+C) to stop everything this launcher started. The output of the API and the
screens goes to logs/api.log and logs/screens.log, so the window only shows the status.
"""
import argparse
import os
import shutil
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent
LOGS = ROOT / "logs"
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
API = "http://127.0.0.1:8000"
SCREENS = "http://127.0.0.1:8501"
MODEL = os.environ.get("GYM_LLM_MODEL", "llama3.2:3b")


def is_up(url: str) -> bool:
    try:
        return httpx.get(url, timeout=2).status_code == 200
    except httpx.HTTPError:
        return False


def wait_for(url: str, seconds: int, process: subprocess.Popen | None = None) -> bool:
    end = time.time() + seconds
    while time.time() < end:
        if is_up(url):
            return True
        if process is not None and process.poll() is not None:     # it crashed: no point in waiting
            return False
        time.sleep(0.5)
    return False


def find_ollama() -> str | None:
    found = shutil.which("ollama")
    default = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
    return found or (str(default) if default.exists() else None)


def start(name: str, command: list[str], log_name: str | None = None) -> subprocess.Popen:
    """Starts a part in this same window, so closing the window stops it too."""
    if log_name:
        LOGS.mkdir(exist_ok=True)
        out = open(LOGS / log_name, "w", encoding="utf-8")
    else:
        out = subprocess.DEVNULL
    print(f"  starting {name} ...")
    return subprocess.Popen(command, cwd=ROOT, stdout=out, stderr=subprocess.STDOUT)


def warm_up_model() -> None:
    """Loads the model into memory in the background; otherwise the first coach answer waits ~50 s."""
    try:
        r = httpx.post(f"{OLLAMA}/api/generate", json={"model": MODEL, "keep_alive": "30m"}, timeout=180)
        if r.status_code == 404:
            print(f"  ! AI model {MODEL} is not installed. Run: ollama pull {MODEL}")
        elif r.is_success:
            print(f"  AI model {MODEL} is loaded: the coach answers quickly now.")
        else:
            print(f"  ! AI model {MODEL} could not be loaded ({r.status_code}). The coach may give template answers.")
    except httpx.HTTPError:
        pass


def main() -> None:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--dev", action="store_true", help="restart the API when the code changes")
    parser.add_argument("--no-browser", action="store_true", help="don't open the browser")
    args = parser.parse_args()

    print("AI Gym Coach\n")
    started: list[subprocess.Popen] = []
    ollama_process: subprocess.Popen | None = None      # optional: if it stops, only the coach falls back
    try:
        # 1. Ollama, the local AI model. Optional: without it the coach gives template answers.
        if is_up(f"{OLLAMA}/api/version"):
            print("  Ollama is already running.")
        elif ollama := find_ollama():
            ollama_process = start("Ollama (AI model)", [ollama, "serve"])
            started.append(ollama_process)
            if not wait_for(f"{OLLAMA}/api/version", 30, ollama_process):
                print("  ! Ollama did not start. The coach will give template answers.")
        else:
            print("  ! Ollama is not installed (ollama.com). The coach will give template answers.")
        if is_up(f"{OLLAMA}/api/version"):
            threading.Thread(target=warm_up_model, daemon=True).start()

        # 2. The API: logins, the database and all calculations.
        if is_up(f"{API}/health"):
            print("  The API is already running.")
        else:
            command = [sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", "8000"]
            started.append(start("the API", command + (["--reload"] if args.dev else []), "api.log"))
            if not wait_for(f"{API}/health", 60, started[-1]):
                sys.exit("\n  The API did not start. See logs/api.log for the error.")

        # 3. The screens (Streamlit).
        if is_up(f"{SCREENS}/_stcore/health"):
            print("  The screens are already running.")
        else:
            command = [sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py",
                       "--server.port", "8501", "--server.headless", "true"]
            started.append(start("the screens", command, "screens.log"))
            if not wait_for(f"{SCREENS}/_stcore/health", 90, started[-1]):
                sys.exit("\n  The screens did not start. See logs/screens.log for the error.")

        print(f"\nReady: {SCREENS}")
        if not args.no_browser:
            webbrowser.open(SCREENS)
        if not started:
            return                                          # everything was already running
        print("Keep this window open while you use the app. Close it (or press Ctrl+C) to stop.\n")
        # only the API and the screens end the session; Ollama stopping just means template answers
        needed = [p for p in started if p is not ollama_process] or started
        ollama_noted = False
        while all(p.poll() is None for p in needed):
            if ollama_process and ollama_process.poll() is not None and not ollama_noted:
                print("  ! Ollama stopped. The coach will give template answers.")
                ollama_noted = True
            time.sleep(1)
        print("  A part of the app stopped unexpectedly. See the files in logs/.")
    except KeyboardInterrupt:
        pass
    finally:
        for p in reversed(started):
            if p.poll() is None:
                p.terminate()
        for p in started:
            try:
                p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                p.kill()
        if started:
            print("Stopped.")


if __name__ == "__main__":
    main()
