"""
Streamlit Application Runner for Coach.AI
Usage:
    python run_app.py
or
    streamlit run app.py
"""

import sys
import os
import subprocess


def launch_streamlit():
    app_path = os.path.join(os.path.dirname(__file__), "app.py")
    cmd = [sys.executable, "-m", "streamlit", "run", app_path]
    print("Launching Coach.AI – AI Interview Coach...")
    print(f"Command: {' '.join(cmd)}")
    subprocess.run(cmd)


if __name__ == "__main__":
    launch_streamlit()
