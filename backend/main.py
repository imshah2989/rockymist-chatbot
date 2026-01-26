from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from llm_service import get_chat_response
from calendar_service import check_availability, get_property_summary, get_available_properties, PROPERTIES


app = FastAPI(title="RockyMist Chatbot API")

# Enable CORS for React Frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # In production, set to specific domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str
    language: str = "en"

class ChatResponse(BaseModel):
    response: str

class AvailabilityRequest(BaseModel):
    property_key: str
    check_in: str
    check_out: str

class SearchRequest(BaseModel):
    check_in: str
    check_out: str

@app.get("/")
def read_root():
    return {"status": "online", "message": "RockyMist Backend is running"}

@app.post("/chat", response_model=ChatResponse)
def chat_endpoint(request: ChatRequest):
    if not request.message:
        raise HTTPException(status_code=400, detail="Message is required")
    
    response_text = get_chat_response(request.message, request.language)
    return ChatResponse(response=response_text)

@app.get("/properties")
def list_properties():
    return get_property_summary()

@app.post("/check-availability")
def check_property_availability(request: AvailabilityRequest):
    result = check_availability(request.property_key, request.check_in, request.check_out)
    return result

@app.post("/search-available")
def search_available_properties(request: SearchRequest):
    results = get_available_properties(request.check_in, request.check_out)
    return results
