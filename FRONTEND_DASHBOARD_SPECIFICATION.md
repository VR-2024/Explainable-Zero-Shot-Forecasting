# 🎨 FRONTEND DASHBOARD SPECIFICATION
## AI Adoption Forecasting Dashboard - Complete Frontend Requirements

---

## 📋 OVERVIEW

You are building a frontend dashboard that connects to an AI adoption forecasting backend API. This document provides everything you need to know about the backend, API endpoints, data structures, and what the frontend should display.

---

## 🌐 BACKEND API BASE URL

```
http://localhost:8000
```

**API Documentation (Swagger UI):**
```
http://localhost:8000/docs
```

---

## 🔌 API ENDPOINTS AVAILABLE

### **1. Health Check**
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2026-03-06T12:00:00",
  "version": "1.0.0"
}
```

**Use Case:** Check if backend is running

---

### **2. Run Complete Forecast Pipeline**
```http
POST /forecast
Content-Type: application/json
```

**Request Body:**
```json
{
  "keywords": ["artificial intelligence", "machine learning", "ChatGPT"],
  "start_date": "2020-01-01",
  "end_date": "2024-12-31",
  "horizons": [3, 6, 12],
  "use_cache": true
}
```

**Response:**
```json
{
  "status": "success",
  "execution_time": 17.5,
  "results": {
    "forecasts": {
      "artificial intelligence": {
        "horizon_3": [0.75, 0.78, 0.82],
        "horizon_6": [0.75, 0.78, 0.82, 0.85, 0.88, 0.90]
      }
    },
    "performance": {
      "ARIMA": 0.2358,
      "XGBoost": 0.2206,
      "Chronos_Base": 0.0158,
      "Chronos_ARIMA": 0.0178,
      "Chronos_XGBoost": 0.0192
    },
    "best_model": "Chronos_Base"
  }
}
```

**Use Case:** Main forecasting operation

---

### **3. Get Historical Data**
```http
GET /data/historical?keywords=artificial%20intelligence,machine%20learning&start_date=2020-01-01&end_date=2024-12-31
```

**Response:**
```json
{
  "data": {
    "dates": ["2020-01-01", "2020-02-01", ...],
    "series": {
      "artificial intelligence": [45, 52, 58, ...],
      "machine learning": [38, 42, 47, ...]
    }
  },
  "metadata": {
    "source": "google_trends",
    "total_points": 60
  }
}
```

**Use Case:** Display historical trends

---

### **4. Get Model Performance Comparison**
```http
GET /models/compare
```

**Response:**
```json
{
  "models": [
    {
      "name": "Chronos_Base",
      "mae": 0.0158,
      "rmse": 0.0234,
      "mape": 2.1,
      "r2": 0.95,
      "rank": 1
    },
    {
      "name": "Chronos_ARIMA",
      "mae": 0.0178,
      "rmse": 0.0256,
      "mape": 2.4,
      "r2": 0.93,
      "rank": 2
    },
    {
      "name": "ARIMA",
      "mae": 0.2358,
      "rmse": 0.3124,
      "mape": 18.5,
      "r2": 0.45,
      "rank": 5
    }
  ],
  "best_model": "Chronos_Base",
  "improvement_percentage": 93.3
}
```

**Use Case:** Show model comparison charts

---

### **5. Get XAI Explanations**
```http
GET /xai/explain?keyword=artificial%20intelligence&layer=all
```

**Response:**
```json
{
  "keyword": "artificial intelligence",
  "explanations": {
    "layer1_attention": {
      "description": "Attention heatmap showing which time periods the model focused on",
      "data": [[0.1, 0.2, 0.8, 0.9], [0.3, 0.4, 0.7, 0.6]],
      "timestamps": ["2024-09", "2024-10", "2024-11", "2024-12"]
    },
    "layer2_shap": {
      "description": "SHAP values showing feature importance",
      "features": ["trend", "seasonality", "recent_spike"],
      "values": [0.45, 0.25, 0.30]
    },
    "layer3_events": {
      "description": "Event attribution narrative",
      "narrative": "The forecast increase is primarily driven by ChatGPT release (Nov 2022) and subsequent AI adoption surge.",
      "events": [
        {
          "date": "2022-11-30",
          "event": "ChatGPT Release",
          "impact": 0.65
        }
      ]
    }
  }
}
```

**Use Case:** Display explainability visualizations

---

### **6. Get Available Keywords**
```http
GET /keywords/available
```

**Response:**
```json
{
  "categories": {
    "ai_general": ["artificial intelligence", "machine learning", "deep learning"],
    "ai_products": ["ChatGPT", "GPT-4", "Claude", "Gemini"],
    "ai_research": ["neural networks", "transformers", "reinforcement learning"],
    "ai_applications": ["computer vision", "natural language processing", "robotics"]
  },
  "recommended": ["artificial intelligence", "machine learning", "ChatGPT"]
}
```

**Use Case:** Populate keyword selection dropdown

---

### **7. Get Forecast for Single Keyword**
```http
POST /forecast/single
Content-Type: application/json
```

**Request Body:**
```json
{
  "keyword": "artificial intelligence",
  "horizon": 6,
  "model": "Chronos_Base"
}
```

**Response:**
```json
{
  "keyword": "artificial intelligence",
  "model": "Chronos_Base",
  "forecast": {
    "dates": ["2025-01-01", "2025-02-01", "2025-03-01", "2025-04-01", "2025-05-01", "2025-06-01"],
    "values": [0.75, 0.78, 0.82, 0.85, 0.88, 0.90],
    "confidence_intervals": {
      "lower_10": [0.70, 0.72, 0.75, 0.78, 0.80, 0.82],
      "upper_90": [0.80, 0.84, 0.89, 0.92, 0.96, 0.98]
    }
  },
  "metadata": {
    "mae": 0.0158,
    "confidence_level": 0.8
  }
}
```

**Use Case:** Quick single keyword forecast

---

### **8. Get Pipeline Status**
```http
GET /pipeline/status
```

**Response:**
```json
{
  "status": "idle",
  "last_run": "2026-03-06T12:00:00",
  "last_duration": 17.5,
  "stages_completed": 7,
  "total_stages": 7,
  "current_stage": null
}
```

**Use Case:** Show pipeline execution status

---

### **9. Get System Metrics**
```http
GET /system/metrics
```

**Response:**
```json
{
  "cpu_usage": 45.2,
  "memory_usage": 2048,
  "disk_usage": 15360,
  "active_models": 5,
  "cache_size": 256,
  "uptime_seconds": 3600
}
```

**Use Case:** System monitoring dashboard

---

### **10. Export Results**
```http
GET /export/results?format=csv
```

**Response:** CSV file download

**Formats Available:** `csv`, `json`, `excel`

**Use Case:** Download results button

---

## 🎨 FRONTEND PAGES/VIEWS TO BUILD

### **Page 1: Dashboard Home**

**Purpose:** Overview of system status and quick actions

**Components:**
1. **Header**
   - App title: "AI Adoption Forecasting Dashboard"
   - System status indicator (green/yellow/red)
   - Last update timestamp

2. **Quick Stats Cards** (4 cards in a row)
   - Total Forecasts Run
   - Best Model Performance (MAE)
   - Active Keywords
   - System Uptime

3. **Quick Actions Panel**
   - Button: "Run New Forecast"
   - Button: "View Historical Data"
   - Button: "Compare Models"
   - Button: "Export Results"

4. **Recent Activity Feed**
   - List of last 5 forecast runs with timestamps
   - Status (success/failed)
   - Execution time

**API Calls Needed:**
- `GET /health` (every 30 seconds)
- `GET /pipeline/status`
- `GET /system/metrics`

---

### **Page 2: Forecast Runner**

**Purpose:** Configure and run forecasts

**Components:**
1. **Configuration Form**
   - Multi-select dropdown: Keywords (from `GET /keywords/available`)
   - Date range picker: Start Date, End Date
   - Multi-select: Forecast Horizons (3, 6, 12 months)
   - Checkbox: Use Cache
   - Button: "Run Forecast"

2. **Progress Indicator**
   - Progress bar showing pipeline stages (1-7)
   - Current stage name
   - Estimated time remaining

3. **Results Display** (after completion)
   - Execution time
   - Success/failure status
   - Best model identified
   - Quick preview of forecasts

**API Calls Needed:**
- `GET /keywords/available` (on page load)
- `POST /forecast` (on button click)
- `GET /pipeline/status` (polling during execution)

---

### **Page 3: Historical Data Viewer**

**Purpose:** Visualize historical trends

**Components:**
1. **Filter Panel**
   - Keyword selector
   - Date range picker
   - Data source toggle (Google Trends / arXiv)

2. **Line Chart**
   - X-axis: Time (months)
   - Y-axis: Adoption metric (0-100)
   - Multiple lines for different keywords
   - Interactive tooltips on hover
   - Zoom/pan controls

3. **Data Table**
   - Sortable columns: Date, Keyword, Value
   - Export button (CSV/Excel)
   - Pagination

**API Calls Needed:**
- `GET /data/historical`
- `GET /export/results?format=csv`

**Chart Library Recommendation:** Chart.js, Recharts, or Plotly.js

---

### **Page 4: Model Comparison**

**Purpose:** Compare performance of different models

**Components:**
1. **Performance Metrics Table**
   - Columns: Model Name, MAE, RMSE, MAPE, R², Rank
   - Sortable by any column
   - Highlight best model in green

2. **Bar Chart: Model Performance**
   - X-axis: Model names
   - Y-axis: MAE (lower is better)
   - Color code: Green (best), Yellow (good), Red (poor)

3. **Improvement Card**
   - Large number: "93% Better"
   - Subtitle: "Chronos vs Traditional Methods"
   - Icon: Trophy or star

4. **Detailed Comparison**
   - Side-by-side comparison of top 2 models
   - Metrics breakdown
   - Use case recommendations

**API Calls Needed:**
- `GET /models/compare`

---

### **Page 5: Forecast Visualization**

**Purpose:** Display forecast results with confidence intervals

**Components:**
1. **Keyword Selector**
   - Dropdown to select keyword
   - Horizon selector (3, 6, 12 months)
   - Model selector (Chronos_Base, Chronos_ARIMA, etc.)

2. **Forecast Chart**
   - Historical data (solid line)
   - Forecast (dashed line)
   - Confidence interval (shaded area)
   - Vertical line separating historical/forecast
   - Legend

3. **Forecast Values Table**
   - Date, Predicted Value, Lower Bound, Upper Bound
   - Confidence level indicator

4. **Download Options**
   - Export chart as PNG
   - Export data as CSV

**API Calls Needed:**
- `GET /data/historical`
- `POST /forecast/single`

**Chart Type:** Line chart with confidence bands

---

### **Page 6: Explainability (XAI)**

**Purpose:** Show why the model made its predictions

**Components:**
1. **Keyword Selector**
   - Dropdown to select keyword

2. **Layer 1: Attention Heatmap**
   - Title: "What Time Periods Did the Model Focus On?"
   - Heatmap visualization
   - Color scale: Blue (low attention) to Red (high attention)
   - X-axis: Time periods
   - Y-axis: Attention heads

3. **Layer 2: SHAP Feature Importance**
   - Title: "Which Features Were Most Important?"
   - Horizontal bar chart
   - Features: Trend, Seasonality, Recent Events
   - Values: Importance scores (0-1)

4. **Layer 3: Event Attribution**
   - Title: "What Events Influenced the Forecast?"
   - Timeline visualization
   - Event markers with labels
   - Impact scores
   - Narrative text explanation

**API Calls Needed:**
- `GET /xai/explain?keyword=X&layer=all`

**Visualization Libraries:** D3.js for heatmap, Chart.js for bar chart

---

### **Page 7: System Monitoring**

**Purpose:** Monitor backend health and performance

**Components:**
1. **System Health Card**
   - Status: Healthy/Warning/Error
   - Uptime
   - Last health check

2. **Resource Usage Gauges** (4 gauges)
   - CPU Usage (%)
   - Memory Usage (MB)
   - Disk Usage (GB)
   - Cache Size (MB)

3. **Active Models List**
   - Model names
   - Status (loaded/unloaded)
   - Memory footprint

4. **Performance Metrics**
   - Average response time
   - Total requests served
   - Error rate

**API Calls Needed:**
- `GET /health` (every 10 seconds)
- `GET /system/metrics` (every 30 seconds)

**Visualization:** Gauge charts or progress circles

---

## 🎨 UI/UX DESIGN GUIDELINES

### **Color Scheme**

**Primary Colors:**
- Primary Blue: `#2563eb` (buttons, links)
- Success Green: `#10b981` (best model, success states)
- Warning Yellow: `#f59e0b` (warnings, medium performance)
- Error Red: `#ef4444` (errors, poor performance)
- Neutral Gray: `#6b7280` (text, borders)

