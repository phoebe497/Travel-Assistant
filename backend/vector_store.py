import os
from dotenv import load_dotenv, find_dotenv
load_dotenv(find_dotenv())

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer
from pymongo import MongoClient
import threading

# Khởi tạo Global Model
# Việc này sẽ tốn chút thời gian lần đầu chạy server
print("Loading Embedding Model...")
embedding_model = SentenceTransformer('sentence-transformers/paraphrase-multilingual-mpnet-base-v2')
print("Model loaded successfully.")

# Kết nối MongoDB
MONGO_URI = os.getenv("MONGODB_URI", "mongodb://localhost:27017")
client = MongoClient(MONGO_URI)
db = client.smart_travel
places_collection = db.places

# Cấu trúc cache để lưu trữ FAISS index theo từng cặp (city, type)
# Dạng: { "Đà Nẵng_hotel": { "index": faiss_index, "docs": [doc1, doc2, ...] }, ... }
index_cache = {}
index_lock = threading.Lock()

try:
    SUPPORTED_CITIES = places_collection.distinct("city")
except Exception:
    SUPPORTED_CITIES = []

def get_supported_cities_string() -> str:
    return ", ".join(SUPPORTED_CITIES)

def is_city_supported(city: str) -> bool:
    city_db = normalize_city(city)
    return any(c.lower() == city_db.lower() for c in SUPPORTED_CITIES)

def normalize_city(city: str) -> str:
    import unicodedata
    s = city.replace("Đ", "D").replace("đ", "d")
    s = unicodedata.normalize('NFKD', s).encode('ASCII', 'ignore').decode('utf-8').strip()
    s_lower = s.lower()
    if any(k in s_lower for k in ["ho chi minh", "hcm", "saigon", "sg"]):
        return "Ho Chi Minh City"
    if any(k in s_lower for k in ["ha noi", "hanoi", "hn"]):
        return "Hanoi"
    if any(k in s_lower for k in ["da nang", "danang", "dn"]):
        return "Da Nang"
    return s.title()

def get_faiss_index(city: str, place_type: str):
    """Lấy hoặc tạo FAISS index cho một city và place_type cụ thể."""
    city_db = normalize_city(city)
    cache_key = f"{city_db}_{place_type}"
    
    with index_lock:
        if cache_key in index_cache:
            return index_cache[cache_key]
        
        print(f"Building FAISS Index cho {city} - {place_type}...")
        
        # Mapping các type chính (dựa trên keyword trong DB)
        type_mapping = {
            "hotel": ["hotel", "lodging", "resort", "hostel", "homestay"],
            "attraction": ["tourist_attraction", "park", "museum", "point_of_interest", "landmark"],
            "restaurant": ["restaurant", "cafe", "bar", "food"]
        }
        
        target_types = type_mapping.get(place_type, [place_type])
        
        # Truy vấn dữ liệu từ MongoDB
        query = {
            "city": {"$regex": f"^{city_db}$", "$options": "i"},
            "types": {"$in": target_types}
        }
        docs = list(places_collection.find(query))
        
        if not docs:
            index_cache[cache_key] = {"index": None, "docs": []}
            return index_cache[cache_key]
        
        # Build embeddings cho các doc
        # Ưu tiên trường editorialSummary_text, nếu không có dụng fallback
        texts = []
        for doc in docs:
            summary = doc.get("editorialSummary_text", "")
            # Fallback nếu không có editorialSummary_text
            if not summary:
                display_name = doc.get("displayName", {}).get("text", doc.get("name", ""))
                types_str = ", ".join(doc.get("types", []))
                summary = f"{display_name}. {types_str}"
            texts.append(summary)
            
        # Tính toán embedding
        vectors = embedding_model.encode(texts)
        
        # Normalization L2 trước khi cho vào IndexFlatIP (Inner Product)
        vectors = vectors / np.linalg.norm(vectors, axis=1, keepdims=True)
        vectors = np.array(vectors, dtype=np.float32)
        
        # Dùng IndexFlatIP
        dimension = 768
        index = faiss.IndexFlatIP(dimension)
        index.add(vectors)
        
        index_cache[cache_key] = {
            "index": index,
            "docs": docs
        }
        
        print(f"Index built với {len(docs)} items.")
        return index_cache[cache_key]

def semantic_search(query: str, city: str, place_type: str, limit: int = 5):
    """Tìm kiếm theo query ngữ nghĩa"""
    cache_data = get_faiss_index(city, place_type)
    index = cache_data["index"]
    docs = cache_data["docs"]
    
    if index is None or len(docs) == 0:
        return []
        
    query_vector = embedding_model.encode([query])
    query_vector = query_vector / np.linalg.norm(query_vector, axis=1, keepdims=True)
    query_vector = np.array(query_vector, dtype=np.float32)
    
    # Tìm kiếm limit kết quả
    k = min(limit, len(docs))
    distances, indices = index.search(query_vector, k)
    
    results = []
    for i in range(k):
        doc_idx = indices[0][i]
        score = distances[0][i]
        results.append({
            "doc": docs[doc_idx],
            "score": score
        })
        
    return results
