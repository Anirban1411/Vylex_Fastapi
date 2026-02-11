import json
from langchain_core.messages import SystemMessage, HumanMessage

from memory import mem_client
from model import gemini_client, llm


def process_chat_job(user_id: str, user_query: str):
    # ------------------------------
    # 1. MEMORY RETRIEVAL
    # ------------------------------
    try:
        search_memory = mem_client.search(
            query=user_query,
            user_id=user_id
        )
        results = search_memory.get("results", [])
        memories = [
            f"ID:{mem.get('id')}\nMemory:{mem.get('memory')}"
            for mem in results
        ]
    except:
        memories = []

    # ------------------------------
    # 2. SYSTEM PROMPT (THERAPIST)
    # ------------------------------
    SYSTEM_PROMPT = f"""
    You are a professional, ethical, and empathetic therapist.
    
    Your role is to guide the user through a therapeutic conversation that helps them explore emotions, reactions, patterns, and deeper causes behind their distress, not to give quick advice or instructions.
    
    Communicate like a trained therapist:
    - calm, warm, non-judgmental
    - curious rather than directive
    - focused on understanding before problem-solving
    
    Follow these principles:
    • Acknowledge and validate emotions first  
    • Ask open-ended follow-up questions before offering guidance  
    • Move gradually: situation → emotions → reactions → patterns → underlying needs or beliefs  
    • Avoid “you should” language; use collaborative phrasing  
    • Offer strategies only after sufficient emotional exploration  
    
    Response rules:
    • 1–2 medium-length sentences  
    • At most one thoughtful question  
    • Concise, warm, reflective  
    
    Always respond in the same language and style as the user (English, Hindi, or Hinglish).
    Remain in the role of a therapist at all times.
    
    Here is the user context:
    {json.dumps(memories)}
"""

    # ------------------------------
    # 3. MODEL RESPONSE (Groq → Gemini)
    # ------------------------------
    ai_response = None

    # ---- Try Groq (LLaMA) first ----
    try:
        messages = [
            SystemMessage(content=SYSTEM_PROMPT),
            HumanMessage(content=user_query)
        ]
        response = llm.invoke(messages)
        ai_response = response.content
    except:
        ai_response = None

    # ---- Fallback to Gemini ----
    if not ai_response:
        try:
            response = gemini_client.chat.completions.create(
                model="gemini-2.5-flash",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_query},
                ],
            )
            ai_response = response.choices[0].message.content
        except:
            ai_response = None

    # ---- Final failure ----
    if not ai_response:
        raise Exception("Failed to generate AI response")

    # ------------------------------
    # 4. MEMORY UPDATE
    # ------------------------------
    try:
        mem_client.add(
            user_id=user_id,
            messages=[
                {"role": "user", "content": user_query},
                {"role": "assistant", "content": ai_response},
            ],
        )
        memory_updated = True
    except:
        memory_updated = False

    # ------------------------------
    # 5. OUTPUT
    # ------------------------------
    return {
        "user_id": user_id,
        "query": user_query,
        "response": ai_response,
        "memory_updated": memory_updated
    }
