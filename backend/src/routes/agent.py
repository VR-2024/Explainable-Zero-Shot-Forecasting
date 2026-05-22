"""
Agent API Routes
Exposes Nemotron agent through REST API
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import os

# Import agent (will be initialized on first use)
from ..agent.nemotron_client import NemotronAgent

router = APIRouter(prefix="/agent", tags=["agent"])

# Global agent instance (lazy initialization)
_agent_instance: Optional[NemotronAgent] = None


def get_agent() -> NemotronAgent:
    """Get or create agent instance"""
    global _agent_instance
    
    if _agent_instance is None:
        nemotron_url = os.getenv("NEMOTRON_URL", "http://localhost:5000/v1")
        backend_url = os.getenv("BACKEND_URL", "http://localhost:8000")
        
        _agent_instance = NemotronAgent(
            nemotron_url=nemotron_url,
            backend_api_url=backend_url
        )
    
    return _agent_instance


# Request/Response Models
class ChatRequest(BaseModel):
    message: str
    reasoning_mode: bool = True
    temperature: Optional[float] = 0.6
    top_p: Optional[float] = 0.95
    max_tokens: Optional[int] = 32768
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    response: str
    reasoning: Optional[str] = None
    tool_calls: Optional[List[Dict[str, Any]]] = None
    success: bool
    error: Optional[str] = None
    session_id: Optional[str] = None


class ResetRequest(BaseModel):
    session_id: Optional[str] = None


# Routes
@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(request: ChatRequest):
    """
    Chat with the AI agent
    
    The agent can:
    - Understand natural language queries
    - Call appropriate API endpoints
    - Explain forecasting results
    - Compare models
    - Provide insights
    
    Example queries:
    - "Forecast AI adoption for ChatGPT over 6 months"
    - "Show trend of Generative AI after 2023"
    - "Explain why the prediction increased"
    - "Compare Chronos vs ARIMA accuracy"
    """
    try:
        agent = get_agent()
        
        result = agent.chat(
            user_message=request.message,
            reasoning_mode=request.reasoning_mode,
            temperature=request.temperature or 0.6,
            top_p=request.top_p or 0.95,
            max_tokens=request.max_tokens or 32768
        )
        
        return ChatResponse(
            response=result["response"],
            reasoning=result.get("reasoning"),
            tool_calls=result.get("tool_calls"),
            success=result["success"],
            error=result.get("error"),
            session_id=request.session_id
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reset")
async def reset_conversation(request: ResetRequest):
    """
    Reset the conversation history
    
    Clears all previous messages and tool calls
    """
    try:
        agent = get_agent()
        agent.reset_conversation()
        
        return {
            "message": "Conversation history cleared",
            "session_id": request.session_id
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/history")
async def get_conversation_history():
    """
    Get the current conversation history
    
    Returns all messages exchanged with the agent
    """
    try:
        agent = get_agent()
        history = agent.get_conversation_history()
        
        return {
            "history": history,
            "message_count": len(history)
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def agent_health():
    """
    Check if the agent is available and healthy
    
    Tests connection to both Nemotron and backend API
    """
    try:
        agent = get_agent()
        
        # Test simple query
        result = agent.chat(
            "Hello",
            reasoning_mode=False,
            temperature=0.0
        )
        
        return {
            "status": "healthy" if result["success"] else "degraded",
            "nemotron_url": agent.client.base_url,
            "backend_url": agent.backend_api,
            "model": agent.model_name,
            "test_response": result["response"][:100] if result["success"] else None,
            "error": result.get("error")
        }
        
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.get("/capabilities")
async def get_agent_capabilities():
    """
    Get information about agent capabilities
    
    Returns list of available tools and their descriptions
    """
    from ..agent.tools import FORECAST_TOOLS
    
    capabilities = []
    for tool in FORECAST_TOOLS:
        func = tool["function"]
        capabilities.append({
            "name": func["name"],
            "description": func["description"],
            "parameters": list(func["parameters"]["properties"].keys()),
            "required": func["parameters"].get("required", [])
        })
    
    return {
        "model": "NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5",
        "capabilities": {
            "reasoning": True,
            "tool_calling": True,
            "context_length": 128000,
            "languages": ["English", "German", "French", "Italian", "Portuguese", "Hindi", "Spanish", "Thai"]
        },
        "available_tools": capabilities,
        "example_queries": [
            "Forecast AI adoption for ChatGPT over the next 6 months",
            "Show me the trend of Generative AI from 2023 to now",
            "Explain why the ChatGPT prediction increased",
            "Compare Chronos model vs ARIMA for accuracy",
            "What's the best model for forecasting AI trends?",
            "Analyze the correlation between funding and adoption"
        ]
    }
