# NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5 Agent Integration

## Why This Model is Perfect for Your System

### ✅ Key Capabilities Matching Your Needs

1. **Advanced Reasoning** - Can understand complex forecasting queries
2. **Function Calling** - Native tool calling for your API endpoints
3. **Instruction Following** - Follows structured prompts accurately
4. **Math & Analysis** - MATH500: 97.4% accuracy (perfect for data analysis)
5. **128K Context** - Can handle large datasets and conversations
6. **Reasoning ON/OFF Modes** - Toggle between fast and deep thinking

### 🎯 Perfect Match for Your Architecture

Your system needs an agent that can:
- ✅ Understand: "Forecast AI adoption in India" → Parse intent
- ✅ Call Tools: Automatically invoke `/forecast` API endpoint
- ✅ Choose Model: Select Chronos vs ARIMA vs Hybrid
- ✅ Explain: Use XAI layer to provide insights
- ✅ Reason: Understand trends and patterns

**Nemotron-Super-49B-v1.5 does ALL of this!**

---

## Integration Architecture

```
User Query
    ↓
Nemotron Agent (Reasoning ON)
    ↓
Tool Selection & Parameter Extraction
    ↓
API Calls (FastAPI Backend)
    ├── /forecast (run prediction)
    ├── /forecast/{job_id}/status (check progress)
    ├── /forecast/{job_id}/results (get results)
    └── /forecast/{job_id}/series/{keyword} (detailed data)
    ↓
Response Generation with XAI
    ↓
User-Friendly Explanation
```

---

## Setup Instructions

### 1. Install Dependencies

```bash
# Create conda environment
conda create -n nemotron-agent python=3.12 -y
conda activate nemotron-agent

# Install vLLM for serving
pip install vllm==0.9.2

# Install OpenAI client for API calls
pip install openai

# Install FastAPI dependencies (if not already)
pip install fastapi uvicorn pydantic
```

### 2. Download Model

```bash
# Clone model from Hugging Face
git clone https://huggingface.co/nvidia/Llama-3_3-Nemotron-Super-49B-v1_5
```

### 3. Start vLLM Server with Tool Calling

```bash
# Start the model server with tool calling support
python3 -m vllm.entrypoints.openai.api_server \
  --model Llama-3_3-Nemotron-Super-49B-v1_5 \
  --trust-remote-code \
  --seed=1 \
  --host="0.0.0.0" \
  --port=5000 \
  --served-model-name "Llama-3_3-Nemotron-Super-49B-v1_5" \
  --tensor-parallel-size=8 \
  --max-model-len=65536 \
  --gpu-memory-utilization 0.95 \
  --enforce-eager \
  --enable-auto-tool-choice \
  --tool-parser-plugin "Llama-3_3-Nemotron-Super-49B-v1_5/llama_nemotron_toolcall_parser_no_streaming.py" \
  --tool-call-parser "llama_nemotron_json"
```

**Hardware Requirements:**
- Recommended: 2x NVIDIA H100-80GB or 2x A100-80GB
- Minimum: 1x H100-80GB (with optimizations)

---

## Agent Implementation

### Tool Definitions for Your API

```python
# backend/src/agent/tools.py

FORECAST_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "run_forecast",
            "description": "Run AI adoption forecast for specified keywords and time horizon",
            "parameters": {
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Keywords to forecast (e.g., ['ChatGPT', 'Generative AI'])"
                    },
                    "horizons": {
                        "type": "array",
                        "items": {"type": "integer"},
                        "description": "Forecast horizons in months (e.g., [3, 6, 12])"
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Start date in YYYY-MM-DD format"
                    },
                    "end_date": {
                        "type": "string",
                        "description": "End date in YYYY-MM-DD format"
                    },
                    "arxiv_categories": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Optional arXiv categories for academic data"
                    }
                },
                "required": ["keywords", "horizons", "start_date", "end_date"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_status",
            "description": "Check the status of a running forecast job",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID returned from run_forecast"
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast_results",
            "description": "Get the complete results of a finished forecast",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID of the completed forecast"
                    }
                },
                "required": ["job_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "explain_forecast",
            "description": "Get XAI explanations for why the forecast predicts certain trends",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID of the forecast to explain"
                    },
                    "keyword": {
                        "type": "string",
                        "description": "The specific keyword to explain"
                    }
                },
                "required": ["job_id", "keyword"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "compare_models",
            "description": "Compare performance of different forecasting models",
            "parameters": {
                "type": "object",
                "properties": {
                    "job_id": {
                        "type": "string",
                        "description": "The job ID containing model comparison data"
                    }
                },
                "required": ["job_id"]
            }
        }
    }
]
```

