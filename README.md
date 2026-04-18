# SmartTravel Agent

SmartTravel là một hệ thống trợ lý du lịch AI thế hệ mới được ứng dụng **Agentic Workflow**, giúp người dùng cá nhân hóa trải nghiệm lên lịch trình. Đặc biệt, hệ thống tích hợp khả năng tính toán ngân sách và Semantic Search, nhằm mang lại cho người dùng những lựa chọn Tối ưu nhất cả về sở thích lẫn tài chính.

## 🌟 Tính Năng Nổi Bật

- **Agentic Workflow (LangGraph):** Hệ thống được nâng cấp thành thiết kế Đa bước (Multi-step). Agent không chỉ trả lời thụ động mà sẽ chủ động tìm kiếm, tính toán và phối hợp đa dạng nguồn lực, dựa trên Inference mạnh mẽ của mô hình thuộc Groq.
- **Smart Filter Agent (In-App LLM Filtering):** Cung cấp Endpoint phân tích ý tưởng chuyên sâu bằng LLM để tự động trích xuất ngữ nghĩa và lọc Database FAISS, phục vụ riêng cho các App chức năng Like/Dislike Card Item.
- **Semantic Search bằng FAISS:** Tự động đối chiếu sở thích du lịch từ văn bản với toàn bộ mô tả của các địa danh, nhà hàng và khách sạn nằm trên MongoDB Atlas bằng Embeddings.
- **Auto Multi-Currency Budgeting:** Có khả năng tự động kết nối API Tỉ giá trực tuyến và làm tính Toán phân tích để lên lịch biểu không bao giờ vượt ngân sách.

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

Để cung cấp API kết nối Frontend & Backend, hãy chuyển qua đọc:

👉 **[docs/API_DOCUMENTATION.md](./docs/API_DOCUMENTATION.md)**

Cấu trúc thiết kế Database chuyên sâu cho MongoDB Atlas:

👉 **[DATABASE_DESIGN.md](./DATABASE_DESIGN.md)**

## 🛠 Tech Stack

- **Model Ecosystem:** Groq, Sentence-Transformers (BERT).
- **Core Orchestration:** LangGraph, LangChain.
- **Vectors & Database:** FAISS CPU, MongoDB (PyMongo).
- **Backend:** Flask, Python.
- **Frontend:** Next.js (React), Tailwind CSS.
