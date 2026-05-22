# 🔗 FRONTEND-BACKEND CONNECTION GUIDE

## ✅ Setup Complete!

Your frontend has been successfully unzipped and connected to your Python backend API.

---

## 📁 Project Structure

```
Your Project/
├── frontend/                    # React + TypeScript Dashboard
│   ├── src/
│   │   ├── services/
│   │   │   └── api.ts          # ✅ NEW: Backend API integration
│   │   ├── store/
│   │   │   └── useDashboardStore.ts  # ✅ UPDATED: Uses real API
│   │   ├── components/         # UI components
│   │   ├── data/
│   │   │   └── mockData.ts     # Fallback mock data
│   │   └── App.tsx             # ✅ UPDATED: Backend health check
│   ├── .env                    # ✅ NEW: Environment configuration
│   ├── package.json
│   └── vite.config.ts
│
├── src/                        # Python Backend
│   ├── api/
│   ├── models/
│   ├── data/
│   └── pipeline.py
│
├── api_server.py               # FastAPI Backend Server
└── requirements.txt
```

---

## 🚀 How to Run

### Step 1: Start the Backend API

```bash
# Make sure you're in the project root directory
cd E:\EDI 2

# Install Python dependencies (if not already done)
pip install -r requirements.txt

# Start the FastAPI backend server
python api_server.py

# Or use uvicorn directly
uvicorn api_server:app --reload --host 0.0.0.0 --port 8000
```

**Backend will be available at:**
- API: http://localhost:8000
- Swagger Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

**Expected Output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

---

### Step 2: Start the Frontend Dashboard

Open a **new terminal** (keep backend running):

```bash
# Navigate to frontend directory
cd frontend

# Install dependencies (first time only)
pnpm install
# Or if you don't have pnpm:
npm install -g pnpm
pnpm install

# Start the development server
pnpm dev

# Or use npm:
npm run dev
```

**Frontend will be available at:**
- Dashboard: http://localhost:5000

**Expected Output:**
```
VITE v7.2.5  ready in 1234 ms

➜  Local:   http://localhost:5000/
➜  Network: http://192.168.1.x:5000/
```

---

## 🔧 Configuration

### Environment Variables

The frontend uses environment variables to configure the API connection:

**File: `frontend/.env`**

```env
# Backend API Base URL
VITE_API_BASE_URL=http://localhost:8000

# Mock Data Mode
# Set to 'false' to use live API, 'true' for mock data
VITE_USE_MOCK_DATA=false
```

**Configuration Options:**

| Variable | Default | Description |
|----------|---------|-------------|
| `VITE_API_BASE_URL` | `http://localhost:8000` | Backend API URL |
| `VITE_USE_MOCK_DATA` | `false` | Use mock data instead of API |

---

## 🔄 How It Works

### 1. Frontend Makes API Call

```typescript
// User selects keyword "ChatGPT", horizon 6 months
const data = await fetchForecastData('ChatGPT', 'Trends', 6);
```

### 2. API Service Sends Request

```typescript
// POST http://localhost:8000/forecast
{
  "keywords": ["ChatGPT"],
  "horizons": [6],
  "start_date": "2020-01-01",
  "end_date": "2026-03-06"
}
```

### 3. Backend Processes Request

```python
# api_server.py receives request
# Runs 7-stage pipeline:
# 1. Data Ingestion (Google Trends + arXiv)
# 2. Preprocessing
# 3. Baseline Models (ARIMA, XGBoost)
# 4. Chronos Core
# 5. Hybrid Correction
# 6. XAI Pipeline
# 7. Evaluation
```

### 4. Backend Returns Results

```json
{
  "job_id": "abc123",
  "status": "completed",
  "results": {
    "stage7": {
      "best_model": "Chronos_Base",
      "performance_summary": {
        "Chronos_Base": 0.0158,
        "ARIMA": 0.2358
      }
    }
  }
}
```

### 5. Frontend Displays Results

- Forecast chart with confidence intervals
- Model comparison table
- XAI explanations
- Performance metrics

---

## 🧪 Testing the Connection

### Test 1: Backend Health Check

```bash
# In terminal
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-03-06T12:00:00",
  "version": "1.0.0"
}
```

### Test 2: Frontend API Call

1. Open browser: http://localhost:5000
2. Open browser console (F12)
3. Look for logs:
   ```
   [Store] Backend is available
   [API] POST /forecast
   [API] Response: 200 {...}
   ```

### Test 3: Run Forecast

1. Go to "Run Forecast" tab
2. Select keyword: "ChatGPT"
3. Select horizon: 6 months
4. Click "Run Forecast"
5. Watch progress bar
6. See results in ~17 seconds

---

## 🐛 Troubleshooting

### Issue 1: Frontend Can't Connect to Backend

**Error:** `Network Error` or `ERR_CONNECTION_REFUSED`

**Solution:**
1. Check backend is running:
   ```bash
   curl http://localhost:8000/health
   ```
2. Check port 8000 is not blocked by firewall
3. Verify `VITE_API_BASE_URL` in `frontend/.env`

---

### Issue 2: CORS Errors

**Error:** `Access-Control-Allow-Origin` error in browser console

**Solution:**
Backend already has CORS enabled for all origins. If you need to restrict:

