import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")
model_name = os.getenv("LLAMA_MODEL", "llama-4-scout-17b-16e-instruct")

if not api_key:
    raise ValueError("Missing GROQ_API_KEY in environment variables.")

genai.configure(api_key=api_key)
llm = genai.GenerativeModel(model_name=model_name)
response = llm.generate_content("Xin chào?")
print(response.text)