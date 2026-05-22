# 🚀 AI Agent Quick Start Guide

## NVIDIA Llama-3.3-Nemotron-Super-49B-v1.5 Integration

**Status:** Ready to Deploy ✅  
**Setup Time:** 2-4 hours  
**Hardware:** 2x H100 or 2x A100 GPUs

---

## 📋 Prerequisites

- [ ] NVIDIA GPU (H100 or A100 recommended)
- [ ] CUDA 12.1+
- [ ] Python 3.12
- [ ] 160GB+ GPU memory (for 2x GPUs)
- [ ] Fast internet (model is ~98GB)

---

## 🔧 Installation Steps

### Step 1: Create Environment

```bash
# Create conda environment
conda create -n nemotron-agent python=3.12 -y
conda activate nemotron-agent

# Install vLLM
pip install vllm==0.9.2

# Install dependencies
pip install openai requests fastapi uvicorn pydantic
```

### Step 2: Download Model

```bash
# Clone model from Hugging Face
cd backend
git clone https://huggingface.co/nvidia/Llama-3_3-Nemotron-Super-49B-v1_5
```

### Step 3: Start vLLM Server

```bash
# Start Nemotron with tool calling support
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

**Wait for:** "Application startup complete" message

### Step 4: Update Backend

Add agent routes to your FastAPI app:

```python
# backend/src/app.ts (or main.py if using Python backend)

from src.routes import agent

app.include_router(agent.router)
```

### Step 5: Set Environment Variables

```bash
# .env file
NEMOTRON_URL=http://localhost:5000/v1
BACKEND_URL=http://localhost:8000
```

### Step 6: Start Backend

```bash
# Start your FastAPI backend
cd backend
uvicorn src.app:app --host 0.0.0.0 --port 8000 --reload
```

---

## 🧪 Testing

### Test 1: Health Check

```bash
curl http://localhost:8000/agent/health
```

**Expected:** `{"status": "healthy", ...}`

### Test 2: Simple Query

```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Hello, can you help me forecast AI trends?",
    "reasoning_mode": false
  }'
```

### Test 3: Forecast Query

```bash
curl -X POST http://localhost:8000/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Forecast ChatGPT adoption for the next 6 months",
    "reasoning_mode": true
  }'
```

### Test 4: Python Client

```python
import requests

response = requests.post(
    "http://localhost:8000/agent/chat",
    json={
        "message": "Compare Chronos vs ARIMA model accuracy",
        "reasoning_mode": True
    }
)

result = response.json()
print(f"Response: {result['response']}")
print(f"Reasoning: {result['reasoning']}")
print(f"Tool Calls: {result['tool_calls']}")
```

---

## 📊 Example Queries

### 1. Simple Forecast
**Query:** "Forecast AI adoption for ChatGPT over 6 months"

**Agent Actions:**
1. Calls `run_forecast(keywords=["ChatGPT"], horizons=[6], ...)`
2. Polls `get_forecast_status()` until complete
3. Retrieves `get_forecast_results()`
4. Explains results in natural language

### 2. Trend Analysis
**Query:** "Show trend of Generative AI from 2023 to now"

**Agent Actions:**
1. Calls `run_forecast(start_date="2023-01-01", ...)`
2. Gets `get_forecast_series()` for detailed data
3. Analyzes trend patterns
4. Provides insights

### 3. Explanation Request
**Query:** "Explain why ChatGPT prediction increased"

**Agent Actions:**
1. Calls `explain_forecast()` for XAI data
2. Analyzes attention maps and SHAP values
3. Identifies key events (ChatGPT launch, etc.)
4. Provides human-readable explanation

### 4. Model Comparison
**Query:** "Compare Chronos vs ARIMA accuracy"

**Agent Actions:**
1. Calls `compare_models()`
2. Analyzes performance metrics
3. Calculates improvement percentages
4. Recommends best model

---

## 🎨 Frontend Integration

### Add Chat Component

```typescript
// frontend/src/components/AgentChat.tsx

import { useState } from 'react';
import { chatWithAgent } from '../services/api';

