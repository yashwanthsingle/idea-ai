import os
import subprocess
import sys
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
URL = "http://127.0.0.1:5000"


def main():
    try:
        webbrowser.register(
            "chrome",
            None,
            webbrowser.BackgroundBrowser(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        )
        webbrowser.get("chrome").open(URL, new=0, autoraise=True)
    except Exception:
        webbrowser.open(URL, new=0, autoraise=True)

    # Start backend server in a new terminal window using the current Python executable
    server_cmd = (
        f'cd /d "{ROOT}" && "{sys.executable}" -m uvicorn backend.main:app --host 127.0.0.1 --port 5000'
    )
    subprocess.Popen(["cmd", "/c", "start", "", "cmd", "/k", server_cmd], shell=True)

    print(f"Opened {URL} in browser and started the backend server")


if __name__ == "__main__":
    main()
