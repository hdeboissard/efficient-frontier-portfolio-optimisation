# config.py
import os
from pathlib import Path
from dotenv import load_dotenv

# Load the .env that sits in the SAME folder as this file
ENV_PATH = Path(__file__).with_name(".env")
load_dotenv(dotenv_path=ENV_PATH)

FRED_API_KEY = os.getenv("FRED_API_KEY")
if not FRED_API_KEY:
    raise RuntimeError(
        f"FRED_API_KEY not set. Looked for .env at: {ENV_PATH.resolve()}\n"
        "Ensure the file exists there and contains: FRED_API_KEY=your_key"
    )