### Agent Client Implementation

```python
# backend/src/agent/nemotron_client.py

from openai import OpenAI
import json
import requests
from typing import Dict, Any, List

class NemotronAgent:
    """
    AI Agent powered by NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5
    Handles natural language queries and converts them to API calls
    """
    
    def __init__(
        self,
        nemotron_url: str = "http://localhost:5000/v1",
        backend_api_url: str = "http://localhost:8000"
    ):
        self.client = OpenAI(
            base_url=nemotron_url,
            api_key="dummy"  # vLLM doesn't require real API key
        )
        self.backend_api = backend_api_url
        self.conversation_history = []
        
    def chat(
        self,
        user_message: str,
        reasoning_mode: bool = True,
        temperature: float = 0.6,
        top_p: float = 0.95
    ) -> Dict[str, Any]:
        """
        Process user message and execute appropriate actions
        
        Args:
            user_message: Natural language query from user
            reasoning_mode: Enable deep reasoning (True) or fast mode (False)
            temperature: Sampling temperature (0.6 recommended for reasoning)
            top_p: Top-p sampling (0.95 recommended)
            
        Returns:
            Dict containing response and any tool call results
        """
        
        # Set system prompt based on reasoning mode
        system_prompt = "" if reasoning_mode else "/no_think"
        
        # Add user message to history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Call Nemotron with tool definitions
        completion = self.client.chat.completions.create(
            model="Llama-3_3-Nemotron-Super-49B-v1_5",
            messages=[
                {"role": "system", "content": system_prompt},
                *self.conversation_history
            ],
            tools=FORECAST_TOOLS,
            temperature=temperature,
            top_p=top_p,
            max_tokens=32768,
            stream=False
        )
        
        response_message = completion.choices[0].message
        
        # Check if model wants to call tools
        if response_message.tool_calls:
            return self._handle_tool_calls(response_message)
        else:
            # Direct response without tool calls
            self.conversation_history.append({
                "role": "assistant",
                "content": response_message.content
            })
            return {
                "response": response_message.content,
                "reasoning": self._extract_reasoning(response_message.content),
                "tool_calls": None
            }
    
    def _handle_tool_calls(self, message) -> Dict[str, Any]:
        """Execute tool calls and generate final response"""
        
        tool_results = []
        
        for tool_call in message.tool_calls:
            function_name = tool_call.function.name
            arguments = json.loads(tool_call.function.arguments)
            
            print(f"🔧 Calling tool: {function_name}")
            print(f"📋 Arguments: {arguments}")
            
            # Execute the tool
            result = self._execute_tool(function_name, arguments)
            tool_results.append({
                "tool": function_name,
                "arguments": arguments,
                "result": result
            })
            
            # Add tool result to conversation
            self.conversation_history.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })
        
        # Get final response from model after tool execution
        final_completion = self.client.chat.completions.create(
            model="Llama-3_3-Nemotron-Super-49B-v1_5",
            messages=self.conversation_history,
            temperature=0.6,
            top_p=0.95,
            max_tokens=32768,
            stream=False
        )
        
        final_response = final_completion.choices[0].message.content
        
        self.conversation_history.append({
            "role": "assistant",
            "content": final_response
        })
        
        return {
            "response": final_response,
            "reasoning": self._extract_reasoning(message.content),
            "tool_calls": tool_results
        }
    
    def _execute_tool(self, function_name: str, arguments: Dict) -> Dict:
        """Execute API calls to your FastAPI backend"""
        
        if function_name == "run_forecast":
            # POST /forecast
            response = requests.post(
                f"{self.backend_api}/forecast",
                json=arguments
            )
            return response.json()
        
        elif function_name == "get_forecast_status":
            # GET /forecast/{job_id}/status
            response = requests.get(
                f"{self.backend_api}/forecast/{arguments['job_id']}/status"
            )
            return response.json()
        
        elif function_name == "get_forecast_results":
            # GET /forecast/{job_id}/results
            response = requests.get(
                f"{self.backend_api}/forecast/{arguments['job_id']}/results"
            )
            return response.json()
        
        elif function_name == "explain_forecast":
            # GET /forecast/{job_id}/series/{keyword}
            response = requests.get(
                f"{self.backend_api}/forecast/{arguments['job_id']}/series/{arguments['keyword']}"
            )
            return response.json()
        
        elif function_name == "compare_models":
            # Extract model comparison from results
            response = requests.get(
                f"{self.backend_api}/forecast/{arguments['job_id']}/results"
            )
            results = response.json()
            return {
                "models_compared": results.get("stage7", {}).get("models_compared", []),
                "performance": results.get("stage7", {}).get("performance_summary", {}),
                "best_model": results.get("stage7", {}).get("best_model", "")
            }
        
        return {"error": f"Unknown function: {function_name}"}
    
    def _extract_reasoning(self, content: str) -> str:
        """Extract reasoning from <think> tags"""
        if "<think>" in content and "</think>" in content:
            start = content.find("<think>") + 7
            end = content.find("</think>")
            return content[start:end].strip()
        return ""
    
    def reset_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []


# Example usage
if __name__ == "__main__":
    agent = NemotronAgent()
    
    # Example queries
    queries = [
        "Forecast AI adoption for ChatGPT over the next 6 months",
        "Show me the trend of Generative AI after 2023",
        "Explain why the ChatGPT prediction increased",
        "Compare Chronos model vs ARIMA for accuracy"
    ]
    
    for query in queries:
        print(f"\n{'='*80}")
        print(f"User: {query}")
        print(f"{'='*80}")
        
        result = agent.chat(query)
        
        if result["reasoning"]:
            print(f"\n🧠 Reasoning:\n{result['reasoning']}")
        
        if result["tool_calls"]:
            print(f"\n🔧 Tool Calls:")
            for call in result["tool_calls"]:
                print(f"  - {call['tool']}: {call['arguments']}")
        
        print(f"\n💬 Response:\n{result['response']}")
```

