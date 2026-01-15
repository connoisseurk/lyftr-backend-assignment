import requests
import hmac
import hashlib
import json

# Configuration
URL = "http://localhost:8000/webhook"
SECRET = "testsecret"  # Make sure this matches your .env or docker-compose environment

def generate_signature(secret, payload):
    return hmac.new(
        secret.encode(),
        payload.encode(),
        hashlib.sha256
    ).hexdigest()

def send_message(msg_id, text):
    payload_dict = {
        "message_id": msg_id,
        "from": "+919876543210",
        "to": "+14155550100",
        "ts": "2025-01-15T10:00:00Z",
        "text": text
    }
    payload_str = json.dumps(payload_dict) # Raw JSON string
    signature = generate_signature(SECRET, payload_str)
    
    headers = {
        "Content-Type": "application/json",
        "X-Signature": signature
    }
    
    response = requests.post(URL, data=payload_str, headers=headers)
    print(f"Sent ID: {msg_id} | Status: {response.status_code} | Response: {response.text}")

# --- TEST CASES ---
print("--- 1. Sending New Message ---")
send_message("msg_001", "Hello World")

print("\n--- 2. Sending Duplicate Message (Should be 200 OK but not insert) ---")
send_message("msg_001", "Hello World")

print("\n--- 3. Sending Second Message ---")
send_message("msg_002", "Second message")