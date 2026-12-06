"""
run_react_app.py - Coach.AI React Full-Stack Platform Launcher
Starts the high-performance FastAPI server serving both the React UI and API endpoints.

Usage:
    python run_react_app.py
"""

import sys
import os
import uvicorn


def main():
    print("=" * 60)
    print("🚀 Launching Coach.AI – React AI Interview Coach Platform")
    print("=" * 60)
    print("Frontend UI & Backend API: http://localhost:8000")
    print("Documentation Swagger UI:  http://localhost:8000/docs")
    print("=" * 60)

    uvicorn.run("server:app", host="0.0.0.0", port=8000, reload=False)


if __name__ == "__main__":
    main()
