from flask import Flask, request, jsonify
from flask_cors import CORS
from agent import get_graph
from llm_filter import process_llm_filter
from langchain_core.messages import HumanMessage, AIMessage

app = Flask(__name__)
CORS(app) # Cho phép Next.js web frontend gọi API

# Khởi tạo graph LangGraph
graph = get_graph()

# Mảng đơn giản để mock session trong một máy đơn lẻ (thực tế cần dùng Redis/DB để lưu message theo session_id)
# Định dạng: { "session_id": [Message1, Message2,...] }
sessions = {}

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    session_id = data.get("session_id", "default")
    user_message = data.get("message", "")
    
    if not user_message:
        return jsonify({"error": "Empty message"}), 400
        
    if session_id not in sessions:
        sessions[session_id] = []
        
    messages = sessions[session_id]
    messages.append(HumanMessage(content=user_message))
    
    # Chỉ giữ 20 tin nhắn gần nhất để không vượt quá context window
    context_messages = messages[-20:]
    
    try:
        # Gọi LangGraph
        result = graph.invoke({"messages": context_messages})
        
        # update states
        sessions[session_id] = result["messages"]
        final_msg = result["messages"][-1].content
        
        return jsonify({"response": final_msg})
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/api/v1/llm-filter', methods=['POST'])
def llm_filter_api():
    data = request.json
    active_categories = data.get("active_categories", [])
    user_message = data.get("user_message", "")
    language = data.get("language", "VI")
    city = data.get("city", "")

    if not user_message or not city or not active_categories:
        return jsonify({"error": "Missing required fields (user_message, city, active_categories)"}), 400

    try:
        result = process_llm_filter(active_categories, user_message, language, city)
        return jsonify(result)
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
