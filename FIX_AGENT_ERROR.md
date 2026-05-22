# Fix: "Failed to fetch" Agent Error

## The Problem

When you try to use the AI agent in your dashboard, you see:
```
Something went wrong: Failed to fetch.
```

This happens because the frontend is trying to connect to a NIM proxy server at `http://localhost:9000/nim/chat`, but that server isn't running.

---

## The Solution (3 Steps)

### Step 1: Get Your NVIDIA API Key

1. Visit https://build.nvidia.com/
2. Sign in (or create an NVIDIA account)
3. Find the **Llama 3.3 Nemotron Super 49B** model
4. Click **"Get API Key"** or **"Generate API Key"**
5. Copy the key (starts with `nvapi-`)

### Step 2: Add API Key to .env

Open the `.env` file in the project root and replace the placeholder:

```bash
NVIDIA_API_KEY=nvapi-your-actual-key-here
```

Save the file.

### Step 3: Start the NIM Proxy Server

**Option A: Use the batch file (easiest on Windows)**
```bash
start_nim_proxy.bat
```

**Option B: Run directly with Python**
```bash
python nim_proxy_server.py
```

You should see:
```
🚀 NIM Proxy Server Starting
================================================================================
Host: 0.0.0.0
Port: 9000
NVIDIA API Key: ✅ Set
================================================================================
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:9000
```

---

## Verify It's Working

### Test 1: Check the proxy server
Open http://localhost:9000 in your browser.

You should see:
```json
{
  "name": "NIM Proxy Server",
  "version": "1.0.0",
  "status": "running",
  "nvidia_api_configured": true
}
```

### Test 2: Try the agent
1. Go to your dashboard (frontend)
2. Open the agent chat panel
3. Type: **"What's the short version of this forecast?"**
4. You should get a response from Nemotron-49B!

---

## Common Issues

### Issue: "NVIDIA_API_KEY not configured"

**Cause**: The API key isn't set in `.env` or the proxy server wasn't restarted after adding it.

**Fix**:
1. Check `.env` has `NVIDIA_API_KEY=nvapi-...`
2. Stop the proxy server (Ctrl+C)
3. Start it again: `python nim_proxy_server.py`

---

### Issue: Still getting "Failed to fetch"

**Cause**: The proxy server isn't running or is on the wrong port.

**Fix**:
1. Check if proxy is running: `curl http://localhost:9000/health`
2. If not running, start it: `python nim_proxy_server.py`
3. Check Windows Firewall isn't blocking port 9000

---

### Issue: "NVIDIA API error: 401 Unauthorized"

**Cause**: Your API key is invalid or expired.

**Fix**:
1. Go back to https://build.nvidia.com/
2. Generate a new API key
3. Update `.env` with the new key
4. Restart the proxy server

---

### Issue: "NVIDIA API error: 429 Too Many Requests"

**Cause**: You've hit the rate limit on the free tier.

**Fix**:
1. Wait 5-10 minutes
2. Try again
3. Consider upgrading your NVIDIA API plan if you need higher limits

---

### Issue: Agent is very slow (10+ seconds)

**Cause**: Nemotron-49B is a massive model. First request has "cold start" delay.

**This is normal!** Subsequent requests should be faster (3-5 seconds).

---

## Architecture Overview

```
┌─────────────────┐
│  Your Browser   │
│   (Frontend)    │
└────────┬────────┘
         │ HTTP POST to localhost:9000
         ↓
┌─────────────────┐
│  NIM Proxy      │  ← Runs on your machine
│  (Port 9000)    │  ← Manages API key securely
└────────┬────────┘
         │ HTTPS POST with API key
         ↓
┌─────────────────┐
│  NVIDIA NIM API │  ← Cloud-hosted Nemotron-49B
│  (Cloud)        │
└────────┬────────┘
         │ Streaming response
         ↓
┌─────────────────┐
│  Your Browser   │  ← Tokens appear as they're generated
└─────────────────┘
```

**Why a proxy?**
- Keeps your API key secure (server-side only)
- Handles CORS for browser requests
- Provides error handling and logging
- Enables streaming responses

---

## What You Can Ask the Agent

Once it's working, try these:

- **"What's the short version of this forecast?"**
- **"Why is ChatGPT projected to rise 15%?"**
- **"What events drove the most growth?"**
- **"How reliable is this model really?"**
- **"What could break this forecast?"**
- **"What happens if a new model drops in the next 3 months?"**

The agent has full context of your forecast data and can explain trends, metrics, and predictions.

---

## Next Steps

Once the agent is working:

1. **Explore the agent features**: Try different questions
2. **Check the reasoning mode**: Toggle between "Deep" and "Fast" mode
3. **Review the context**: The agent sees your forecast data, metrics, and events
4. **Customize the prompts**: Edit `frontend/src/services/nimAgent.ts` to adjust the agent's personality

---

## Need More Help?

- **NIM Proxy Setup Guide**: See `NIM_PROXY_SETUP.md`
- **Agent Integration Docs**: See `backend/NEMOTRON_AGENT_INTEGRATION.md`
- **NVIDIA NIM Docs**: https://docs.nvidia.com/nim/
- **Get API Key**: https://build.nvidia.com/

---

## Quick Reference Commands

```bash
# Start proxy server
python nim_proxy_server.py

# Start with auto-reload (development)
python nim_proxy_server.py --reload

# Check if proxy is running
curl http://localhost:9000/health

# Install dependencies
pip install -r requirements.txt

# View proxy logs
# (logs appear in terminal where you ran the server)
```

---

## Cost & Usage

**Free Tier**: NVIDIA provides free API access with rate limits
**Paid Tier**: Available if you need higher throughput

Monitor your usage at: https://build.nvidia.com/

Each agent query costs approximately:
- Simple question: ~100-500 tokens (~$0.001)
- Complex reasoning: ~1000-2000 tokens (~$0.01)

The free tier should be sufficient for development and testing.
