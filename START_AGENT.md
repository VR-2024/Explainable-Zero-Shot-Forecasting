# Quick Start: Fix Agent "Failed to fetch" Error

## ✅ Your API Key is Already Configured!

I found your NVIDIA API key and configured it in:
- `.env` (main project)
- `backend/.env` (backend)
- `nim-proxy.mjs` (Node.js proxy)

---

## 🚀 Start the Proxy Server (Choose One)

You have **two options** for the proxy server:

### Option 1: Node.js Proxy (Simpler, Recommended)

**Start it:**
```bash
node nim-proxy.mjs
```

Or double-click: **`start_nim_proxy_node.bat`**

**You should see:**
```
NIM proxy running on http://localhost:9000
POST http://localhost:9000/nim/chat  →  NVIDIA NIM API
```

---

### Option 2: Python Proxy (More Features)

**Start it:**
```bash
python nim_proxy_server.py
```

Or double-click: **`start_nim_proxy.bat`**

**You should see:**
```
🚀 NIM Proxy Server Starting
Host: 0.0.0.0
Port: 9000
NVIDIA API Key: ✅ Set
```

---

## ✅ Test It's Working

### 1. Check the proxy is running
Open in browser: http://localhost:9000/health

**Node.js proxy:** Should show `OK`  
**Python proxy:** Should show JSON with status

### 2. Try the agent
1. Open your dashboard frontend
2. Click on the agent chat
3. Type: **"What's the short version of this forecast?"**
4. You should get a response from Nemotron-49B! 🎉

---

## 🎯 Quick Commands

```bash
# Start Node.js proxy (recommended)
node nim-proxy.mjs

# Start Python proxy (alternative)
python nim_proxy_server.py

# Check if proxy is running
curl http://localhost:9000/health

# Or open in browser
start http://localhost:9000/health
```

---

## 🐛 Troubleshooting

### Still getting "Failed to fetch"?

1. **Check proxy is running:**
   ```bash
   curl http://localhost:9000/health
   ```
   If this fails, the proxy isn't running.

2. **Check the port:**
   - Frontend expects: `http://localhost:9000/nim/chat`
   - Proxy should be on port 9000 (now fixed!)

3. **Check firewall:**
   - Windows Firewall might block port 9000
   - Allow Node.js or Python through firewall

4. **Restart everything:**
   - Stop the proxy (Ctrl+C)
   - Start it again
   - Refresh your browser

---

### "Cannot find module" (Node.js)

Node.js proxy uses only built-in modules, no installation needed!

If you still get errors:
```bash
node --version
```
Make sure you have Node.js 14+ installed.

---

### Slow responses (10+ seconds)

**This is normal!** Nemotron-49B is a huge model:
- First request: 10-15 seconds (cold start)
- Subsequent requests: 3-5 seconds

---

## 📊 What You Can Ask

Once working, try these questions:

- **"What's the short version of this forecast?"**
- **"Why is ChatGPT projected to rise?"**
- **"What events drove the most growth?"**
- **"How reliable is this model?"**
- **"What could break this forecast?"**
- **"Compare the 3-month vs 12-month predictions"**

The agent has full context of your forecast data!

---

## 🔄 Which Proxy Should I Use?

### Use **Node.js** (`nim-proxy.mjs`) if:
- ✅ You want simplicity
- ✅ You already have Node.js installed
- ✅ You don't need advanced features

### Use **Python** (`nim_proxy_server.py`) if:
- ✅ You want better logging
- ✅ You want a health check endpoint with JSON
- ✅ You're already running Python services
- ✅ You want to extend it later

**Both work equally well!** Pick whichever is easier for you.

---

## 🎉 Summary

1. ✅ API key is already configured
2. ✅ Proxy files are ready
3. ✅ Just run: `node nim-proxy.mjs` or `python nim_proxy_server.py`
4. ✅ Test: http://localhost:9000/health
5. ✅ Use the agent in your dashboard!

---

## 📚 More Help

- **Detailed setup:** `NIM_PROXY_SETUP.md`
- **Full troubleshooting:** `FIX_AGENT_ERROR.md`
- **Agent integration:** `backend/NEMOTRON_AGENT_INTEGRATION.md`