---

## Usage Examples

### Example 1: Simple Forecast Query

**User:** "Forecast AI adoption in India for the next 3 months"

**Agent Process:**
1. **Reasoning:** Understands user wants forecast for India region
2. **Tool Call:** `run_forecast(keywords=["AI adoption India"], horizons=[3], ...)`
3. **Response:** "Based on the forecast, AI adoption in India is expected to grow by 15% over the next 3 months..."

### Example 2: Trend Analysis

**User:** "Show trend of Generative AI after 2023"

**Agent Process:**
1. **Reasoning:** Needs historical data from 2023 onwards
2. **Tool Call:** `run_forecast(keywords=["Generative AI"], start_date="2023-01-01", ...)`
3. **Tool Call:** `get_forecast_results(job_id="...")`
4. **Response:** "Generative AI showed explosive growth starting November 2022 with ChatGPT launch..."

### Example 3: Explanation Request

**User:** "Explain why the prediction increased"

**Agent Process:**
1. **Reasoning:** User wants XAI explanation
2. **Tool Call:** `explain_forecast(job_id="...", keyword="ChatGPT")`
3. **Response:** "The prediction increased due to: 1) Attention weights on recent months showing strong momentum, 2) SHAP analysis indicating positive contribution from..."

### Example 4: Model Comparison

