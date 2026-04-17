# Database Design - Smart Travel Recommendation

Hệ thống sử dụng MongoDB làm cơ sở dữ liệu chính. Tên database là `smart_travel`.
Dựa vào dữ liệu được lưu sát với thực tế trên MongoDB, dưới đây là chi tiết toàn diện về schema của các collections cùng với TẤT CẢ các field hiện có trong từng document:

## 1. **Collection: `places`**
Lưu trữ thông tin bổ sung và metadata phong phú về nhà hàng, khách sạn, điểm xem/chơi.

### Các thuộc tính (Fields) đầy đủ:
- `_id` (ObjectId): Khóa chính tự động của MongoDB.
- `id` (String): ID định danh mà API (bên ngoài) cung cấp cho địa điểm.
- `name` (String): Tên của địa điểm.
- `displayName` (Dictionary / String): Tên hiển thị đa ngôn ngữ của địa điểm (thường chứa `text`).
- `city` (String): Tên thành phố trực thuộc.
- `types` (List): Các keyword phân loại địa điểm (VD: `restaurant`, `cafe`).
- `rating` (Number - Int/Float): Điểm đánh giá của người dùng.
- `userRatingCount` (Int): Tổng số lượng người dùng đã đánh giá.
- `location` (Dictionary): Tọa độ định vị gồm `latitude` và `longitude`.
- `priceLevel` (String / Int): Biểu diễn mức giá (Ví dụ: `PRICE_LEVEL_MODERATE` hoặc 1, 2, 3..).
- `regularOpeningHours` (Dictionary): Chuỗi thông tin giờ/ngày mở cửa thường xuyên.
- `avg_price` (Number - Int/Float): Mức giá trung bình tính (thường là tính theo nội tệ hoặc USD).
- `search_type` (String): Cụm từ/Từ khóa đã dùng để call và search địa điểm này từ đầu vào.
- `filtered_at` (Datetime): Thời gian document này được hệ thống filter cập nhật.
- `filter_criteria` (String): Tiêu chí ràng buộc/lọc địa điểm này khỏi nhiễu rác.
- `image_url` (List): Danh sách hình ảnh minh họa cho địa điểm.

---

## 2. **Collection: `tours`**
Lưu trữ lịch sử chuyến đi của các user đã lập kế hoạch. Collection này có ý nghĩa to lớn phục vụ dữ liệu Collaborative Filtering (SVD).

### Các thuộc tính (Fields) đầy đủ:
- `_id` (ObjectId): ID nội bộ của MongoDB.
- `tour_id` (String): ID định danh chuyến đi.
- `title` (String): Tiêu đề của chuyến đi được tạo.
- `description` (String): Mô tả chi tiết mong đợi của tour.
- `destination` (Dictionary): Chứa thông tin về nơi đến của tour.
- `duration_days` (Int): Số ngày trải qua trong tour.
- `accommodation` (Dictionary): Thuộc tính chứa chi tiết về khách sạn mà khách chọn để lưu trú.
- `itinerary` (List): Lịch trình cho mỗi ngày. Mỗi item (day) trong list bao gồm:
  - `day_number` (Int): Đây là ngày thứ mấy trong tour.
  - `date` (String): Ngày diễn ra.
  - `theme` (String): Chủ đề của ngày hôm đó (VD: City Explore).
  - `activities` (List): Các điểm đến/nơi tham quan/nhà hàng (tương tự trường places).
  - `estimated_daily_cost` (Int / Float): Dự tính chi phí cho riêng ngày đó.
- `pricing` (Dictionary): Dữ liệu chi phí tổng quan của cả chuyến.
- `created_by` (String): ID của người dùng tạo kế hoạch này.
- `created_at` (String): Thời gian tour được lưu vào hệ thống.

---

## 3. **Collection: `worldcities`**
Lưu trữ bộ tham chiếu mapping các thành phố trên toàn thế giới mà hệ thống hiện cover.

### Các thuộc tính (Fields) đầy đủ:
- `_id` (ObjectId): ID gốc MongoDB.
- `id` (String): ID riêng biệt của thành phố từ datasource.
- `city_ascii` (String): Tên thành phố ko dấu chuẩn ASCII.
- `city` (String): Tên thành phố (có thể chứa ký tự bản địa).
- `admin_name` (String): Tên cấp chính quyền/bang khu vực.
- `capital` (String): Tình trạng thành phố (có phải là thủ đô - "primary" - hay ko).
- `country` (String): Tên quốc gia tương ứng.
- `iso2` (String): Mã country 2 chữ cái (ISO2).
- `iso3` (String): Mã country 3 chữ cái (ISO3).
- `lat` (String / Number): Vĩ độ của vùng trung tâm thành phố.
- `lng` (String / Number): Kinh độ của vùng trung tâm thành phố.
- `population` (String / Int): Dân số tại nơi này.

---

## 4. **Collection: `user_preferences`**
Lưu lại lịch sử lựa chọn (interaction - Like/Dislike) cho từng user tùy thuộc vào một điểm đến nhất định.

### Các thuộc tính (Fields) đầy đủ:
- `_id` (ObjectId): ID tự động MongoDB.
- `user_id` (String): ID nhận diện của user.
- `tour_id` (String): ID của chuyến đi mà user đang lên kế hoạch.
- `city_name` (String): Tên thành phố được nhắm tới trong preference này.
- `liked_restaurants` (List): Trữ ID các nhà hàng được user thêm vào yêu thích.
- `liked_hotels` (List): Trữ ID các khách sạn được user mong đợi tới.
- `liked_activities` (List): Các địa đanh/công viên được người lưu thêm vào yêu thích.
- `disliked_restaurants` (List): Các nhà hàng từ chối quan tâm.
- `disliked_hotels` (List): Các hotel từ chối quan tâm.
- `disliked_activities` (List): Các hoạt động từ chối.
- `interests` (List): Chứa keyword tổng quan về thiên hướng thích đi kiểu gì (VD: culture, nature).
- `tour_types` (List): Cụm chủ đề loại tour ưa thích của gia đình/cá nhân.
- `created_at` (String): Thời điểm preference được lưu.
