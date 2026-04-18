import requests
import json
import time

url = "http://127.0.0.1:5000/api/v1/llm-filter"

def print_box(msg):
    print("\n" + "="*50)
    print(msg)
    print("="*50)

print_box("BƯỚC 1: USER BẬT LLM FILTER (Test Greeting)")
print("- Hoàn cảnh: User thả công tắc bật lên ở mục 'Hotels' và 'Restaurants'.")
print("- Dữ liệu gửi: user_message bị trống rỗng.\n")

payload_step1 = {
    "active_categories": ["hotels", "restaurants","recreation_places"],
    "user_message": "",
    "language": "VI",
    "city": "Hanoi"
}

try:
    res1 = requests.post(url, json=payload_step1).json()
    print("🤖 BOT TRẢ LỜI NGAY LẬP TỨC:")
    print(json.dumps(res1, ensure_ascii=False, indent=2))
except Exception as e:
    print(e)
    
print("\n[Hệ thống chờ User gõ phím sau khi nhận được lời chào...]")
time.sleep(2)

print_box("BƯỚC 2: USER ĐIỀN THÔNG TIN (Test Thực thi LLM)")
print("- Hoàn cảnh: User gõ phản hồi vào Chatbox rồi ấn 'Gửi'.")
print("- Dữ liệu gửi: 'Tôi muốn ở khách sạn 5 sao lãng mạn và ăn món Trung'.\n")

payload_step2 = {
    "active_categories": ["hotels", "restaurants","recreation_places"],
    "user_message": "Tôi muốn ở khách sạn 5 sao lãng mạn và ăn món Trung, và đi chơi ở đâu đó",
    "language": "VI",
    "city": "Hanoi"
}

try:
    print("Đang chờ LLM phân tích ngôn ngữ và Query Database (Mất khoảng 2-4 giây)...")
    res2 = requests.post(url, json=payload_step2).json()
    print("\n🤖 BOT TRẢ VỀ DANH SÁCH LỌC CUỐI CÙNG:")
    print(json.dumps(res2, ensure_ascii=False, indent=2))
except Exception as e:
    print(e)