```python
# In api_server.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### Issue 3: Frontend Shows Mock Data

**Symptoms:** Data changes instantly, no API calls in console

**Solution:**
1. Check `frontend/.env`:
   ```env
   VITE_USE_MOCK_DATA=false
   ```
2. Restart frontend:
   ```bash
   # Stop with Ctrl+C
   pnpm dev
   ```
3. Check backend is running

---

### Issue 4: Forecast Takes Too Long

**Error:** Request timeout after 2 minutes

**Solution:**
1. Use smaller date range for testing
2. Reduce horizons: `[3]` instead of `[3, 6, 12]`
3. Use T5-Small model (already configured)
4. Check `src/config.py`:
   ```python
   chronos_model: str = "amazon/chronos-t5-small"
   device: str = "cpu"
   ```

---

### Issue 5: Port Already in Use

**Error:** `Port 8000 is already in use`

**Solution:**
```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Or use different port
uvicorn api_server:app --port 8001
# Update frontend/.env: VITE_API_BASE_URL=http://localhost:8001
```

---

## 📊 API Endpoints Used by Frontend

### 1. Health Check
```http
GET /health
```
**Used by:** App startup to check backend availability

### 2. Run Forecast
```http
POST /forecast
Body: {
  "keywords": ["ChatGPT"],
  "horizons": [6],
  "start_date": "2020-01-01",
  "end_date": "2026-03-06"
}
```
**Used by:** Forecast Runner component

### 3. Get Job Status
```http
GET /forecast/{job_id}/status
```
**Used by:** Progress bar polling

### 4. Get Results
```http
GET /forecast/{job_id}/results
```
**Used by:** Display forecast data

---

## 🎨 Frontend Features

### Connected Features ✅

1. **Forecast Runner** - Runs real forecasts via API
2. **Progress Tracking** - Shows pipeline stages
3. **Results Display** - Shows actual forecast data
4. **Error Handling** - Falls back to mock data on error
5. **Backend Status** - Shows connection status

### Mock Data Features (Temporary)

These still use mock data (will be connected in Phase 2):

1. **XAI Heatmap** - Attention visualization
2. **SHAP Analysis** - Feature importance
3. **Event Attribution** - Event narratives
4. **System Monitoring** - Resource usage

---

## 🔄 Development Workflow

### Making Changes

**Backend Changes:**
1. Edit Python files in `src/`
2. Backend auto-reloads (if using `--reload`)
3. Test with: `curl http://localhost:8000/health`

**Frontend Changes:**
1. Edit TypeScript files in `frontend/src/`
2. Frontend auto-reloads (Vite HMR)
3. Check browser console for errors

### Adding New API Endpoints

**Backend (api_server.py):**
```python
@app.get("/new-endpoint")
async def new_endpoint():
    return {"data": "value"}
```

**Frontend (frontend/src/services/api.ts):**
```typescript
export const callNewEndpoint = async () => {
  const response = await apiClient.get('/new-endpoint');
  return response.data;
};
```

**Frontend (frontend/src/store/useDashboardStore.ts):**
```typescript
// Use in store
const data = await callNewEndpoint();
```

---

## 📦 Deployment

### Development Mode (Current)

- Backend: `python api_server.py`
- Frontend: `pnpm dev`
- Separate processes, hot reload enabled

### Production Mode

**Option 1: Docker Compose**
```bash
docker-compose up -d
```

**Option 2: Manual Build**
```bash
# Build frontend
cd frontend
pnpm build
pnpm preview

# Run backend
cd ..
python api_server.py
```

**Option 3: Serve Frontend from Backend**
```python
# In api_server.py
from fastapi.staticfiles import StaticFiles

app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="static")
```

---

## 🎯 Quick Start Checklist

- [ ] Backend running on http://localhost:8000
- [ ] Frontend running on http://localhost:5000
- [ ] `frontend/.env` configured with `VITE_USE_MOCK_DATA=false`
- [ ] Browser console shows `[Store] Backend is available`
- [ ] Can run forecast and see results
- [ ] No CORS errors in console
- [ ] Progress bar shows pipeline stages

---

## 📞 Quick Reference

### Start Everything

```bash
# Terminal 1: Backend
python api_server.py

# Terminal 2: Frontend
cd frontend
pnpm dev
```

### Stop Everything

```bash
# Press Ctrl+C in both terminals
```

### Check Status

```bash
# Backend
curl http://localhost:8000/health

# Frontend
# Open http://localhost:5000 in browser
```

### View Logs

```bash
# Backend logs
tail -f logs/api.log

# Frontend logs
# Check browser console (F12)
```

---

## 🎉 Success Indicators

You'll know everything is working when:

1. ✅ Backend shows: `Uvicorn running on http://0.0.0.0:8000`
2. ✅ Frontend shows: `Local: http://localhost:5000/`
3. ✅ Browser console shows: `[Store] Backend is available`
4. ✅ Dashboard loads without errors
5. ✅ Can run forecast and see real results
6. ✅ Progress bar shows pipeline stages
7. ✅ Results display in ~17 seconds

---

## 📚 Additional Resources

- **Backend API Docs:** http://localhost:8000/docs
- **Frontend Spec:** `FRONTEND_DASHBOARD_SPECIFICATION.md`
- **Backend Spec:** `DASHBOARD_BACKEND_SPEC.md`
- **Deployment Guide:** `DEPLOYMENT_GUIDE.md`

---

**Your frontend and backend are now fully connected! 🚀**

Start both servers and visit http://localhost:5000 to see your AI adoption forecasting dashboard in action.
