---
title: RockyMist Chatbot API
emoji: 🏔️
colorFrom: yellow
colorTo: orange
sdk: docker
pinned: false
---

# RockyMist Guest House Chatbot - Backend API

This is the backend API for the RockyMist Guest House chatbot, powered by Cerebras Cloud (Llama 3.3 70B) with strict RAG implementation.

## Features

- 🤖 AI-powered customer support using Cerebras Llama 3.3 70B
- 🌐 Bilingual support (English & Urdu)
- 📚 Knowledge base with guest house information
- 🔒 Strict RAG - only answers from knowledge base
- ⚡ Fast API responses

## API Endpoints

### Health Check
```bash
GET /
```

### Chat
```bash
POST /chat
Content-Type: application/json

{
  "message": "What amenities do you offer?",
  "language": "en"
}
```

## Environment Variables

Set the following secret in your Hugging Face Space settings:

- `CEREBRAS_API_KEY` - Your Cerebras Cloud API key

## Local Development

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

## Tech Stack

- FastAPI
- Cerebras Cloud SDK
- Python 3.9
- Docker
