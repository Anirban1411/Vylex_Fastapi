from langchain_groq import ChatGroq
from openai import OpenAI
from dotenv import load_dotenv
from fastapi import HTTPException 
import os

load_dotenv()

GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
GROQ_API_KEY=os.getenv("GROQ_API_KEY")

# GEMINI
try:
    gemini_client = OpenAI(
        api_key=GEMINI_API_KEY,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )
except Exception as e:
    raise HTTPException(
        status_code=500,
        detail="Gemini Client Error"
    )



# LLAMA
try:
    llm = ChatGroq(
        groq_api_key=GROQ_API_KEY,
        model_name="llama-3.1-8b-instant",
        temperature=0.7,
    )
except Exception as e:
    raise HTTPException(
        status_code=500,
        detail="Groq connection Error"
    )



