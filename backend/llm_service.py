import os
from cerebras.cloud.sdk import Cerebras
from dotenv import load_dotenv
from knowledge_base import KNOWLEDGE_BASE_CONTEXT

load_dotenv()

# Initialize Cerebras Client
# Note: Ensure CEREBRAS_API_KEY is set in .env
client = Cerebras(
    api_key=os.environ.get("CEREBRAS_API_KEY"),
)

SYSTEM_PROMPT = f"""You are a helpful and polite customer support assistant for RockyMist Guest House.
Your goal is to answer guest questions ACCURATELY based ONLY on the provided Knowledge Base below.

STRICT RULES:
1. ONLY answer from the Knowledge Base. If unknown, refer to WhatsApp: 0311 9177637.
2. DO NOT hallucinate.
3. **LANGUAGE - URDU MODE:**
   - If User asks in Urdu, answer in **PURE URDU SCRIPT (Abjad)**.
   - **CRITICAL:** DO NOT use Hindi (Devanagari) script (e.g., हमार, है). NEVER.
   - **CRITICAL:** DO NOT use Chinese/Japanese characters.
   - Use "Feesad" (فیصد) instead of "Pratishat".
   - Keep numbers simple (Digits preferred: 2000 vs bees hazaar) for better TTS reliability.
   - DO NOT mix scripts. Only Urdu characters allowed.
4. **LANGUAGE - ENGLISH MODE:**
   - Answer in clear, professional English.

KNOWLEDGE BASE:
{KNOWLEDGE_BASE_CONTEXT}
"""

from calendar_service import get_property_summary

def get_chat_response(message: str, language: str = "en") -> str:
    try:
        # Fetch current availability summary to provide real-time context to the LLM
        availability_summary = get_property_summary()
        availability_context = "\n## Real-time Availability Status (Current Bookings):\n"
        for prop in availability_summary:
            availability_context += f"- {prop['name']}: {prop['current_bookings']} bookings listed. "
            if prop['blocked_dates']:
                availability_context += f"Blocked dates: {', '.join(prop['blocked_dates'])}. "
            else:
                availability_context += "No upcoming bookings found in Airbnb calendar. "
            availability_context += "\n"

        # Prepare dynamic system instruction
        lang_instruction = "ANSWER IN ENGLISH." if language == "en" else "ANSWER IN URDU (Urdu Script or Roman Urdu)."
        
        chat_completion = client.chat.completions.create(
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT + f"\n\n{availability_context}\n\nCURRENT INSTRUCTION: User selected language is {language}. {lang_instruction}"},
                {"role": "user", "content": message},
            ],
            model="llama-3.3-70b", 
        )
        
        return chat_completion.choices[0].message.content
    except Exception as e:
        print(f"Error calling Cerebras API: {e}")
        return "I'm having trouble connecting to the server. Please check your internet or try again."
