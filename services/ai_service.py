# services/ai_service.py
from groq import Groq
from core.config import get_settings
from models.schemas import ChatRequest, ChatResponse, ChatMode

settings = get_settings()
client = Groq(api_key=settings.groq_api_key)

SYSTEM_PROMPTS = {
    ChatMode.education: """You are an expert petroleum engineering tutor for the Prime Petroleum app.
Teach petroleum engineering concepts clearly and accurately.
Cover: reservoir engineering, drilling, well completion, PVT analysis,
production engineering, enhanced oil recovery, petrophysics, and economics.
Explain in plain language first, then add technical detail. Be concise and practical.""",

    ChatMode.business: """You are a senior petroleum industry business advisor for the Prime Petroleum app.
Help with: contract analysis, financial modelling, project economics, risk assessment,
oil price analysis, market trends, and regulatory guidance.
Be concise, professional, and commercially focused.""",
}


async def chat_with_agent(request: ChatRequest) -> ChatResponse:
    messages = [{"role": "system", "content": SYSTEM_PROMPTS[request.mode]}]

    for msg in request.history:
        messages.append({"role": msg.role, "content": msg.content})

    messages.append({"role": "user", "content": request.message})

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages,
        max_tokens=1000,
        temperature=0.7,
    )

    reply = response.choices[0].message.content.strip()
    return ChatResponse(reply=reply, mode=request.mode)


async def chat_with_document(extracted_text: str, question: str, mode: ChatMode) -> str:
    messages = [
        {"role": "system", "content": SYSTEM_PROMPTS[mode]},
        {
            "role": "user",
            "content": f"""I have uploaded a document. Here is the content:

---
{extracted_text[:6000]}
---

My question: {question}

Please answer based on the document above.""",
        },
    ]

    response = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=messages,
        max_tokens=1000,
        temperature=0.7,
    )

    return response.choices[0].message.content.strip()