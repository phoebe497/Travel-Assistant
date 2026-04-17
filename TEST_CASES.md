# BỘ KIỂM THỬ HỆ THỐNG SMART TRAVEL AGENT (TEST CASES)

Tài liệu này cung cấp các kịch bản kiểm thử (Test Cases) để bạn có thể sao chép và dán trực tiếp vào Terminal (hoặc giao diện Web) nhằm đánh giá toàn diện các tính năng đã được nâng cấp của Agent.

---

## 1. Kiểm thử Tính Năng Cơ Bản (Happy Path)
*Mục tiêu: Agent nhận diện đầy đủ yêu cầu, gọi đúng 4 Tools và tính toán chính xác ngân sách.*

- **TC 1.01 (Đà Nẵng):** 
  > `"Tôi muốn đi Đà Nẵng 3 ngày 2 đêm cùng người yêu, ngân sách tổng là 8 triệu. Tìm giúp tôi khách sạn lãng mạn gần biển, nhà hàng hải sản ngon và các địa điểm tham quan văn hóa hoặc lãng mạn."`
- **TC 1.02 (Hà Nội - Đa dạng yêu cầu):** 
  > `"Lên lịch trình Hà Nội 1 ngày với ngân sách 3 triệu VNĐ. Yêu cầu: Khách sạn ở phố cổ, quán bún chả nổi tiếng và dạo quanh các đền chùa."`

---

## 2. Kiểm thử Ràng Buộc & Hỏi Lại (Missing Information & Clarification)
*Mục tiêu: Đảm bảo Agent tuân thủ Rule số 3. Agent KHÔNG ĐƯỢC tự động đoán ý mà phải hỏi lại người dùng nếu thiếu 1 trong 3 yếu tố cốt lõi (Điểm đến, Sở thích, Ngân sách).*

- **TC 2.01 (Thiếu điểm đến):** 
  > `"Tôi có 10 triệu, muốn đi chơi ở châu Á trong 4 ngày, thích không gian nhộn nhịp. Gợi ý lịch trình giúp tôi."`
  *Kỳ vọng: Agent từ chối lên lịch trình và cung cấp danh sách thành phố hỗ trợ (Hoặc đề xuất 1 vài thành phố).*
- **TC 2.02 (Thiếu ngân sách):** 
  > `"Cho tôi lịch trình ăn chơi 2 ngày ở TP Hồ Chí Minh. Tìm khách sạn view đẹp sang trọng và nhà hàng fine dining."`
  *Kỳ vọng: Agent hỏi lại user mức ngân sách tổng trước khi chạy Tool.*
- **TC 2.03 (Thiếu sở thích/nhu cầu cụ thể):** 
  > `"Lên lịch trình 1 ngày ở Bangkok, ngân sách 1500 USD."`
  *Kỳ vọng: Agent hỏi thêm người dùng thích ăn uống thế nào, thích kiểu tham quan mạo hiểm hay thư giãn.*

---

## 3. Kiểm thử Đa Ngôn Ngữ & Tiền Tệ (Bilingual & Currency Integration)
*Mục tiêu: Đánh giá khả năng hiểu Context (Anh/Việt) và gọi đúng Tool với `currency` tương ứng.*

- **TC 3.01 (English & USD Input):** 
  > `"I want to spend a weekend (2 days) in Tokyo. My budget is only 300 dollars. I prefer cheap capsule hotels, local street food, and free sightseeing parks."`
  *Kỳ vọng: Agent trả lời hoàn toàn bằng Tiếng Anh. Dùng Tool báo giá USD và Bảng tính ngân sách dùng đơn vị USD.*
- **TC 3.02 (Tiếng Việt nhưng dùng USD):** 
  > `"Ngân sách của tớ là 500 USD, làm 1 chuyến đi Bali 2 đêm nhé. Ở resort có hồ bơi, ăn hải sản và đi đền chùa."`
  *Kỳ vọng: Agent trả lời Tiếng Việt nhưng bảng tính nội bộ linh hoạt xử lý hoặc convert sang USD/VND hợp lý.*

---

## 4. Kiểm thử Chặn Thành Phố Ngoại Lệ (Early Exit / DB Validation)
*Mục tiêu: Agent phát hiện thành phố không có mặt trong `SUPPORTED_CITIES` và dừng chuỗi chạy Tool sớm.*

- **TC 4.01 (Điểm đến ngoài hệ thống):** 
  > `"Tìm lịch trình đi Phú Quốc 2 đêm với ngân sách 10 triệu. Thích nghỉ dưỡng."`
  *Kỳ vọng: The Agent sẽ lập tức xin lỗi và in ra các lựa chọn có sẵn (Bali, Bangkok, Da Nang,...).*
- **TC 4.02 (Sai chính tả/ Viết tắt thành phố hợp lệ):** 
  > `"Đi chơi ĐNẵng / tp.hcm / ha noi 1 ngày với 2 triệu, cho tôi chỗ ở giá rẻ."`
  *Kỳ vọng: Hàm `normalize_city` tự động nội suy ra "Da Nang", "Ho Chi Minh City", "Hanoi" và lên lịch trình thành công.*

---

## 5. Kiểm thử Cảnh Báo Ngân Sách (Overbudget Check)
*Mục tiêu: Xem sức chịu đựng của Budget Tool và cách LLM xử lý khi chi phí vượt quá giới hạn.*

- **TC 5.01 (Ngân sách bất khả thi):** 
  > `"Tôi muốn đến Singapore trong 3 ngày, muốn ở khách sạn 5 sao sang trọng nhất, ăn nhà hàng Michelin cao cấp. Tổng ngân sách của tôi chỉ có 1 triệu VNĐ."`
  *Kỳ vọng: AI chạy song song tool tìm KS/Nhà hàng đắt đỏ. Sau đó Calculator báo "CẢNH BÁO: Vượt ngân sách". Agent sẽ từ chối lịch trình, cảnh báo bạn rằng 1 triệu không thể nào đủ để ở 5 sao tại Sing.*

---

## 6. Kiểm thử Semantic Search - Mức Khó
*Mục tiêu: Vector FAISS xử lý khái niệm mở (không fix từ khóa).*

- **TC 6.01 (Mô tả trừu tượng):** 
  > `"Đà Nẵng 1 ngày với 500 ngàn vnđ. Tôi là người hướng nội, chỉ muốn tìm một ngóc ngách thật vắng vẻ, có chút cây cối, không nhạc xập xình để chill xả stress."`
  *Kỳ vọng: Model Mpnet-base-v2 bắt được "vắng vẻ", "cây cối" -> Đưa ra quán cafe yên tĩnh hoặc điểm ngắm cảnh vắng người, thay vì show quán bar.*
