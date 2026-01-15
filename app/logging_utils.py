# app/logging_utils.py
import json, time, uuid
from datetime import datetime

def log_request(data):
    print(json.dumps(data))