**Background Colors:**
- Main Background: `#f9fafb` (light gray)
- Card Background: `#ffffff` (white)
- Dark Mode Background: `#1f2937` (optional)

**Chart Colors:**
- Line 1: `#3b82f6` (blue)
- Line 2: `#10b981` (green)
- Line 3: `#f59e0b` (orange)
- Line 4: `#8b5cf6` (purple)
- Confidence Interval: `rgba(59, 130, 246, 0.2)` (light blue transparent)

---

### **Typography**

**Font Family:**
- Primary: `Inter, system-ui, sans-serif`
- Monospace (for code/data): `'Fira Code', monospace`

**Font Sizes:**
- Page Title: `32px` (bold)
- Section Title: `24px` (semibold)
- Card Title: `18px` (semibold)
- Body Text: `14px` (regular)
- Small Text: `12px` (regular)

---

### **Layout Structure**

```
┌─────────────────────────────────────────────────────┐
│  Header (Logo, Navigation, User Menu)              │
├──────────┬──────────────────────────────────────────┤
│          │                                          │
│ Sidebar  │  Main Content Area                       │
│          │                                          │
│ - Home   │  [Page Content Here]                     │
│ - Run    │                                          │
│ - Data   │                                          │
│ - Models │                                          │
│ - XAI    │                                          │
│ - System │                                          │
│          │                                          │
└──────────┴──────────────────────────────────────────┘
```

