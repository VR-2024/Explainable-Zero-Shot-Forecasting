# 🎨 AI Adoption Forecasting Dashboard - Frontend

React + TypeScript dashboard for visualizing AI adoption forecasts with explainable AI insights.

## 🚀 Quick Start

```bash
# Install dependencies
pnpm install

# Start development server
pnpm dev

# Open browser
# http://localhost:5000
```

## 📋 Prerequisites

- Node.js 18+ 
- pnpm (or npm)
- Backend API running on http://localhost:8000

## 🔧 Configuration

Create or edit `.env` file:

```env
# Backend API URL
VITE_API_BASE_URL=http://localhost:8000

# Use mock data (true) or real API (false)
VITE_USE_MOCK_DATA=false
```

## 📦 Available Scripts

```bash
# Development
pnpm dev              # Start dev server with HMR
pnpm build            # Build for production
pnpm preview          # Preview production build

# Code Quality
pnpm eslint           # Run ESLint
pnpm prettier         # Format code with Prettier

# Serve
pnpm serve:dist       # Serve production build
```

## 🏗️ Project Structure

```
frontend/
├── src/
│   ├── components/          # React components
│   │   ├── dashboard/       # Dashboard pages
│   │   ├── layout/          # Layout components
│   │   ├── ui/              # Reusable UI components
│   │   └── xai/             # XAI visualization components
│   ├── services/
│   │   └── api.ts           # Backend API integration
│   ├── store/
│   │   └── useDashboardStore.ts  # Zustand state management
│   ├── types/
│   │   └── index.ts         # TypeScript types
│   ├── data/
│   │   └── mockData.ts      # Mock data for development
│   ├── lib/
│   │   └── utils.ts         # Utility functions
│   ├── App.tsx              # Main app component
│   ├── main.tsx             # Entry point
│   └── index.css            # Global styles
├── .env                     # Environment variables
├── package.json
├── vite.config.ts           # Vite configuration
└── tsconfig.json            # TypeScript configuration
```

## 🎨 Features

### Core Features
- ✅ Real-time forecast visualization
- ✅ Interactive charts with Plotly.js
- ✅ Model performance comparison
- ✅ Historical data viewer
- ✅ Forecast runner with progress tracking
- ✅ Dark/Light theme toggle

### XAI Features
- ✅ Attention heatmap visualization
- ✅ SHAP feature importance
- ✅ Event attribution narrative
- ✅ 3-layer explainability

### System Features
- ✅ Backend health monitoring
- ✅ Error handling with fallback
- ✅ Loading states
- ✅ Responsive design

## 🔌 API Integration

The frontend connects to the Python FastAPI backend:

```typescript
// Example API call
import { fetchForecastData } from './services/api';

const data = await fetchForecastData('ChatGPT', 'Trends', 6);
```

### API Endpoints Used

- `GET /health` - Backend health check
- `POST /forecast` - Run forecast pipeline
- `GET /forecast/{job_id}/status` - Get job status
- `GET /forecast/{job_id}/results` - Get forecast results

## 🎯 Development Mode

### With Backend (Recommended)

```bash
# Terminal 1: Start backend
cd ..
python api_server.py

# Terminal 2: Start frontend
cd frontend
pnpm dev
```

### Without Backend (Mock Data)

```bash
# Edit .env
VITE_USE_MOCK_DATA=true

# Start frontend
pnpm dev
```

## 🏭 Production Build

```bash
# Build
pnpm build

# Preview
pnpm preview

# Or serve with static server
pnpm serve:dist
```

Output will be in `dist/` directory.

## 🎨 Styling

- **Framework:** Tailwind CSS 4.x
- **Components:** Custom components with Framer Motion
- **Icons:** Lucide React
- **Charts:** Plotly.js

## 📊 State Management

Uses Zustand for global state:

```typescript
import { useDashboardStore } from './store/useDashboardStore';

const { keyword, horizon, fetchForecast } = useDashboardStore();
```

## 🐛 Troubleshooting

### Port Already in Use

```bash
# Change port in vite.config.ts
server: {
  port: 5001  // Change from 5000
}
```

### Backend Connection Failed

1. Check backend is running: `curl http://localhost:8000/health`
2. Check `.env` has correct `VITE_API_BASE_URL`
3. Check browser console for CORS errors

### Build Errors

```bash
# Clear cache and reinstall
rm -rf node_modules pnpm-lock.yaml
pnpm install
```

## 📦 Dependencies

### Core
- React 19.2
- TypeScript 5.8
- Vite 7.2 (Rolldown)

### UI
- Tailwind CSS 4.1
- Framer Motion 12.35
- Lucide React 0.562

### Data & Charts
- Plotly.js 3.4
- Axios 1.12
- Zustand 5.0

### Utilities
- date-fns 4.1
- clsx 2.1
- zod 4.3

## 🚀 Deployment

### Option 1: Static Hosting

```bash
pnpm build
# Upload dist/ to Netlify, Vercel, etc.
```

### Option 2: Docker

```bash
docker build -t ai-forecast-frontend .
docker run -p 5000:5000 ai-forecast-frontend
```

### Option 3: Serve from Backend

Build frontend and serve from FastAPI:

```bash
pnpm build
# Backend serves from dist/
```

## 📞 Support

- **Backend API Docs:** http://localhost:8000/docs
- **Connection Guide:** `../FRONTEND_BACKEND_CONNECTION_GUIDE.md`
- **Full Spec:** `../FRONTEND_DASHBOARD_SPECIFICATION.md`

## 📝 License

Part of AI Adoption Forecasting Pipeline project.
