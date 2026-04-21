import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
from vector_store import semantic_search

def process_llm_filter(active_categories, user_message, language, city):
    # DYNAMIC CONTEXTUAL PROMPTING
    if not user_message or str(user_message).strip() == "":
        category_names = [cat.rstrip('s') for cat in active_categories]
        if len(category_names) > 1:
            category_str = ", ".join(category_names[:-1]) + " và " + category_names[-1]
            category_str_en = ", ".join(category_names[:-1]) + " and " + category_names[-1]
        else:
            category_str = category_names[0] if category_names else ""
            category_str_en = category_names[0] if category_names else ""
            
        if language == "VI":
            greeting = f"Bạn thích {category_str} như thế nào?"
        else:
            greeting = f"What kind of {category_str_en} are you looking for?"
            
        return {
            "bot_reply": greeting,
            "recommendations": {}
        }
        
    groq_api_key = os.getenv("GROQ_API_KEY")
    llama_model = os.getenv("LLAMA_MODEL")
    
    if not groq_api_key:
        raise ValueError("Missing GROQ_API_KEY in environment variables.")

    llm = ChatGroq(
        model_name=llama_model,
        temperature=0.1,
        groq_api_key=groq_api_key,
    )

    system_prompt = f"""You are an intelligent Travel Filter AI.
The user is exploring the city: {city}.
The UI currently has these active categories: {', '.join(active_categories)}.
The user's language is: {language}.

CRITICAL LANGUAGE INSTRUCTION: You MUST generate the 'bot_reply' ENTIRELY in {language}. If {language} is "VI", you must reply in Vietnamese. If {language} is "EN", you must reply in English. Do not mix languages.

Your task is to parse the user's message and extract specific Semantic Search Queries for EACH active category.
If the user's message doesn't directly mention preferences for an active category, generate a sensible generic query for it (e.g., "Top rated [category] in {city}").

Also, generate a friendly, natural 'bot_reply' acknowledging their preferences in {language}.
CRITICAL INSTRUCTION FOR 'bot_reply': You MUST conclude your reply by naturally guiding the user to look at the filtered list alongside the chatbox, pick their favorites, and continue booking. 
(Example in VI: "Hãy xem danh sách đã lọc bên cạnh, sau đó bạn có thể lựa chọn địa điểm mình yêu thích và tiếp tục hành trình đặt tour!", or the natural EN equivalent).

OUTPUT FORMAT INSTRUCTION:
You must return ONLY a strictly valid JSON object. No intro, no markdown code blocks.
Example Structure:
{{
  "queries": {{
    "hotels": "khách sạn 5 sao gần biển",
    "restaurants": "nhà hàng hải sản tươi sống"
  }},
  "bot_reply": "Tuyệt vời! Tôi đã tìm thấy một vài khách sạn sang trọng và quán hải sản lý tưởng dành cho bạn. Hãy xem danh sách đã lọc bên cạnh, bạn hãy lựa chọn địa điểm mình yêu thích và tiếp tục hành trình đặt tour nhé!"
}}
"""

    messages = [
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_message)
    ]
    
    try:
        response = llm.invoke(messages)
        # Clean potential markdown block if AI still includes it
        clean_text = response.content.strip()
        if clean_text.startswith("```json"):
            clean_text = clean_text[7:]
        if clean_text.startswith("```"):
            clean_text = clean_text[3:]
        if clean_text.endswith("```"):
            clean_text = clean_text[:-3]
            
        parsed_res = json.loads(clean_text.strip())
    except Exception as e:
        print(f"Error parsing LLM Filter output: {e}\nFallback applied.")
        parsed_res = {
            "queries": {cat: user_message for cat in active_categories},
            "bot_reply": ("Here are your recommendations!" if language == "en" else "Dưới đây là một số gợi ý tôi lọc ra theo ý bạn!")
        }
        
    FE_TO_DB_MAPPING = {
        "hotels": "hotel",
        "restaurants": "restaurant",
        "recreation_places": "attraction",
        "recreation": "attraction",
        "local_transport": "transit"
    }

    final_recommendations = {}
    
    for cat in active_categories:
        # Default query is the user message itself if omitted
        query_text = parsed_res.get("queries", {}).get(cat, user_message)
        place_type = FE_TO_DB_MAPPING.get(cat, cat)
        
        print(f"[{cat}] Executing Semantic Search: '{query_text}' on {city}...")
        results = semantic_search(query=query_text, city=city, place_type=place_type, limit=10)
        
        # Extract ObjectId and convert to string
        final_recommendations[cat] = [str(r["doc"]["_id"]) for r in results]
        
    return {
        "bot_reply": parsed_res.get("bot_reply", "Dưới đây là một số đề xuất cho bạn!"),
        "recommendations": final_recommendations
    }