**Sidebar Width:** 240px  
**Header Height:** 64px  
**Content Padding:** 24px  
**Card Border Radius:** 8px  
**Card Shadow:** `0 1px 3px rgba(0,0,0,0.1)`

---

### **Component Specifications**

#### **Button Styles**

**Primary Button:**
```css
background: #2563eb
color: white
padding: 10px 20px
border-radius: 6px
font-weight: 600
hover: background #1d4ed8
```

**Secondary Button:**
```css
background: white
color: #2563eb
border: 1px solid #2563eb
padding: 10px 20px
border-radius: 6px
hover: background #eff6ff
```

**Danger Button:**
```css
background: #ef4444
color: white
padding: 10px 20px
border-radius: 6px
hover: background #dc2626
```

---

#### **Card Component**

```css
background: white
border-radius: 8px
padding: 20px
box-shadow: 0 1px 3px rgba(0,0,0,0.1)
margin-bottom: 20px
```

**Card with Header:**
- Header background: `#f9fafb`
- Header padding: `16px 20px`
- Border bottom: `1px solid #e5e7eb`

---

#### **Input Fields**

```css
border: 1px solid #d1d5db
border-radius: 6px
padding: 10px 12px
font-size: 14px
focus: border-color #2563eb, outline 2px solid rgba(37,99,235,0.2)
```

