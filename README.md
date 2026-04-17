# SmartTravel Agent

SmartTravel là một hệ thống trợ lý du lịch AI thế hệ mới được ứng dụng **Agentic Workflow**, giúp người dùng cá nhân hóa trải nghiệm lên lịch trình. Đặc biệt, hệ thống tích hợp khả năng tính toán ngân sách và Semantic Search, nhằm mang lại cho người dùng những lựa chọn Tối ưu nhất cả về sở thích lẫn tài chính.

## 🌟 Tính Năng Nổi Bật

- **Agentic Workflow (LangGraph):** Hệ thống được nâng cấp thành thiết kế Đa bước (Multi-step). Agent không chỉ trả lời thụ động mà sẽ chủ động tìm kiếm, tính toán và phối hợp đa dạng nguồn lực, dựa trên Inference mạnh mẽ của mô hình thuộc Groq.
- **Semantic Search bằng FAISS:** Tự động đối chiếu sở thích du lịch từ văn bản với toàn bộ mô tả của các địa danh, nhà hàng và khách sạn nằm trên MongoDB Atlas bằng Embeddings đa ngôn ngữ.
- **Giao diện Modern Web App:** Tích hợp bộ Chatbot Frontend thiết kế đậm chất Glassmorphism theo xu hướng hiện đại. Nó sử dụng hiệu ứng động, màu sắc tương phản giúp chuyến đi của người dùng mượt mà ngay từ khâu lập kế hoạch.

## 📂 Kiến Trúc Hệ Thống

Dự án hiện bao gồm 2 phân vùng (Modular Workspace) chạy song song:

- **`/backend`**:
  - Viết bằng Python sử dụng Flask API.
  - Tích hợp framework **LangGraph** chịu trách nhiệm điều phối State.
  - Sử dụng **FAISS** và `sentence-transformers` lưu trữ Vector Memory Toàn Cục để truy vấn dữ liệu từ MongoDB Atlas hiệu năng cao.
  - Giao tiếp với sức mạnh phân tích qua **Groq API**.
  
- **`/frontend`**:
  - Xây dựng bằng Next.js (App Router, Typescript) và React.
  - Hệ thống styling sử dụng sức mạnh tùy biến của Tailwind CSS.
  - Kết nối trực tiếp đến backend Flask.

## 🚀 Hướng Dẫn Vận Hành

Toàn bộ hướng dẫn từ cài đặt môi trường, import Database đến khởi chạy Localhost, xin vui lòng xem file hướng dẫn chi tiết tại:

👉 **[docs/DEPLOYMENT_GUIDE.md](./docs/DEPLOYMENT_GUIDE.md)**

Cấu trúc thiết kế Database chuyên sâu cho MongoDB Atlas:

👉 **[DATABASE_DESIGN.md](./DATABASE_DESIGN.md)**

## 🛠 Tech Stack

- **Model Ecosystem:** Groq, Sentence-Transformers (BERT).
- **Core Orchestration:** LangGraph, LangChain.
- **Vectors & Database:** FAISS CPU, MongoDB (PyMongo).
- **Backend:** Flask, Python.
- **Frontend:** Next.js (React), Tailwind CSS.
