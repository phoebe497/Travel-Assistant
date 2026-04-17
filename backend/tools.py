from langchain_core.tools import tool
from vector_store import semantic_search, is_city_supported, get_supported_cities_string

import urllib.request
import json
import time

_EXCHANGE_RATE_VND = 26000
_last_fetch_time = 0

def get_exchange_rate():
    global _EXCHANGE_RATE_VND, _last_fetch_time
    if time.time() - _last_fetch_time > 3600: # Cập nhật mỗi 1 giờ
        try:
            req = urllib.request.Request("https://open.er-api.com/v6/latest/USD")
            with urllib.request.urlopen(req, timeout=5) as response:
                data = json.loads(response.read().decode())
                _EXCHANGE_RATE_VND = int(data["rates"]["VND"])
                _last_fetch_time = time.time()
        except Exception:
            pass
    return _EXCHANGE_RATE_VND

@tool
def search_hotels(city: str, preference: str, max_price: int = 99999999, currency: str = "VND", language: str = "vi") -> str:
    """Tìm khách sạn theo thành phố, lọc theo ngân sách mỗi đêm bằng Semantic Search.

    Args:
        city: Thành phố cần tìm khách sạn.
        preference: Mô tả chi tiết sở thích/yêu cầu.
        max_price: Mức giá tối đa.
        currency: "VND" hoặc "USD". Giá trị tiền tệ của input max_price.
        language: "vi" hoặc "en". Đuôi ngôn ngữ trả về.

    Returns:
        Chuỗi văn bản danh sách khách sạn.
    """
    if not is_city_supported(city):
        return f"Unsupported city '{city}'. Valid cities: {get_supported_cities_string()}" if language == "en" \
            else f"Lỗi: Hệ thống chưa có dữ liệu cho '{city}'. Các thành phố hỗ trợ: {get_supported_cities_string()}"
            
    results = semantic_search(query=preference, city=city, place_type="hotel", limit=15)
    
    rate = get_exchange_rate()
    max_price_usd = max_price / rate if currency == "VND" else max_price
    
    filtered = []
    for res in results:
        doc = res["doc"]
        price_usd = doc.get("avg_price", 0) 
        if not price_usd or price_usd <= max_price_usd:
            filtered.append((doc, res["score"], price_usd))
            
        if len(filtered) >= 5:
            break
            
    if not filtered:
        if language == "en":
            return f"No hotels found in {city} matching '{preference}' under {max_price} {currency}."
        return f"Không tìm thấy khách sạn tại {city} phù hợp với: '{preference}' dưới mức {max_price} {currency}."
        
    res_str = [f"Hotels in {city} / Khách sạn tại {city}:"]
    rate = get_exchange_rate()
    for doc, score, price_usd in filtered:
        name = doc.get("displayName_text", "Unknown")
        rating = doc.get("rating", "N/A")
        price_val = int(price_usd * rate) if currency == "VND" else price_usd
        price_fmt = f"{price_val:,} {currency}".replace(",", ".") if price_usd else ("Unknown Price" if language == "en" else "Không rõ giá")
        
        lbl_rating = "Rating" if language == "en" else "Đánh giá"
        lbl_price = "Price" if language == "en" else "Giá"
        lbl_match = "Match" if language == "en" else "Độ phù hợp"
        res_str.append(f"- {name} ({lbl_rating}: {rating}*) - {lbl_price}: {price_fmt}/night ({lbl_match}: {score:.2f})")
    
    return "\n".join(res_str)


@tool
def search_attractions(city: str, preference: str, language: str = "vi") -> str:
    """Tìm kiếm điểm tham quan Semantic Search.

    Args:
        city: Thành phố.
        preference: Mô tả sở thích.
        language: "vi" hoặc "en".
    """
    if not is_city_supported(city):
        return f"Unsupported city '{city}'. Valid cities: {get_supported_cities_string()}" if language == "en" \
            else f"Lỗi: Hệ thống chưa có dữ liệu cho '{city}'. Các thành phố hỗ trợ: {get_supported_cities_string()}"

    results = semantic_search(query=preference, city=city, place_type="attraction", limit=5)
    
    if not results:
        if language == "en": return f"No attractions found in {city} matching '{preference}'."
        return f"Không tìm thấy điểm tham quan tại {city} phù hợp với: '{preference}'."
        
    res_str = [f"Attractions in {city} / Điểm tham quan tại {city}:"]
    for res in results:
        doc = res["doc"]
        name = doc.get("displayName_text", "Unknown")
        rating = doc.get("rating", "N/A")
        summary = doc.get("editorialSummary_text", "")
        
        lbl_rating = "Rating" if language == "en" else "Đánh giá"
        res_str.append(f"- {name} ({lbl_rating}: {rating}*) - {summary[:100]}...")
        
    return "\n".join(res_str)