---

#### **Status Indicators**

**Healthy:**
- Color: `#10b981` (green)
- Icon: ✓ checkmark
- Text: "Healthy"

**Warning:**
- Color: `#f59e0b` (yellow)
- Icon: ⚠ warning triangle
- Text: "Warning"

**Error:**
- Color: `#ef4444` (red)
- Icon: ✗ cross
- Text: "Error"

---

### **Responsive Breakpoints**

- Mobile: `< 640px`
- Tablet: `640px - 1024px`
- Desktop: `> 1024px`

**Mobile Adjustments:**
- Hide sidebar, use hamburger menu
- Stack cards vertically
- Reduce chart height
- Simplify tables (show fewer columns)

---

## 📊 DATA STRUCTURES & TYPES

### **Forecast Result Object**

```typescript
interface ForecastResult {
  status: "success" | "error";
  execution_time: number;
  results: {
    forecasts: {
      [keyword: string]: {
        [horizon: string]: number[];
      };
    };
    performance: {
      [modelName: string]: number;
    };
    best_model: string;
  };
  error?: string;
}
```

---

### **Historical Data Object**

```typescript
interface HistoricalData {
  data: {
    dates: string[];
    series: {
      [keyword: string]: number[];
    };
  };
  metadata: {
    source: "google_trends" | "arxiv";
    total_points: number;
  };
}
```

---

### **Model Performance Object**

```typescript
interface ModelPerformance {
  name: string;
  mae: number;
  rmse: number;
  mape: number;
  r2: number;
  rank: number;
}

interface ModelComparison {
  models: ModelPerformance[];
  best_model: string;
  improvement_percentage: number;
}
```

---

### **XAI Explanation Object**

```typescript
interface XAIExplanation {
  keyword: string;
  explanations: {
    layer1_attention: {
      description: string;
      data: number[][];
      timestamps: string[];
    };
    layer2_shap: {
      description: string;
      features: string[];
      values: number[];
    };
    layer3_events: {
      description: string;
      narrative: string;
      events: Array<{
        date: string;
        event: string;
        impact: number;
      }>;
    };
  };
}
```

---

### **System Metrics Object**

```typescript
interface SystemMetrics {
  cpu_usage: number;
  memory_usage: number;
  disk_usage: number;
  active_models: number;
  cache_size: number;
  uptime_seconds: number;
}
```

---

### **Pipeline Status Object**

```typescript
interface PipelineStatus {
  status: "idle" | "running" | "completed" | "error";
  last_run: string;
  last_duration: number;
  stages_completed: number;
  total_stages: number;
  current_stage: string | null;
}
```

---

## 🔄 USER WORKFLOWS

### **Workflow 1: Run a Quick Forecast**

1. User lands on Dashboard Home
2. Clicks "Run New Forecast" button
3. Navigates to Forecast Runner page
4. Selects keywords from dropdown (e.g., "artificial intelligence", "ChatGPT")
5. Selects date range (e.g., 2020-01-01 to 2024-12-31)
6. Selects horizons (e.g., 3, 6 months)
7. Clicks "Run Forecast" button
8. Progress bar shows pipeline stages (1/7, 2/7, etc.)
9. After completion, results display:
   - Execution time: 17.5 seconds
   - Best model: Chronos_Base
   - Performance: MAE 0.0158
10. User clicks "View Detailed Results" to see forecast chart

---

### **Workflow 2: Compare Model Performance**

1. User navigates to Model Comparison page
2. Page loads and displays performance table
3. User sees Chronos_Base is ranked #1 with MAE 0.0158
4. User sees ARIMA is ranked #5 with MAE 0.2358
5. Bar chart shows visual comparison
6. Improvement card shows "93% Better"
7. User clicks on Chronos_Base row to see detailed metrics
8. User exports comparison as CSV

---

### **Workflow 3: Understand Why Model Made Prediction**

1. User navigates to Explainability (XAI) page
2. Selects keyword "artificial intelligence" from dropdown
3. Layer 1 heatmap loads showing attention patterns
4. User sees model focused heavily on recent months (high red values)
5. Layer 2 bar chart shows "recent_spike" feature has 0.65 importance
6. Layer 3 timeline shows ChatGPT release event with 0.65 impact
7. User reads narrative: "Forecast driven by ChatGPT release..."
8. User understands the prediction is based on recent AI adoption surge