export const AgentChat = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  
  const sendMessage = async () => {
    if (!input.trim()) return;
    
    setLoading(true);
    const userMsg = { role: 'user', content: input };
    setMessages([...messages, userMsg]);
    
    try {
      const response = await chatWithAgent(input);
      
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: response.response,
        reasoning: response.reasoning,
        toolCalls: response.tool_calls
      }]);
    } catch (error) {
      console.error('Chat error:', error);
    } finally {
      setLoading(false);
      setInput('');
    }
  };
  
  return (
    <div className="chat-container">
      <div className="messages">
        {messages.map((msg, i) => (
          <div key={i} className={`message ${msg.role}`}>
            {msg.reasoning && (
              <div className="reasoning">
                🧠 <strong>Thinking:</strong> {msg.reasoning}
              </div>
            )}
            <div className="content">{msg.content}</div>
            {msg.toolCalls && (
              <div className="tool-calls">
                🔧 <strong>Actions:</strong>
                {msg.toolCalls.map((tc, j) => (
                  <div key={j}>• {tc.tool}</div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
      
      <div className="input-area">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={(e) => e.key === 'Enter' && sendMessage()}
          placeholder="Ask about AI trends..."
          disabled={loading}
        />
        <button onClick={sendMessage} disabled={loading}>
          {loading ? 'Thinking...' : 'Send'}
        </button>
      </div>
    </div>
  );
};
```

### Add API Function

```typescript
// frontend/src/services/api.ts

export const chatWithAgent = async (
  message: string,
  reasoningMode: boolean = true
): Promise<any> => {
  const response = await apiClient.post('/agent/chat', {
    message,
    reasoning_mode: reasoningMode
  });
  return response.data;
};
```

---

## 🔍 Monitoring

### Check vLLM Server

```bash
# Check if server is running
curl http://localhost:5000/health

# Check model info
curl http://localhost:5000/v1/models
```

### Check Agent Status

```bash
# Agent health
curl http://localhost:8000/agent/health

# Agent capabilities
curl http://localhost:8000/agent/capabilities

# Conversation history
curl http://localhost:8000/agent/history
```

### GPU Usage

```bash
# Monitor GPU usage
nvidia-smi -l 1

# Expected: ~90-95% GPU utilization when processing
```

---

## ⚙️ Configuration

### Reasoning Modes

**Reasoning ON (Default):**
- Best for: Complex queries, analysis, explanations
- Temperature: 0.6
- Top P: 0.95
- Response time: 5-15 seconds

**Reasoning OFF (/no_think):**
- Best for: Simple queries, quick responses
- Temperature: 0.0 (greedy)
- Response time: 1-3 seconds

### Performance Tuning

```python
# Fast mode for simple queries
response = agent.chat(
    "What's the latest forecast?",
    reasoning_mode=False,
    temperature=0.0
)

# Deep thinking for complex analysis
response = agent.chat(
    "Analyze correlation between funding and adoption",
    reasoning_mode=True,
    temperature=0.6,
    top_p=0.95
)
```

---

## 🐛 Troubleshooting

### Issue: vLLM won't start

**Solution:**
```bash
# Check CUDA
nvidia-smi

# Check GPU memory
nvidia-smi --query-gpu=memory.free --format=csv

# Reduce memory usage
--gpu-memory-utilization 0.85
```

### Issue: Agent returns errors

**Solution:**
```bash
# Check backend is running
curl http://localhost:8000/health

# Check Nemotron is running
curl http://localhost:5000/health

# Check environment variables
echo $NEMOTRON_URL
echo $BACKEND_URL
```

### Issue: Slow responses

**Solution:**
- Use reasoning_mode=False for simple queries
- Reduce max_tokens
- Check GPU utilization
- Consider batching requests

---

## 📈 Performance Benchmarks

**Model Accuracy:**
- MATH500: 97.4%
- Tool Calling: 71.75%
- Chat Quality: 92.0%

**Response Times:**
- Simple query (no reasoning): 1-3 seconds
- Complex query (with reasoning): 5-15 seconds
- Tool calling: +2-5 seconds per tool

**Throughput:**
- Single H100: ~50 tokens/second
- 2x H100: ~100 tokens/second

---

## ✅ Deployment Checklist

- [ ] vLLM server running on port 5000
- [ ] Backend API running on port 8000
- [ ] Environment variables set
- [ ] Health checks passing
- [ ] Test queries working
- [ ] Frontend integrated
- [ ] Monitoring setup
- [ ] GPU usage optimal

---

## 🎯 Next Steps

1. **Test thoroughly** - Try various query types
2. **Monitor performance** - Track response times
3. **Optimize** - Tune parameters for your use case
4. **Scale** - Add load balancing if needed
5. **Iterate** - Improve based on user feedback

---

## 📚 Resources

- [Nemotron Model Card](https://huggingface.co/nvidia/Llama-3_3-Nemotron-Super-49B-v1_5)
- [vLLM Documentation](https://docs.vllm.ai/)
- [Tool Calling Guide](https://docs.vllm.ai/en/latest/serving/openai_compatible_server.html#tool-calling)
- [Integration Guide](./NEMOTRON_AGENT_INTEGRATION.md)

---

**Status:** Ready to Deploy ✅  
**Estimated Setup Time:** 2-4 hours  
**Support:** Check logs and health endpoints
