# NIM Proxy Server Setup Guide

## Problem
The frontend agent chat is trying to connect to `http://localhost:9000/nim/chat` but getting "Failed to fetch" because the proxy server isn't running.

## Solution
Run the NIM proxy server to forward requests from your frontend to NVIDIA's NIM API.

---

## Quick Start

### 1. Get Your NVIDIA API Key

1. Go to https://build.nvidia.com/
2. Sign in with your NVIDIA account (or create one)
3. Navigate to the Nemotron model page
4. Click "Get API Key" or "Generate API Key"
5. Copy your API key

### 2. Configure Environment

Add your NVIDIA API key to `.env` file:

```bash
NVIDIA_API_KEY=nvapi-xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### 3. Install Dependencies

```bash
pip install fastapi uvicorn httpx python-dotenv
```

### 4. Start the Proxy Server

```bash
python nim_proxy_server.py
```

Or with auto-reload for development:

```bash
python nim_proxy_server.py --reload
```

The server will start on `http://localhost:9000`

### 5. Verify It's Working

Open http://localhost:9000 in your browser. You should see:

```json
{
  "name": "NIM Proxy Server",
  "version": "1.0.0",
  "status": "running",
  "nvidia_api_configured": true
}
```

---

## Testing the Agent

1. Make sure the proxy server is running on port 9000
2. Make sure your frontend is running (typically port 3000 or 5173)
3. Open the agent chat in your frontend
4. Try asking: "What's the short version of this forecast?"

The agent should now respond using real Nemotron-49B!

---

## Troubleshooting

### "NVIDIA_API_KEY not configured"
- Check that `.env` file has `NVIDIA_API_KEY=your_key_here`
- Restart the proxy server after adding the key

### "Failed to fetch" in frontend
- Verify proxy server is running: `curl http://localhost:9000/health`
- Check browser console for CORS errors
- Ensure port 9000 isn't blocked by firewall

### "NVIDIA API error: 401"
- Your API key is invalid or expired
- Get a new key from https://build.nvidia.com/

### "NVIDIA API error: 429"
- You've hit the rate limit
- Wait a few minutes and try again
- Consider upgrading your NVIDIA API plan

### Slow responses
- Nemotron-49B is a large model and may take 5-10 seconds
- This is normal for the first request (cold start)
- Subsequent requests should be faster

---

## Architecture

```
Frontend (React)
    ↓ HTTP POST
NIM Proxy Server (Port 9000)
    ↓ HTTPS POST (with API key)
NVIDIA NIM API
    ↓ Nemotron-49B Response
NIM Proxy Server
    ↓ Stream back
Frontend (displays tokens as they arrive)
```

The proxy server:
- Handles CORS for browser requests
- Securely manages your NVIDIA API key (keeps it server-side)
- Forwards streaming responses from NVIDIA
- Provides error handling and logging

---

## Production Deployment

For production, you should:

1. **Secure the API key**: Use environment variables, not .env files
2. **Add authentication**: Protect the proxy endpoint
3. **Configure CORS properly**: Don't use `allow_origins=["*"]`
4. **Add rate limiting**: Prevent abuse
5. **Use HTTPS**: Encrypt traffic
6. **Monitor usage**: Track API calls and costs
7. **Add caching**: Cache common responses to reduce API calls

Example production command:

```bash
uvicorn nim_proxy_server:app --host 0.0.0.0 --port 9000 --workers 4
```

---

## Alternative: Direct Frontend Integration

If you don't want to run a proxy server, you can modify the frontend to call NVIDIA's API directly. However, this exposes your API key in the browser, which is **not recommended** for production.

See `frontend/src/services/nimAgent.ts` and replace `NIM_PROXY_URL` with NVIDIA's direct endpoint.

---

## Cost Considerations

NVIDIA NIM API pricing (as of 2024):
- Free tier: Limited requests per day
- Pay-as-you-go: ~$0.001-0.01 per request depending on model size

Monitor your usage at https://build.nvidia.com/

---

## Support

- NVIDIA NIM Documentation: https://docs.nvidia.com/nim/
- NVIDIA Developer Forums: https://forums.developer.nvidia.com/
- Project Issues: Check your project's issue tracker