---

### **Workflow 4: Monitor System Health**

1. User navigates to System Monitoring page
2. Health card shows "Healthy" status in green
3. CPU gauge shows 45% usage
4. Memory gauge shows 2048 MB usage
5. Active models list shows 5 models loaded
6. User sees uptime is 1 hour
7. Page auto-refreshes every 30 seconds
8. If CPU goes above 80%, gauge turns yellow (warning)

---

## 🚀 TECHNICAL REQUIREMENTS

### **Frontend Framework Options**

**Recommended:**
- React.js with TypeScript
- Next.js (for SSR/SSG)
- Vue.js 3 with Composition API

**State Management:**
- React: Zustand or Redux Toolkit
- Vue: Pinia

---

### **Required Libraries**

**Charts & Visualization:**
```bash
npm install chart.js react-chartjs-2
npm install recharts
npm install plotly.js react-plotly.js
npm install d3
```

**HTTP Client:**
```bash
npm install axios
```

**UI Components:**
```bash
npm install @headlessui/react
npm install @heroicons/react
npm install tailwindcss
```

**Date Handling:**
```bash
npm install date-fns
npm install react-datepicker
```

**Tables:**
```bash
npm install @tanstack/react-table
```

**Notifications:**
```bash
npm install react-hot-toast
```

---

### **API Client Setup**

```typescript
// api/client.ts
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 seconds for long-running forecasts
  headers: {
    'Content-Type': 'application/json',
  },
});

// Health check
export const checkHealth = () => 
  apiClient.get('/health');

// Run forecast
export const runForecast = (params: ForecastParams) => 
  apiClient.post('/forecast', params);

// Get historical data
export const getHistoricalData = (keywords: string[], startDate: string, endDate: string) => 
  apiClient.get('/data/historical', {
    params: { keywords: keywords.join(','), start_date: startDate, end_date: endDate }
  });

// Get model comparison
export const getModelComparison = () => 
  apiClient.get('/models/compare');

// Get XAI explanation
export const getXAIExplanation = (keyword: string, layer: string = 'all') => 
  apiClient.get('/xai/explain', {
    params: { keyword, layer }
  });

// Get system metrics
export const getSystemMetrics = () => 
  apiClient.get('/system/metrics');

// Get pipeline status
export const getPipelineStatus = () => 
  apiClient.get('/pipeline/status');
```

---

### **Error Handling**

```typescript
// utils/errorHandler.ts
export const handleAPIError = (error: any) => {
  if (error.response) {
    // Server responded with error
    return {
      message: error.response.data.detail || 'Server error',
      status: error.response.status
    };
  } else if (error.request) {
    // No response received
    return {
      message: 'Cannot connect to server. Please check if backend is running.',
      status: 0
    };
  } else {
    // Other errors
    return {
      message: error.message || 'Unknown error',
      status: -1
    };
  }
};
```

---

### **Loading States**

**Show loading indicators for:**
- API calls (spinner or skeleton)
- Chart rendering (placeholder)
- Long-running forecasts (progress bar)

**Example:**
```typescript
const [isLoading, setIsLoading] = useState(false);
const [error, setError] = useState<string | null>(null);

const fetchData = async () => {
  setIsLoading(true);
  setError(null);
  try {
    const response = await apiClient.get('/data/historical');
    setData(response.data);
  } catch (err) {
    setError(handleAPIError(err).message);
  } finally {
    setIsLoading(false);
  }
};
```

---

## 📱 EXAMPLE COMPONENT CODE

### **Example 1: Dashboard Home Page**

```typescript
// pages/DashboardHome.tsx
import React, { useEffect, useState } from 'react';
import { checkHealth, getPipelineStatus, getSystemMetrics } from '../api/client';

export const DashboardHome = () => {
  const [health, setHealth] = useState<any>(null);
  const [status, setStatus] = useState<any>(null);
  const [metrics, setMetrics] = useState<any>(null);

  useEffect(() => {
    const fetchData = async () => {
      const [healthRes, statusRes, metricsRes] = await Promise.all([
        checkHealth(),
        getPipelineStatus(),
        getSystemMetrics()
      ]);
      setHealth(healthRes.data);
      setStatus(statusRes.data);
      setMetrics(metricsRes.data);
    };
    
    fetchData();
    const interval = setInterval(fetchData, 30000); // Refresh every 30s
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="p-6">
      <h1 className="text-3xl font-bold mb-6">AI Adoption Forecasting Dashboard</h1>
      
      {/* Quick Stats */}
      <div className="grid grid-cols-4 gap-4 mb-6">
        <StatCard title="System Status" value={health?.status} color="green" />
        <StatCard title="Last Run" value={status?.last_duration + 's'} color="blue" />
        <StatCard title="Active Models" value={metrics?.active_models} color="purple" />
        <StatCard title="CPU Usage" value={metrics?.cpu_usage + '%'} color="orange" />
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold mb-4">Quick Actions</h2>
        <div className="flex gap-4">
          <button className="btn-primary">Run New Forecast</button>
          <button className="btn-secondary">View Historical Data</button>
          <button className="btn-secondary">Compare Models</button>
        </div>
      </div>
    </div>
  );
};

const StatCard = ({ title, value, color }: any) => (
  <div className="bg-white rounded-lg shadow p-4">
    <p className="text-sm text-gray-600">{title}</p>
    <p className={`text-2xl font-bold text-${color}-600`}>{value}</p>
  </div>
);
```