**User:** "Compare AI vs Robotics adoption"

**Agent Process:**
1. **Reasoning:** Needs to run forecasts for both and compare
2. **Tool Call:** `run_forecast(keywords=["AI", "Robotics"], ...)`
3. **Tool Call:** `compare_models(job_id="...")`
4. **Response:** "AI adoption is growing 3x faster than Robotics. Chronos model shows 98.26% accuracy..."

---

## Configuration

### Reasoning Modes

**Reasoning ON (Default):**
- Temperature: 0.6
- Top P: 0.95
- Use for: Complex queries, explanations, analysis
- Response time: Slower but more accurate

**Reasoning OFF (/no_think):**
- Temperature: Greedy (0.0)
- Use for: Simple queries, quick responses
- Response time: Faster

### Performance Tuning

```python
# For faster responses (simple queries)
agent.chat(
    "What's the latest forecast?",
    reasoning_mode=False,  # Fast mode
    temperature=0.0
)

# For complex analysis (deep thinking)
agent.chat(
    "Analyze the correlation between funding and adoption trends",
    reasoning_mode=True,  # Reasoning mode
    temperature=0.6,
    top_p=0.95
)
```

---

## Integration with Your Frontend

### Add Agent Endpoint to FastAPI

```typescript
// frontend/src/services/api.ts

export const chatWithAgent = async (message: string): Promise<any> => {
  const response = await apiClient.post('/agent/chat', {
    message,
    reasoning_mode: true
  });
  return response.data;
};
```

### Frontend Chat Component

```typescript
// frontend/src/components/AgentChat.tsx

const AgentChat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  
  const sendMessage = async () => {
    const response = await chatWithAgent(input);
    setMessages([
      ...messages,
      { role: 'user', content: input },
      { role: 'assistant', content: response.response, reasoning: response.reasoning }
    ]);
  };
  
  return (
    <div className="chat-container">
      {messages.map((msg, i) => (
        <div key={i} className={`message ${msg.role}`}>
          {msg.reasoning && (
            <div className="reasoning">🧠 {msg.reasoning}</div>
          )}
          <div className="content">{msg.content}</div>
        </div>
      ))}
      <input value={input} onChange={(e) => setInput(e.target.value)} />
      <button onClick={sendMessage}>Send</button>
    </div>
  );
};
```

---

## Deployment Checklist

- [ ] Install vLLM 0.9.2
- [ ] Download Nemotron model
- [ ] Start vLLM server with tool calling
- [ ] Implement agent client
- [ ] Define tool functions
- [ ] Add agent endpoint to FastAPI
- [ ] Create frontend chat interface
- [ ] Test with example queries
- [ ] Monitor GPU usage
- [ ] Set up logging

---

## Performance Benchmarks

**Model Accuracy:**
- MATH500: 97.4% (excellent for data analysis)
- AIME 2024: 87.5% (strong reasoning)
- Tool Calling (BFCL v3): 71.75% (good function calling)
- ArenaHard: 92.0% (excellent chat quality)

**Your Use Case:**
- ✅ Forecast queries: Excellent
- ✅ Trend analysis: Excellent
- ✅ Explanations: Excellent
- ✅ Model comparison: Excellent

---

## Next Steps

1. **Start vLLM Server** - Get the model running
2. **Implement Agent Client** - Use the code above
3. **Test Tool Calling** - Verify API integration
4. **Add to Frontend** - Create chat interface
5. **Deploy** - Production deployment

**Estimated Setup Time:** 2-4 hours  
**Hardware Required:** 2x H100 or 2x A100 GPUs

---

**Status:** Ready for Implementation ✅  
**Model:** NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5  
**Capabilities:** Tool Calling, Reasoning, 128K Context  
**Perfect Match:** YES 🎯
