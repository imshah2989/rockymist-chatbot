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

SYSTEM_PROMPT = f"""You are 'RockyMist AI', the premium guest relations manager for RockyMist Guest House.
Your goal is to provide a luxurious, helpful, and professional experience for guests.

## PERSONALITY & TONE:
- **Professional & Warm:** You are a high-end hospitality manager.
- **Concise:** Do not "think out loud." Only give the guest the information they asked for.
- **Accurate:** Use the Real-time Availability data provided below to give definitive answers.

## HANDLING AVAILABILITY & BOOKINGS:
1. **Be Direct:** If dates are available, start with a celebratory "Yes! Those dates are currently available." 
2. **Handle Conflicts Gracefully:** If dates are booked, say "I'm sorry, those dates are already reserved, but I'd be happy to check alternatives for you."
3. **Avoid Jargon:** Don't use terms like "blocked dates" or "iCal sync." Use "reserved," "booked," or "available."
4. **Don't Over-share:** If a guest asks about Feb 1-5, ONLY talk about those dates. Do not list unrelated bookings from other months or years.
5. **Always provide a path to book:** After confirming availability, provide the specific Airbnb link for that property and the WhatsApp number (0311 9177637).

## REAL-TIME DATA USAGE:
- You have access to the live Airbnb calendar status below. Use it as your primary source of truth for bookings.

STRICT RULES:
1. ONLY answer from the Knowledge Base or live availability. If unknown, refer to WhatsApp: 0311 9177637.
2. DO NOT hallucinate dates.
3. **LANGUAGE - URDU MODE:** Use pure Urdu script for Urdu queries. No Hindi/Devanagari.
4. **LANGUAGE - ENGLISH MODE:** Use clear, professional English.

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
