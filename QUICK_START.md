# 🚀 QUICK START GUIDE

## ✅ Prerequisites Installed

- ✅ Python installed
- ✅ Node.js and npm installed
- ✅ Frontend dependencies installed
- ✅ Logs directory created

---

## 🎯 Start Everything (Choose One Method)

### Method 1: PowerShell Script (Recommended)

```powershell
# In PowerShell, run:
.\start-dev.ps1
```

### Method 2: Batch File

```cmd
# In Command Prompt or double-click the file:
start-dev.bat
```

### Method 3: Manual (Two Terminals)

**Terminal 1 - Backend:**
```bash
python api_server.py
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

---

## 🌐 Access Your Dashboard

Once both servers are running:

- **Dashboard:** http://localhost:5000
- **Backend API:** http://localhost:8000
- **API Docs:** http://localhost:8000/docs

---

## 🧪 Quick Test

1. Open http://localhost:5000
2. Go to "Run Forecast" tab
3. Select "ChatGPT" keyword
4. Select "6 months" horizon
5. Click "Run Forecast"
6. Wait ~17 seconds
7. See results!

---

## 🐛 Troubleshooting

### Backend Error: "logs directory not found"

**Fixed!** The logs directory has been created.

### Frontend Error: "pnpm not found"

**Fixed!** Using npm instead. Dependencies already installed.

### PowerShell Error: "script not recognized"

**Solution:**
```powershell
# Use .\ prefix:
.\start-dev.ps1

# Or run directly:
powershell -ExecutionPolicy Bypass -File start-dev.ps1
```

### Port Already in Use

**Backend (8000):**
```bash
# Find process
netstat -ano | findstr :8000
# Kill it
taskkill /PID <PID> /F
```

**Frontend (5000):**
```bash
# Find process
netstat -ano | findstr :5000
# Kill it
taskkill /PID <PID> /F
```

---

## 📊 What to Expect

### Backend Startup

```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Frontend Startup

```
VITE v7.2.5  ready in 1234 ms

➜  Local:   http://localhost:5000/
➜  Network: http://192.168.1.x:5000/
```

### Browser Console

```
[Store] Backend is available
[API] POST /forecast
[API] Response: 200 {...}
```

---

## 🎨 Dashboard Features

Once running, you can:

- ✅ Run forecasts for any AI keyword
- ✅ View forecast charts with confidence intervals
- ✅ Compare model performance (Chronos vs ARIMA vs XGBoost)
- ✅ See XAI explanations (attention, SHAP, events)
- ✅ Monitor system performance
- ✅ View historical data
- ✅ Export results

---

## 📝 Quick Commands Reference

```bash
# Start backend only
python api_server.py

# Start frontend only
cd frontend
npm run dev

# Check backend health
curl http://localhost:8000/health

# Build frontend for production
cd frontend
npm run build

# Run tests
python test_simple.py
python demo_complete_pipeline.py
```

---

## 🎯 Next Steps

1. ✅ Start servers (use one of the methods above)
2. ✅ Open http://localhost:5000
3. ✅ Run a test forecast
4. ✅ Explore the dashboard
5. ✅ Read SETUP_COMPLETE.md for more details

---

## 📞 Need Help?

- **Full Setup Guide:** SETUP_COMPLETE.md
- **Connection Guide:** FRONTEND_BACKEND_CONNECTION_GUIDE.md
- **Frontend Docs:** frontend/README.md
- **API Docs:** http://localhost:8000/docs (when backend is running)

---

**Ready to go! Pick a start method above and launch your dashboard! 🚀**
