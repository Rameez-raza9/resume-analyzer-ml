"""
app.py — Backward-compatible launcher (delegates to run.py).

Note: The Flask application package lives in the app/ folder.
Do not add heavy logic here — it can conflict with "import app".

Recommended: python run.py
"""

import subprocess
import sys

if __name__ == "__main__":
    sys.exit(subprocess.call([sys.executable, "run.py"]))