---

### **Example 2: Forecast Chart Component**

```typescript
// components/ForecastChart.tsx
import React from 'react';
import { Line } from 'react-chartjs-2';
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from 'chart.js';

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend, Filler);

interface ForecastChartProps {
  historicalDates: string[];
  historicalValues: number[];
  forecastDates: string[];
  forecastValues: number[];
  lowerBound: number[];
  upperBound: number[];
}

export const ForecastChart: React.FC<ForecastChartProps> = ({
  historicalDates,
  historicalValues,
  forecastDates,
  forecastValues,
  lowerBound,
  upperBound
}) => {
  const data = {
    labels: [...historicalDates, ...forecastDates],
    datasets: [
      {
        label: 'Historical',
        data: [...historicalValues, ...Array(forecastDates.length).fill(null)],
        borderColor: '#3b82f6',
        backgroundColor: '#3b82f6',
        borderWidth: 2,
        pointRadius: 3,
      },
      {
        label: 'Forecast',
        data: [...Array(historicalDates.length).fill(null), ...forecastValues],
        borderColor: '#10b981',
        backgroundColor: '#10b981',
        borderWidth: 2,
        borderDash: [5, 5],
        pointRadius: 3,
      },
      {
        label: 'Confidence Interval',
        data: [...Array(historicalDates.length).fill(null), ...upperBound],
        borderColor: 'rgba(59, 130, 246, 0.2)',
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        fill: '+1',
        pointRadius: 0,
      },
      {
        label: 'Lower Bound',
        data: [...Array(historicalDates.length).fill(null), ...lowerBound],
        borderColor: 'rgba(59, 130, 246, 0.2)',
        backgroundColor: 'rgba(59, 130, 246, 0.2)',
        fill: false,
        pointRadius: 0,
      }
    ]
  };

  const options = {
    responsive: true,
    plugins: {
      legend: {
        position: 'top' as const,
      },
      title: {
        display: true,
        text: 'AI Adoption Forecast with Confidence Intervals'
      },
      tooltip: {
        mode: 'index' as const,
        intersect: false,
      }
    },
    scales: {
      y: {
        beginAtZero: true,
        title: {
          display: true,
          text: 'Adoption Index'
        }
      },
      x: {
        title: {
          display: true,
          text: 'Date'
        }
      }
    }
  };

  return <Line data={data} options={options} />;
};
```

---

### **Example 3: Model Comparison Table**

```typescript
// components/ModelComparisonTable.tsx
import React, { useEffect, useState } from 'react';
import { getModelComparison } from '../api/client';

export const ModelComparisonTable = () => {
  const [models, setModels] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await getModelComparison();
        setModels(response.data.models);
      } catch (error) {
        console.error('Error fetching models:', error);
      } finally {
        setLoading(false);
      }
    };
    fetchData();
  }, []);

  if (loading) return <div>Loading...</div>;

  return (
    <div className="bg-white rounded-lg shadow overflow-hidden">
      <table className="min-w-full divide-y divide-gray-200">
        <thead className="bg-gray-50">
          <tr>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Rank</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Model</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">MAE</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">RMSE</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">MAPE</th>
            <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">R²</th>
          </tr>
        </thead>
        <tbody className="bg-white divide-y divide-gray-200">
          {models.map((model) => (
            <tr key={model.name} className={model.rank === 1 ? 'bg-green-50' : ''}>
              <td className="px-6 py-4 whitespace-nowrap">
                {model.rank === 1 && <span className="text-2xl">🥇</span>}
                {model.rank === 2 && <span className="text-2xl">🥈</span>}
                {model.rank === 3 && <span className="text-2xl">🥉</span>}
                {model.rank > 3 && <span className="text-gray-500">{model.rank}</span>}
              </td>
              <td className="px-6 py-4 whitespace-nowrap font-medium">{model.name}</td>
              <td className="px-6 py-4 whitespace-nowrap">{model.mae.toFixed(4)}</td>
              <td className="px-6 py-4 whitespace-nowrap">{model.rmse.toFixed(4)}</td>
              <td className="px-6 py-4 whitespace-nowrap">{model.mape.toFixed(2)}%</td>
              <td className="px-6 py-4 whitespace-nowrap">{model.r2.toFixed(3)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
```

---

### **Example 4: Progress Bar for Pipeline**

