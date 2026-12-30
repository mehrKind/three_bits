import os
from pathlib import Path

from dotenv import load_dotenv


def configure_settings():
    load_dotenv(Path(__file__).resolve().parent.parent / '.env',
                override=False, interpolate=False)
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Bits.settings')
