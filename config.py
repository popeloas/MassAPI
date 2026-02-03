import os
from pathlib import Path

from dotenv import load_dotenv

environment = os.environ.get('ENV', 'pp')
os.environ['ENV'] = environment
env_path = Path('.') / f'.env.{environment}'
load_dotenv(dotenv_path=env_path, override=True)

LOGGING = os.environ.get("LOGGING")

DB_CONN_STRING = os.getenv("DB_CONN_STRING")

CUSTOMER_ID = int(os.getenv("CUSTOMER_ID"))
APPLICATION_UUID = os.getenv("APPLICATION_UUID")
ANOTHER_APPLICATION_UUID = os.getenv("ANOTHER_APPLICATION_UUID")

REQUIRED_VARS = [
    "APPLICATION_UUID",
    "DB_CONN_STRING",
]
missing_vars = [var for var in REQUIRED_VARS if not os.getenv(var)]
if missing_vars:
    missing_list = "\n".join(f" - {var}" for var in missing_vars)
    raise ValueError(f"\nMissing required environment variables:\n{missing_list}")
