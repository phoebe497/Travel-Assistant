# Tài liệu Tích hợp API (Dành cho Web Team)

Hệ thống Backend AI cung cấp **2 giao thức API** cốt lõi, phục vụ chuyên biệt cho 2 tính năng/màn hình khác nhau trên giao diện Web. Các API được thiết kế theo chuẩn REST (`POST`) để Team Web dễ dàng sử dụng.

---

## 1. Landing Page Chatbot (Trợ lý lên Lịch trình Cụ thể)

**Vị trí Tích hợp:** Màn hình ngoài **Landing Page** (File mã nguồn mẫu đang được dựng tại Repo này: **`frontend/src/app/page.tsx`**).
**Mô tả:** Bot có khả năng tư duy lên lịch trình đa ngày, biết tính toán tự động nhân giá tiền theo số người và truy lùng DB để ra lộ trình không vượt ngân sách.

* **Endpoint:** `POST /api/chat`
* **Request Body (JSON):**
    ```json
    {
      "session_id": "Mã_phiên_làm_việc", // VD: user_123 
      "message": "Tôi muốn đi Đà Nẵng 3 ngày 2 đêm, budget 8 triệu, đi 2 người. Tìm khách sạn lãng mạn và nhà hàng hải sản ngon"
    }
    ```
* **Response (JSON):**
    ```json
    {
      "response": "Lịch trình ngày 1:...\n\n BẢNG TÍNH NGÂN SÁCH..."
    }
    ```

---

## 2. Smart Filter Agent (Bộ lọc Gợi ý AI)

**Vị trí Tích hợp:** Màn hình **Personalized Booking In-App** (Chính là trang Setup chọn Like / Dislike bằng UI Component mà Web Team đang tự triển khai độc lập ở nhánh tính năng khác).
**Mô tả:** Web hiển thị một Chatbox mini bên cạnh (Sidebar Dialog). Người dùng gõ sở thích vào, AI sẽ phân tích NLP và trả về mảng IDs của các địa điểm khớp nhất để Web Team thực hiện filter (ẩn) các Box UI không liên quan.

* **Endpoint:** `POST /api/v1/llm-filter`
* **Request Body (JSON):**
    ```json
    {
      "active_categories": ["hotels", "restaurants"], /* Các thẻ UI đang kích hoạt: hotels, restaurants, recreation_places, local_transport */
      "user_message": "Tôi muốn ở khách sạn 5 sao lãng mạn và ăn món Pháp",
      "language": "VI", /* Ngôn ngữ nhận diện: VI hoặc EN */
      "city": "Bangkok" /* Thành phố hiện tại theo UI */
    }
    ```
* **Response (JSON):**
    ```json
    {
      "bot_reply": "Tuyệt vời, tôi đã tìm ra một vài khách sạn 5 sao và nhà hàng món Pháp lý tưởng dành cho bạn ở Bangkok.",
      "recommendations": {
        "hotels": [
          "69660b9fc33def41e87bdb09",
          "69660b9fc33def41e87bdb05"
        ],
        "restaurants": [
          "69660b9fc33def41e87bdb16"
        ]
      }
    }
    ```
* **Nhiệm vụ của Frontend:** 
  1. Hiển thị phần text `bot_reply` vào giao diện Chatbox của User.
  2. Map danh sách MongoDB Object IDs ở `recommendations` với dữ liệu UI hiện có và **chỉ hiển thị những Item nào trùng khớp ID**.
