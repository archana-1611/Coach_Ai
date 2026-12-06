"""
app/app.py - Compatibility forwarding wrapper for Coach.AI
Redirects execution to the root app.py entrypoint.
"""

import os
import runpy
import sys

# Add root directory to sys.path
root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if root_dir not in sys.path:
    sys.path.insert(0, root_dir)

root_app = os.path.join(root_dir, "app.py")
runpy.run_path(root_app, run_name="__main__")
