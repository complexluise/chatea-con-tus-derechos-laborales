"""
Script helper to run the Streamlit application.
Usage: uv run python run_app.py
"""

import subprocess
import sys

if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "streamlit", "run", "app/streamlit_app.py"])