```typescript
// components/PipelineProgress.tsx
import React, { useEffect, useState } from 'react';
import { getPipelineStatus } from '../api/client';

const STAGES = [
  'Data Ingestion',
  'Preprocessing',
  'Baseline Models',
  'Chronos Core',
  'Hybrid Correction',
  'XAI Pipeline',
  'Evaluation'
];

export const PipelineProgress = () => {
  const [status, setStatus] = useState<any>(null);

  useEffect(() => {
    const interval = setInterval(async () => {
      const response = await getPipelineStatus();
      setStatus(response.data);
      if (response.data.status === 'completed' || response.data.status === 'error') {
        clearInterval(interval);
      }
    }, 1000);
    return () => clearInterval(interval);
  }, []);

  if (!status) return null;

  const progress = (status.stages_completed / status.total_stages) * 100;

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold mb-4">Pipeline Progress</h3>
      
      {/* Progress Bar */}
      <div className="w-full bg-gray-200 rounded-full h-4 mb-4">
        <div 
          className="bg-blue-600 h-4 rounded-full transition-all duration-500"
          style={{ width: `${progress}%` }}
        />
      </div>

      {/* Stage Indicators */}
      <div className="space-y-2">
        {STAGES.map((stage, index) => (
          <div key={stage} className="flex items-center">
            <div className={`w-6 h-6 rounded-full flex items-center justify-center mr-3 ${
              index < status.stages_completed ? 'bg-green-500' :
              index === status.stages_completed ? 'bg-blue-500 animate-pulse' :
              'bg-gray-300'
            }`}>
              {index < status.stages_completed && <span className="text-white text-sm">✓</span>}
            </div>
            <span className={index <= status.stages_completed ? 'font-medium' : 'text-gray-500'}>
              {stage}
            </span>
          </div>
        ))}
      </div>

      {/* Status */}
      <div className="mt-4 text-sm text-gray-600">
        Status: <span className="font-medium">{status.status}</span>
        {status.current_stage && ` - ${status.current_stage}`}
      </div>
    </div>
  );
};
```

---

## 🎯 PRIORITY FEATURES

### **Must Have (MVP)**

1. ✅ Dashboard Home with system status
2. ✅ Forecast Runner with configuration form
3. ✅ Historical Data Viewer with line chart
4. ✅ Model Comparison table and chart
5. ✅ Basic error handling and loading states
6. ✅ Responsive layout (mobile + desktop)

### **Should Have (Phase 2)**

1. ✅ Forecast Visualization with confidence intervals
2. ✅ XAI Explainability page (all 3 layers)
3. ✅ System Monitoring dashboard
4. ✅ Export functionality (CSV, JSON)
5. ✅ Real-time progress tracking
6. ✅ Dark mode toggle

### **Nice to Have (Phase 3)**

1. ⭕ User authentication
2. ⭕ Saved forecast configurations
3. ⭕ Email notifications on completion
4. ⭕ Advanced filtering and search
5. ⭕ Custom date range presets
6. ⭕ Comparison of multiple forecasts

---

## 🔧 BACKEND SETUP INSTRUCTIONS

### **Start the Backend API**

```bash
# Navigate to project directory
cd /path/to/project

# Install dependencies (if not already done)
pip install -r requirements.txt

# Start the API server
python -m src.api.server

# Or use uvicorn directly
uvicorn src.api.server:app --reload --host 0.0.0.0 --port 8000
```

**Backend will be available at:**
- API: `http://localhost:8000`
- Swagger Docs: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

### **Test Backend is Running**

```bash
# Test health endpoint
curl http://localhost:8000/health

# Expected response:
# {"status":"healthy","timestamp":"2026-03-06T12:00:00","version":"1.0.0"}
```

---

### **Enable CORS (if needed)**

If your frontend runs on a different port (e.g., `localhost:3000`), the backend already has CORS enabled for all origins. If you need to restrict it:

```python
# In src/api/server.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Your frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## 📝 TESTING CHECKLIST

### **API Testing**

- [ ] Health check returns 200 OK
- [ ] Forecast endpoint accepts POST with valid params
- [ ] Historical data endpoint returns data
- [ ] Model comparison endpoint returns all models
- [ ] XAI endpoint returns explanations
- [ ] System metrics endpoint returns current stats
- [ ] Pipeline status endpoint returns status
- [ ] Export endpoint downloads file
- [ ] Error responses have proper status codes
- [ ] CORS headers are present

### **Frontend Testing**

- [ ] Dashboard loads without errors
- [ ] All pages are accessible via navigation
- [ ] Forms validate input correctly
- [ ] Charts render with data
- [ ] Loading states show during API calls
- [ ] Error messages display on failures
- [ ] Buttons trigger correct actions
- [ ] Tables sort correctly
- [ ] Export buttons download files
- [ ] Responsive design works on mobile

### **Integration Testing**

- [ ] Run forecast from UI completes successfully
- [ ] Results display correctly after forecast
- [ ] Historical data chart updates with new data
- [ ] Model comparison updates after new forecast
- [ ] XAI explanations load for selected keyword
- [ ] System metrics update in real-time
- [ ] Pipeline progress shows during execution
- [ ] Multiple concurrent requests handled

---

## 🚨 COMMON ISSUES & SOLUTIONS

### **Issue 1: Cannot connect to backend**

**Error:** `Network Error` or `ERR_CONNECTION_REFUSED`

**Solution:**
1. Check backend is running: `curl http://localhost:8000/health`
2. Verify port 8000 is not blocked by firewall
3. Check API_BASE_URL in frontend matches backend URL

