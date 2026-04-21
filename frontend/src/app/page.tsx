"use client";

import { useState, useRef, useEffect } from "react";
import ReactMarkdown from 'react-markdown';

interface Message {
  id: string;
  sender: "user" | "bot";
  content: string;
}

export default function ChatPage() {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: "1",
      sender: "bot",
      content: "Chào bạn! Mình là TravelBuddy, chuyên gia lên lịch trình và tìm kiếm địa điểm vui chơi, ăn ở theo ngân sách của bạn. Kế hoạch chuyến đi tiếp theo của bạn là gì?",
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim()) return;

    const userMsg: Message = { id: Date.now().toString(), sender: "user", content: input };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      const res = await fetch("http://127.0.0.1:5000/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ session_id: "test_session", message: input }),
      });
      const data = await res.json();

      if (data.response) {
        setMessages((prev) => [
          ...prev,
          { id: Date.now().toString(), sender: "bot", content: data.response },
        ]);
      } else if (data.error) {
        setMessages((prev) => [
          ...prev,
          { id: Date.now().toString(), sender: "bot", content: "Oops, đã xảy ra lỗi xin thử lại sau." },
        ]);
      }
    } catch (error) {
      setMessages((prev) => [
        ...prev,
        { id: Date.now().toString(), sender: "bot", content: "Không thể kết nối lưu trữ Backend (Flask)." },
      ]);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0f172a] via-[#1e293b] to-[#0f172a] text-slate-200 font-sans selection:bg-cyan-500/30 flex items-center justify-center p-4">
      {/* Cửa sổ Chat */}
      <div className="w-full max-w-4xl h-[90vh] bg-white/5 backdrop-blur-xl border border-white/10 rounded-3xl shadow-2xl overflow-hidden flex flex-col relative">
        
        {/* Header */}
        <div className="px-6 py-5 bg-white/5 border-b border-white/10 flex items-center shrink-0">
          <div className="flex-1 flex items-center gap-4">
            <div className="w-12 h-12 rounded-full bg-gradient-to-tr from-cyan-400 to-blue-600 flex items-center justify-center shadow-lg shadow-cyan-500/30">
              <svg className="w-6 h-6 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
              </svg>
            </div>
            <div>
              <h1 className="text-xl font-bold text-white tracking-wide">TravelBuddy</h1>
              <p className="text-xs text-cyan-400 flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
                Sẵn sàng khám phá
              </p>
            </div>
          </div>
        </div>

        {/* Khung chứa tin nhắn */}
        <div className="flex-1 overflow-y-auto p-6 space-y-6 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent">
          {messages.map((msg) => (
            <div key={msg.id} className={`flex ${msg.sender === "user" ? "justify-end" : "justify-start"} animate-fade-in`}>
              <div
                className={`max-w-[75%] rounded-2xl px-5 py-3.5 leading-relaxed shadow-sm ${
                  msg.sender === "user"
                    ? "bg-gradient-to-r from-blue-600 to-cyan-500 text-white rounded-br-none"
                    : "bg-white/10 text-slate-200 border border-white/5 shadow-inner rounded-bl-none prose prose-invert max-w-none whitespace-pre-wrap"
                }`}
              >
                {msg.sender === "user" ? (
                  msg.content
                ) : (
                  <ReactMarkdown className="space-y-3">
                    {msg.content}
                  </ReactMarkdown>
                )}
              </div>
            </div>
          ))}
          
          {loading && (
            <div className="flex justify-start animate-fade-in">
              <div className="bg-white/10 border border-white/5 rounded-2xl rounded-bl-none px-5 py-4 shadow-inner flex items-center gap-2">
                <div className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "0ms" }}></div>
                <div className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "150ms" }}></div>
                <div className="w-2 h-2 bg-cyan-400 rounded-full animate-bounce" style={{ animationDelay: "300ms" }}></div>
              </div>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="p-4 bg-white/5 border-t border-white/10 shrink-0">
          <div className="relative group">
            <input
              type="text"
              className="w-full bg-black/20 border border-white/10 text-white placeholder-slate-400 rounded-2xl px-6 py-4 pr-16 outline-none transition-all duration-300 focus:border-cyan-500/50 focus:ring focus:ring-cyan-500/20 shadow-inner"
              placeholder="Bạn muốn đi đâu hôm nay?..."
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && handleSend()}
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || loading}
              className="absolute right-2 top-1/2 -translate-y-1/2 p-2.5 bg-cyan-500 hover:bg-cyan-400 text-white rounded-xl transition-all duration-200 disabled:opacity-50 disabled:cursor-not-allowed disabled:hover:bg-cyan-500 shadow-md shadow-cyan-500/20"
            >
              <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" xmlns="http://www.w3.org/2000/svg">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M14 5l7 7m0 0l-7 7m7-7H3" />
              </svg>
            </button>
          </div>
        </div>

      </div>
    </div>
  );
}
