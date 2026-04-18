# Smart Travel Chatbot - Deployment Guide

Tài liệu hướng dẫn triển khai hệ thống Agentic Workflow kết hợp Next.js và Flask.

## 1. Yêu cầu hệ thống (Prerequisites)
- Node.js (>= 18.x)
- Python (>= 3.9)
- MongoDB Atlas (đã cấu hình URI)
- Môi trường Windows / Linux

## 2. Cấu hình Backend (Flask & Agent)

1. **Khởi tạo môi trường ảo (Khuyến nghị)**
    ```bash
    cd backend
    python -m venv venv
    # Windows:
    .\venv\Scripts\activate 
    # Linux/Mac:
    source venv/bin/activate
    ```

2. **Cài đặt thư viện**
    ```bash
    pip install -r requirements.txt
    ```
    *Ghi chú: Lần chạy đầu tiên sẽ tải model `sentence-transformers` nặng khoảng 1GB.*

3. **Cấu hình định tuyến biến môi trường (`.env`)**
   Sửa nội dung `.env` hoặc tạo mới dựa trên `.env.example`:
    ```env
    GROQ_API_KEY=your_groq_api_key_here
    LLAMA_MODEL=llama-3.3-70b-versatile
    TEMPERATURE=0.2
    MONGO_URI=mongodb+srv://<username>:<password>@cluster0.mongodb.net/?retryWrites=true&w=majority
    ```
    *(Đảm bảo thay đúng thông tin cluster và database là `smart_travel` chứa mảng `places`)*.

4. **Khởi chạy Server**
    ```bash
    python server.py
    ```
    API sẽ chạy trên cổng `http://127.0.0.1:5000/api/chat`.

---

## 3. Cấu hình Frontend (Next.js)

1. **Vào thư mục frontend**
    ```bash
    cd frontend
    ```

2. **Cài đặt packages (nếu cần)**
    ```bash
    npm install
    ```

3. **Khởi chạy Development Server**
    ```bash
    npm run dev
    ```
    
4. Truy cập giao diện ứng dụng chatbot tại: `http://localhost:3000`

## 4. Các lưu ý (Troubleshooting)

- **Lỗi truy cập MongoDB**: Kiểm tra `Network Access` trên MongoDB Atlas xem đã whitelist (0.0.0.0/0) chưa.
- **Lỗi FAISS Index chưa chạy**: Nếu database rỗng, lệnh index sẽ báo lỗi. Bạn cần import collection `places`.
- **CORS Error**: Khi test ở localhost, Flask server đã cài đặt `flask_cors`, nên các requests từ cổng 3000 sang 5000 sẽ qua được. Đảm bảo cổng không bị tường lửa block.