---

### **Issue 2: CORS errors**

**Error:** `Access-Control-Allow-Origin` error in browser console

**Solution:**
1. Verify CORS middleware is enabled in backend
2. Check `allow_origins` includes your frontend URL
3. Restart backend after CORS changes

---

### **Issue 3: Forecast takes too long**

**Error:** Request timeout after 60 seconds

**Solution:**
1. Increase axios timeout: `timeout: 120000` (2 minutes)
2. Use smaller date ranges for testing
3. Enable caching: `use_cache: true`
4. Use smaller Chronos model (T5-Small instead of T5-Large)

---

### **Issue 4: Charts not rendering**

**Error:** Blank chart area or console errors

**Solution:**
1. Verify Chart.js is installed: `npm install chart.js react-chartjs-2`
2. Check data format matches chart expectations
3. Ensure chart container has height: `<div style={{ height: '400px' }}>`
4. Register Chart.js components before use

---

### **Issue 5: Data not updating**

**Error:** Stale data displayed

**Solution:**
1. Check API response in browser DevTools Network tab
2. Verify state is updating: `console.log(data)`
3. Add key prop to force re-render: `<Chart key={Date.now()} />`
4. Clear browser cache

---

## 📚 ADDITIONAL RESOURCES

### **Documentation Links**

- **Chart.js:** https://www.chartjs.org/docs/latest/
- **React Query:** https://tanstack.com/query/latest
- **Tailwind CSS:** https://tailwindcss.com/docs
- **Axios:** https://axios-http.com/docs/intro
- **TypeScript:** https://www.typescriptlang.org/docs/

### **Example Dashboards for Inspiration**

- Vercel Analytics Dashboard
- Grafana Dashboards
- Datadog Monitoring
- Google Analytics 4

### **Color Palette Tools**

- Coolors: https://coolors.co/
- Tailwind Color Generator: https://uicolors.app/create

---

## 🎉 SUMMARY

You now have everything needed to build the frontend dashboard:

✅ **12 API endpoints** with request/response examples  
✅ **7 page specifications** with detailed components  
✅ **Complete UI/UX guidelines** with colors and typography  
✅ **TypeScript interfaces** for all data structures  
✅ **4 example components** with working code  
✅ **User workflows** showing how features connect  
✅ **Testing checklist** to verify functionality  
✅ **Troubleshooting guide** for common issues  

**Next Steps:**

1. Start backend: `python -m src.api.server`
2. Create frontend project: `npx create-react-app dashboard --template typescript`
3. Install dependencies: `npm install axios chart.js react-chartjs-2 tailwindcss`
4. Copy API client code from this spec
5. Build pages one by one (start with Dashboard Home)
6. Test each page with real API calls
7. Deploy when ready

**Good luck building your dashboard! 🚀**

---

## 📞 QUICK REFERENCE CARD

```
┌─────────────────────────────────────────────────────┐
│  AI ADOPTION FORECASTING DASHBOARD - QUICK REF     │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Backend API:  http://localhost:8000                │
│  API Docs:     http://localhost:8000/docs           │
│                                                     │
│  Key Endpoints:                                     │
│  • POST /forecast          - Run forecast           │
│  • GET  /data/historical   - Get historical data    │
│  • GET  /models/compare    - Compare models         │
│  • GET  /xai/explain       - Get explanations       │
│  • GET  /system/metrics    - System health          │
│                                                     │
│  Pages to Build:                                    │
│  1. Dashboard Home         - Overview & stats       │
│  2. Forecast Runner        - Run new forecasts      │
│  3. Historical Data        - View trends            │
│  4. Model Comparison       - Compare performance    │
│  5. Forecast Viz           - Charts with CI         │
│  6. XAI Explainability     - 3-layer explanations   │
│  7. System Monitoring      - Health & metrics       │
│                                                     │
│  Tech Stack:                                        │
│  • React + TypeScript                               │
│  • Axios (API calls)                                │
│  • Chart.js (charts)                                │
│  • Tailwind CSS (styling)                           │
│                                                     │
│  Colors:                                            │
│  • Primary:  #2563eb (blue)                         │
│  • Success:  #10b981 (green)                        │
│  • Warning:  #f59e0b (yellow)                       │
│  • Error:    #ef4444 (red)                          │
│                                                     │
└─────────────────────────────────────────────────────┘
```

---

**END OF SPECIFICATION**

*Last Updated: March 6, 2026*  
*Version: 1.0.0*  
*Project: AI Adoption Forecasting Dashboard*