@tool
def search_restaurants(city: str, preference: str, currency: str = "VND", language: str = "vi") -> str:
    """Tìm kiếm nhà hàng bằng Semantic Search.

    Args:
        city: Thành phố.
        preference: Mô tả sở khẩu vị.
        currency: "VND" hoặc "USD".
        language: "vi" hoặc "en".
    """
    if not is_city_supported(city):
        return f"Unsupported city '{city}'. Valid cities: {get_supported_cities_string()}" if language == "en" \
            else f"Lỗi: Hệ thống chưa có dữ liệu cho '{city}'. Các thành phố hỗ trợ: {get_supported_cities_string()}"

    results = semantic_search(query=preference, city=city, place_type="restaurant", limit=5)
    
    if not results:
        if language == "en": return f"No restaurants found in {city} matching '{preference}'."
        return f"Không tìm thấy nhà hàng tại {city} phù hợp với: '{preference}'."
        
    res_str = [f"Restaurants in {city} / Nhà hàng tại {city}:"]
    rate = get_exchange_rate()
    for res in results:
        doc = res["doc"]
        name = doc.get("displayName_text", "Unknown")
        rating = doc.get("rating", "N/A")
        price_usd = doc.get("avg_price", 0)
        
        price_val = int(price_usd * rate) if currency == "VND" else price_usd
        price_fmt = f"{price_val:,} {currency}".replace(",", ".") if price_usd else ("Unknown Price" if language == "en" else "Không rõ giá")
        
        lbl_rating = "Rating" if language == "en" else "Đánh giá"
        lbl_price = "Avg Price" if language == "en" else "Giá trung bình"
        res_str.append(f"- {name} ({lbl_rating}: {rating}*) - {lbl_price}: {price_fmt}")
        
    return "\n".join(res_str)


@tool
def calculate_budget(total_budget: int, expenses: str, currency: str = "VND", language: str = "vi") -> str:
    """Tính toán lại tổng chi phí xem có vượt ngân sách không.

    Args:
        total_budget: Tổng ngân sách.
        expenses: Chi phí theo định dạng "hạng_mục: số_tiền, hạng_mục2: số_tiền" (chỉ ghi số không ghi ký hiệu tiền tệ).
        currency: "VND" hoặc "USD".
        language: "vi" hoặc "en".
    """
    try:
        items = [ex.split(":") for ex in expenses.split(",")]
        total_spent = 0
        details = []
        for name, amount in items:
            amt = int(amount.strip())
            total_spent += amt
            details.append(f"- {name.strip().capitalize()}: {amt:,} {currency}".replace(",", "."))
        
        remaining = total_budget - total_spent
        
        title = "BUDGET CALCULATION:" if language == "en" else "BẢNG TÍNH NGÂN SÁCH:"
        lbl_total = "Initial Budget" if language == "en" else "Ngân sách ban đầu"
        lbl_spent = "Total Spent" if language == "en" else "Tổng dự chi"
        lbl_rem = "Remaining" if language == "en" else "Tiền dư"
        lbl_warn = "WARNING: Over budget by" if language == "en" else "CẢNH BÁO: Vượt ngân sách"
        
        res = [title] + details
        res.append("----------------------------")
        res.append(f"{lbl_total}: {total_budget:,} {currency}".replace(",", "."))
        res.append(f"{lbl_spent}: {total_spent:,} {currency}".replace(",", "."))
        
        if remaining < 0:
            res.append(f"⚠️ {lbl_warn} {abs(remaining):,} {currency}!")
        else:
            res.append(f"{lbl_rem}: {remaining:,} {currency}".replace(",", "."))
        return "\n".join(res)
    except Exception:
        return "Budget input format error. Format: 'item: number, item: number'" if language == "en" else "Lỗi tính toán. Định dạng: 'mục: số, mục: số'"