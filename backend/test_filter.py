import requests
import json

url = "http://127.0.0.1:5000/api/v1/llm-filter"
payload = {
    "active_categories": ["hotels", "restaurants"],
    "user_message": "Tôi muốn ở khách sạn 5 sao lãng mạn và ăn món Pháp",
    "language": "VI",
    "city": "Bangkok"
}

print(f"Sending POST to {url}...")
print(f"Payload: {json.dumps(payload, ensure_ascii=False, indent=2)}")

try:
    response = requests.post(url, json=payload)
    print("\n--- RESPONSE ---")
    if response.status_code == 200:
        print(json.dumps(response.json(), ensure_ascii=False, indent=2))
    else:
        print(f"Error {response.status_code}: {response.text}")
except requests.exceptions.ConnectionError:
    print("Cannot connect to server. Quên chưa chạy python server.py à?")
