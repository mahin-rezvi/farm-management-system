"""Expose the existing Flask application to Vercel and the Flask CLI."""

from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "farmer system"))
from main import app as app
