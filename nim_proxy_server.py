#!/usr/bin/env python3
"""
NIM Proxy Server - Forwards requests to NVIDIA NIM API
Handles CORS and API key management for frontend
"""

import os
import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
import httpx
from pydantic import BaseModel
from typing import List, Dict, Any, Optional
import uvicorn

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="NIM Proxy Server",
    description="Proxy server for NVIDIA NIM API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# NVIDIA NIM API configuration
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY", "")
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

if not NVIDIA_API_KEY:
    logger.warning("⚠️  NVIDIA_API_KEY not set in environment variables!")
    logger.warning("⚠️  Add NVIDIA_API_KEY=your_key_here to .env file")

# Request/Response models
class Message(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    model: str
    messages: List[Message]
    temperature: Optional[float] = 0.6
    top_p: Optional[float] = 0.9
    max_tokens: Optional[int] = 800
    stream: Optional[bool] = False

@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "name": "NIM Proxy Server",
        "version": "1.0.0",
        "status": "running",
        "nvidia_api_configured": bool(NVIDIA_API_KEY)
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "nvidia_api_key_set": bool(NVIDIA_API_KEY)
    }

@app.post("/nim/chat")
async def nim_chat(request: ChatRequest):
    """
    Proxy chat requests to NVIDIA NIM API
    Supports both streaming and non-streaming responses
    """
    
    if not NVIDIA_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="NVIDIA_API_KEY not configured. Add it to .env file."
        )
    
    # Prepare request for NVIDIA API
    headers = {
        "Authorization": f"Bearer {NVIDIA_API_KEY}",
        "Content-Type": "application/json"
    }
    
    payload = {
        "model": request.model,
        "messages": [{"role": m.role, "content": m.content} for m in request.messages],
        "temperature": request.temperature,
        "top_p": request.top_p,
        "max_tokens": request.max_tokens,
        "stream": request.stream
    }
    
    logger.info(f"Forwarding request to NVIDIA NIM API: {request.model}")
    
    try:
        if request.stream:
            # Streaming response - keep client alive for the duration of the stream
            async def stream_generator():
                async with httpx.AsyncClient(timeout=120.0) as client:
                    async with client.stream(
                        "POST",
                        f"{NVIDIA_BASE_URL}/chat/completions",
                        headers=headers,
                        json=payload
                    ) as response:
                        if response.status_code != 200:
                            error_text = await response.aread()
                            logger.error(f"NVIDIA API error: {response.status_code} - {error_text}")
                            raise HTTPException(
                                status_code=response.status_code,
                                detail=f"NVIDIA API error: {error_text.decode()}"
                            )
                        
                        async for chunk in response.aiter_bytes():
                            yield chunk
            
            return StreamingResponse(
                stream_generator(),
                media_type="text/event-stream"
            )
            else:
                # Non-streaming response
                async with httpx.AsyncClient(timeout=120.0) as client:
                    response = await client.post(
                        f"{NVIDIA_BASE_URL}/chat/completions",
                        headers=headers,
                        json=payload
                    )
                    
                    if response.status_code != 200:
                        logger.error(f"NVIDIA API error: {response.status_code} - {response.text}")
                        raise HTTPException(
                            status_code=response.status_code,
                            detail=f"NVIDIA API error: {response.text}"
                        )
                    
                    return response.json()
    
    except httpx.TimeoutException:
        logger.error("Request to NVIDIA API timed out")
        raise HTTPException(
            status_code=504,
            detail="Request to NVIDIA API timed out"
        )
    except httpx.RequestError as e:
        logger.error(f"Request error: {str(e)}")
        raise HTTPException(
            status_code=502,
            detail=f"Failed to connect to NVIDIA API: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )

if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="NIM Proxy Server")
    parser.add_argument("--host", default="0.0.0.0", help="Host to bind to")
    parser.add_argument("--port", type=int, default=9000, help="Port to bind to")
    parser.add_argument("--reload", action="store_true", help="Enable auto-reload")
    
    args = parser.parse_args()
    
    print("="*80)
    print("🚀 NIM Proxy Server Starting")
    print("="*80)
    print(f"Host: {args.host}")
    print(f"Port: {args.port}")
    print(f"NVIDIA API Key: {'✅ Set' if NVIDIA_API_KEY else '❌ Not Set'}")
    print("="*80)
    
    if not NVIDIA_API_KEY:
        print("\n⚠️  WARNING: NVIDIA_API_KEY not set!")
        print("Add the following to your .env file:")
        print("NVIDIA_API_KEY=your_nvidia_api_key_here")
        print("\nGet your API key from: https://build.nvidia.com/")
        print("="*80)
    
    uvicorn.run(
        "nim_proxy_server:app",
        host=args.host,
        port=args.port,
        reload=args.reload,
        log_level="info"
    )
