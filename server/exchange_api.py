import os
import time

import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("EXCHANGE_API_KEY")
BASE_URL = "https://v6.exchangerate-api.com/v6/" + str(API_KEY)
CACHE_SECONDS = 600  # keep answers for 10 minutes

cache = {}


def get_data(path):
    """Ask the API for data. Reuse the saved copy if it is still fresh."""
    if path in cache and time.time() - cache[path]["time"] < CACHE_SECONDS:
        return cache[path]["data"]

    response = requests.get(BASE_URL + path, timeout=8)
    response.raise_for_status()
    data = response.json()

    if data.get("result") != "success":
        raise ValueError(data.get("error-type", "unknown-error"))

    cache[path] = {"data": data, "time": time.time()}
    return data