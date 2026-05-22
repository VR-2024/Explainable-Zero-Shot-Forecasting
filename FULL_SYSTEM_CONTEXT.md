# Full System Context Blueprint

## 1. Project Overview

### Project Name
Explainable Zero-Shot AI Adoption Forecasting Platform (repository root at `e:\EDI 2`).

### What Problem It Solves
The system forecasts AI technology adoption trends (for keywords like ChatGPT, LLM, etc.) using a multi-stage pipeline that combines:
- Multi-source data ingestion (Google Trends, arXiv, GitHub, funding, jobs),
- Statistical and ML forecasting baselines,
- Foundation-model forecasting via Amazon Chronos,
- Hybrid residual correction,
- Explainability artifacts (attention, SHAP, event attribution),
- Dashboard and API access for operational use.

### Real-World Use Case
Organizations (product teams, strategy teams, R&D, analysts) can estimate short/medium-term AI trend momentum and explain forecast drivers for planning, investment, and communication.

### Target Users
- Data science and ML teams,
- Product strategy teams,
- Forecast consumers (executives, analysts),
- Developers integrating forecasts into dashboards/APIs.

### Application Type
Hybrid multi-runtime application:
- Python ML pipeline + FastAPI services,
- React + TypeScript frontend dashboard,
- Node.js (Hono) backend proxy/auth scaffold,
- Supporting scripts for testing, validation, and operations.

---

## 2. High-Level Architecture

### System Design
Client-server + offline pipeline hybrid:
- **Frontend (`frontend`)**: UI, visualization, user controls, report generation, agent chat UX.
- **Primary forecast API (`api_server.py`)**: asynchronous job orchestration around forecasting pipeline.
- **Pipeline core (`src`)**: 7-stage ML forecasting workflow.
- **Secondary backend (`backend`)**: Hono service used primarily as NIM proxy; auth stack exists but mostly inactive by routing.

### Component Interaction Overview
```text
User -> React Dashboard
     -> API calls to FastAPI (http://localhost:8000)
     -> /forecast job created
     -> background run of AIAdoptionForecaster (7 stages)
     -> artifacts written to results/{job_id}/...
     -> status/results polled by frontend
     -> charts/XAI/report rendered to user

User -> Agent UI
     -> either backend /agent/* (if available) OR local/NIM fallback
     -> response shown in chat components
```

### Simple Explanation
The frontend asks the FastAPI backend to run a forecast. The backend starts a background job that executes a full machine learning pipeline and saves outputs to disk. The frontend polls job status, fetches results, transforms them for visualization, and renders charts, metrics, and explainability.

---

## 3. Tech Stack (Detailed)

### Languages
- Python 3.x (forecasting pipeline and APIs),
- TypeScript (frontend + Node backend),
- JavaScript runtime via Node.js,
- SQL (via Prisma/PostgreSQL schema).

### Frontend Frameworks and Libraries
From `frontend/package.json`:
- `react`, `react-dom`: component UI.
- `vite` (`rolldown-vite` alias): dev/build tooling.
- `typescript`: static typing.
- `zustand`: global dashboard state.
- `axios`: API client.
- `framer-motion`: animations/transitions.
- `plotly.js-dist-min`, `react-plotly.js`: forecast/XAI chart rendering.
- `tailwindcss`, `@tailwindcss/vite`: styling.
- `docx`, `jspdf`, `file-saver`: report export.
- `@ai-sdk/react`, `ai`: AI client integration utilities.

### Backend (Node) Frameworks and Libraries
From `backend/package.json`:
- `hono`, `@hono/node-server`: HTTP server.
- `@hono/zod-validator`: request validation helper (where used).
- `@prisma/client`, `prisma`: DB ORM and schema tooling.
- `jsonwebtoken`, `bcrypt`: auth and hashing.
- `dotenv`, `cross-env`, `tsx`: runtime and dev orchestration.

### Python ML/API Stack
From `requirements.txt`:
- ML/time-series: `torch`, `transformers`, `chronos-forecasting`, `statsmodels`, `pmdarima`, `prophet`, `xgboost`, `scikit-learn`.
- Data processing: `pandas`, `numpy`, `scipy`.
- Ingestion: `pytrends`, `arxiv`.
- Explainability: `shap`, `lime`.
- Serving/API: `fastapi`, `uvicorn`, `pydantic`, `redis`.
- Visualization: `matplotlib`, `seaborn`, `plotly`, `dash`.

### Dev Tools / Build / Package Managers
- `npm/pnpm` for frontend and backend JS dependencies.
- `pip` for Python dependencies.
- Prisma CLI for migrations/generate.
- Vite and TS compiler for frontend build.
- `tsx watch` for backend dev server.

---

## 4. Directory & File Structure

### Important Folder Tree
```text
e:\EDI 2\
  api_server.py
  run_pipeline.py
  requirements.txt
  README.md
  src\
    config.py
    pipeline.py
    data\
      ingestion.py
      preprocessing.py
      github_ingestion.py
      funding_ingestion.py
      jobs_ingestion.py
    models\
      baselines.py
      chronos_model.py
    hybrid\
      residual_correction.py
    xai\
      explainability.py
    evaluation\
      metrics.py
    api\
      server.py
      enhanced_server.py
  frontend\
    package.json
    vite.config.ts
    src\
      main.tsx
      App.tsx
      store\useDashboardStore.ts
      services\api.ts
      services\nimAgent.ts
      services\localAgent.ts
      services\reportGenerator.ts
      components\...
      data\mockData.ts
      types\index.ts
      __tests__\components.test.tsx
  backend\
    package.json
    src\
      index.ts
      app.ts
      client.ts
      prisma\schema.prisma
      routes\auth.routes.ts
      routes\agent.py
      controllers\authController.ts
      services\userService.ts
      services\tokenService.ts
      services\otpService.ts
      middlewares\authMiddleware.ts
      middlewares\error.ts
      agent\nemotron_client.py
      agent\tools.py
```

### Major Files and Responsibilities
- `api_server.py`: primary FastAPI job API; auth check, job lifecycle, status/result endpoints, background execution.
- `src/pipeline.py`: central orchestrator class `AIAdoptionForecaster` implementing all 7 stages and persistence.
- `src/config.py`: strongly typed config dataclasses for data/model/hybrid/xai/evaluation controls.
- `src/data/*.py`: ingestion + preprocessing logic; handles raw source collection and transformation.
- `src/models/*.py`: baseline model suite and Chronos forecasting engine.
- `src/hybrid/residual_correction.py`: residual-model branch logic for Chronos correction.
- `src/xai/explainability.py`: attention extraction, SHAP interpretation, event attribution.
- `src/evaluation/metrics.py`: metrics/statistical significance/ranking.
- `frontend/src/App.tsx`: tab-driven shell and major component composition.
- `frontend/src/store/useDashboardStore.ts`: app state and async forecast fetch orchestration.
- `frontend/src/services/api.ts`: backend contract, polling, fallback generation, and agent API client methods.
- `backend/src/app.ts`: Hono app with health/version and `/nim/chat` streaming proxy.
- `backend/src/prisma/schema.prisma`: relational auth data model.

---

## 5. Core Features & Modules

### Feature: End-to-End Forecast Pipeline
- **Purpose**: produce forecasts with evaluation and explainability.
- **How it works**: `run_full_pipeline()` executes stages sequentially, persists artifacts, emits summary.
- **Files**: `src/pipeline.py`, all `src/data`, `src/models`, `src/hybrid`, `src/xai`, `src/evaluation`.
- **Dependencies**: pandas, numpy, Chronos, statsmodels, xgboost, SHAP, etc.

### Feature: Job-Based API Execution
- **Purpose**: allow non-blocking forecast runs via HTTP.
- **How it works**: `/forecast` creates UUID job, stores state in memory/Redis, runs pipeline in background task.
- **Files**: `api_server.py`.
- **Dependencies**: FastAPI, Pydantic, Redis (optional), uvicorn.

### Feature: Forecast Dashboard UI
- **Purpose**: display historical + forecast series, metrics, comparison, XAI tabs.
- **How it works**: Zustand store triggers API, components render transformed `ForecastData`.
- **Files**: `frontend/src/App.tsx`, `frontend/src/store/useDashboardStore.ts`, dashboard components.
- **Dependencies**: React, Zustand, Plotly, Framer Motion.

### Feature: Agent Chat Experience
- **Purpose**: conversational analysis over forecast context.
- **How it works**: frontend attempts backend `/agent/*`; if unavailable, uses local/NIM path.
- **Files**: `frontend/src/components/agent/*`, `frontend/src/services/nimAgent.ts`, `frontend/src/services/localAgent.ts`, `backend/src/routes/agent.py`.
- **Dependencies**: Axios/fetch streaming; external NIM endpoint.

### Feature: Report Generation
- **Purpose**: export narrative forecast artifacts.
- **How it works**: `generateWordReport()` produces multi-section PDF and triggers download.
- **Files**: `frontend/src/services/reportGenerator.ts`.
- **Dependencies**: jsPDF/file-saver.

---

## 6. Critical Code Logic

### Pipeline Orchestration
In `src/pipeline.py`, each stage is a dedicated method and failures propagate with logging.

Pseudocode:
```text
raw = stage_1_data_ingestion()
processed, metadata = stage_2_preprocessing(raw)
train, test = split(processed, metadata.train_end_idx)
baseline = stage_3_baseline_models(train, test)
chronos_forecasts, chronos_eval = stage_4_chronos_core(train, test)
hybrid = stage_5_hybrid_correction(train, chronos_forecasts)
xai = stage_6_xai_pipeline(chronos_forecasts, hybrid, time_indices)
evaluation = stage_7_evaluation(test, train)
save_complete_results()
```

### Forecast Serialization and Robustness
`_save_forecast_arrays()` handles heterogeneous forecast structures (dict or ndarray; horizon keys as integer or `"6m"` string), then emits JSON files consumed by API/UI.

### Frontend Data Transformation
`frontend/src/services/api.ts` `transformForecastData()`:
- Attempts real series via `/forecast/{job}/series/{keyword}` and `/historical`.
- If unavailable, derives synthetic-but-stable historical/forecast/quantile data from metrics and seeded randomness.
- Normalizes values into `[0, 1]` range.

### Hybrid Residual Correction
`src/hybrid/residual_correction.py`:
- Computes residuals between observed and Chronos tail.
- Branch A models residuals with ARIMA.
- Branch B models residuals with XGBoost and captures SHAP insights.

### Evaluation Logic
`src/evaluation/metrics.py`:
- Computes MAE/RMSE/MAPE/SMAPE/R2 and optional interval/coverage metrics.
- Performs DM and Wilcoxon tests.
- Produces model ranking across series/horizons.

---

## 7. Data Flow & State Management

### End-to-End Data Flow
1. User selects keyword/horizon/dataset in UI.
2. Zustand store action triggers `fetchForecastData()`.
3. Frontend sends `/forecast` request (Bearer demo token).
4. FastAPI queues background job and returns `job_id`.
5. Frontend polls `/forecast/{job_id}/status`.
6. Pipeline runs 7 stages, writes outputs to `results/{job_id}`.
7. Frontend requests `/results`, `/series/{keyword}`, `/historical`.
8. `transformForecastData()` maps backend payload to UI type.
9. Components render chart, metrics, and event narratives.

### Frontend State Management
- Library: Zustand (`useDashboardStore`).
- Key state: keyword, horizon, dataset, date range, `forecastData`, loading/progress/error, theme, backend availability.
- Actions automatically trigger fetch on parameter changes.
- Theme persisted in `localStorage`.

### API Data Transformation
- Backend job state includes progress and message.
- Result payloads are heterogeneous; frontend applies adapters and fallback generators to keep UI resilient.

---

## 8. API & Backend

### Primary FastAPI Endpoints (`api_server.py`)
- `GET /`, `GET /health`
- `POST /forecast`
- `GET /forecast/{job_id}/status`
- `GET /forecast/{job_id}/results`
- `GET /forecast/{job_id}/series/{keyword}`
- `GET /forecast/{job_id}/historical`
- `GET /forecast/{job_id}/visualizations`
- `GET /forecast/{job_id}/visualizations/{filename}`
- `GET /jobs`
- `DELETE /forecast/{job_id}`

### Request/Response Structure
- Forecast request contains keywords/categories/horizons/date bounds/model options.
- Forecast response returns `job_id`, `status`, message, timestamps.
- Status response includes progress float and runtime metadata.

### Authentication
- FastAPI uses demo bearer check: token must equal `demo-token-123`.
- Node auth stack exists (JWT + OAuth + OTP) but route mounting is disabled in active Hono app.

### Error Handling
- FastAPI exception handlers convert exceptions to JSON with status codes.
- Node Hono has centralized `errorHandler` middleware for Zod/HTTP/ApiError/Prisma categories.

### Secondary Node Endpoints (`backend/src/app.ts`)
- `GET /`, `/health`, `/version.json`
- `POST /nim/chat` streaming proxy to NVIDIA API.

---

## 9. Database / Storage

### Type
- PostgreSQL via Prisma schema (`backend/src/prisma/schema.prisma`) for auth data.
- Filesystem storage for forecasting artifacts.
- In-memory dict + optional Redis for job status.

### Schema
- `User` (id, email, name, createdAt, isDeleted).
- `UserIdentity` (provider/providerId linkage, metadata JSON, FK to user).
- `Otp` (identifier, type, hashed code, expiry, attempts, verified flag).

### Relationships
- One `User` to many `UserIdentity`.
- `UserIdentity` cascades on user delete.
- OTP independent table indexed by identifier/type/expiry.

### Data Lifecycle
- Pipeline raw/processed data written under `data/`.
- Job outputs under `results/{job_id}`.
- Jobs can be deleted by endpoint (removes memory/Redis state + results directory).

---

## 10. Dependencies & Environment

### Dependencies
- Python dependencies from `requirements.txt`.
- Frontend and backend JS dependencies from both `package.json` files.

### Environment Variables Observed
- `GITHUB_TOKEN` (root `.env`) for GitHub ingestion rate-limit relief.
- `DATABASE_URL` for Prisma PostgreSQL datasource.
- `PORT`, `NODE_ENV`, `VERSION` in Node runtime.
- `JWT_ACCESS_SECRET`, `JWT_REFRESH_SECRET`, `FRONTEND_DOMAIN`.
- `NEMOTRON_URL`, `BACKEND_URL` in Python agent path.
- `VITE_API_BASE_URL`, `VITE_USE_MOCK_DATA`, watermark variables, `ALLOWED_HOSTS`, `PORT` in frontend config.

### Hidden Assumptions
- Backend API expected at `http://localhost:8000`.
- NIM proxy expected at `http://localhost:9000` in some frontend agent paths.
- Multiple server options exist; team must agree on canonical production server.

---

## 11. Setup & Execution

### Python Pipeline/API Setup
```bash
pip install -r requirements.txt
python api_server.py --host 0.0.0.0 --port 8000
```

### Pipeline CLI Run
```bash
python run_pipeline.py
```

### Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

### Node Backend Setup
```bash
cd backend
npm install
npm run dev
```

### Build/Deploy Notes
- Frontend: `npm run build` then `npm run serve:dist`.
- Backend Node: `npm run build`.
- Docker files exist at root (`Dockerfile`, `docker-compose.yml`) for containerized workflows.

---

## 12. Edge Cases & Error Handling

### Handled Edge Cases
- Missing detailed forecast files -> fallback compile from partial outputs.
- Keyword file lookup supports naming variants and partial key matches.
- Preprocessing handles insufficient points for smoothing/stationarity safely.
- Frontend falls back to generated data if backend or detail endpoints fail.
- Hybrid/XAI stages log warnings and continue where possible.

### Missing or Weakly Handled
- No robust multi-user session partition for Python agent conversation state.
- No strong request validation on `/nim/chat`.
- Multiple API server variants increase contract drift risk.
- Certain frontend metrics/events are synthetic if raw data unavailable.

### Failure Scenarios
- API unavailable: frontend shows connection error and retry.
- Job failure: status endpoint returns failed state with error.
- Redis unavailable: system silently uses in-memory job tracking.

---

## 13. Performance Considerations

### Potential Bottlenecks
- Chronos model inference (CPU/GPU intensive).
- Sequential stage execution with heavy I/O and ML compute.
- Polling interval (1s) can create endpoint pressure with many concurrent clients.
- Full artifact serialization and file writes for each job.

### Optimization Opportunities
- Introduce queue worker model (Celery/RQ/Arq) for scalable job execution.
- Cache model instances and warm-start preloaded resources.
- Add batch inference and async I/O where feasible.
- Reduce repeated fallback generation in frontend by memoizing transforms.

---

## 14. Security Considerations

### Vulnerabilities Observed
- Hardcoded API credential in `backend/src/app.ts` (`NIM_API_KEY` literal).
- Root `.env` contains token material (sensitive credential handling issue).
- Demo auth token pattern (`demo-token-123`) is non-production.
- Broad CORS (`allow_origins=["*"]`) in APIs.
- `/nim/chat` lacks auth/rate limiting.
- OAuth callback includes tokens in URL query parameters (leak risk).

### Auth Handling Status
- FastAPI: demo bearer validation only.
- Node auth implementation exists (JWT, OAuth, OTP) but currently not mounted in active app.

### Data Protection
- Passwords/OTP are hashed with bcrypt.
- No evidence of centralized secret management or token revocation strategy.

---

## 15. Current Limitations / Tech Debt

- Mixed architecture ownership (Python + Node backends with overlapping concerns).
- Multiple parallel API implementations (`api_server.py`, `src/api/server.py`, `src/api/enhanced_server.py`).
- Incomplete frontend test maturity and missing formal JS test scripts.
- Some UI panels contain static/demo validation values.
- Auth subsystem partly implemented but inactive in runtime path.
- Several docs/status files may be stale relative to current code.

---

## 16. Improvement Opportunities

- Define canonical production topology (single backend contract).
- Move secrets to env manager, rotate exposed credentials immediately.
- Activate and harden authentication, add RBAC/session isolation.
- Add request validation schemas and rate-limiting middleware.
- Refactor frontend API adapter to stricter typed backend schema.
- Introduce durable job queue and persistent job DB.
- Consolidate API servers and remove dead code paths.

---

## 17. Testing

### Existing Tests
- Python script-style tests at root, e.g.:
  - `test_pipeline.py`
  - `test_full_system.py`
  - `test_integration_fixes.py`
  - `test_connection.py`
  - `test_simple.py`
- Frontend test file:
  - `frontend/src/__tests__/components.test.tsx`

### Missing Tests
- Contract tests for API response shapes.
- Concurrency and load tests for job queue endpoints.
- Auth path tests (JWT refresh/expiry/OAuth callback safety).
- End-to-end tests covering UI -> API -> rendered chart path.

### Suggested Test Cases
- Forecast job lifecycle: create -> running -> completed -> fetch outputs.
- Failure injection: data source outage, model load failure, redis absent.
- Security tests: unauthorized access to protected endpoints.
- Snapshot/visual tests for forecast and XAI components.

---

## 18. Integrations

### External APIs/Services
- Google Trends via `pytrends`.
- arXiv API via `arxiv` package.
- GitHub API (optional token auth).
- NVIDIA NIM endpoint for chat completion proxy.
- Twilio WhatsApp + OAuth provider through integrations SDK (Node auth subsystem).
- Redis (optional cache/state layer).

### Third-Party Tools
- Prisma ORM and migration tooling.
- Plotly for visual analytics.
- Chronos forecasting model from Amazon.

---

## 19. UI/UX Flow (Frontend)

### Screen/Tab Breakdown (`frontend/src/App.tsx`)
- `forecast`: core chart + quick actions + activity/data quality.
- `run`: forecast execution runner with progress.
- `history`: historical viewer.
- `comparison`: model comparison.
- `xai`: heatmap + SHAP + narrative.
- `data`: source and quality panels.
- `validation`: metrics/test-style dashboard.
- `system`: system monitoring.
- `reports`: narrative + PDF export.
- `settings`: configuration panel.
- `agent`: full-page chat assistant.

### User Journey
1. Open dashboard; app checks backend health.
2. Initial forecast fetch kicks off automatically.
3. User adjusts keyword/horizon/dataset controls.
4. Forecast refreshes with progress updates.
5. User explores XAI and comparison tabs.
6. User exports report or chats with agent for interpretation.

---

## 20. Glossary

- **Chronos**: foundation-model time-series forecaster (Amazon Chronos T5 variants).
- **Hybrid residual correction**: post-processing that models Chronos residual errors with ARIMA/XGBoost.
- **XAI Layer 1/2/3**:
  - Layer 1: attention heatmaps,
  - Layer 2: SHAP window attribution,
  - Layer 3: event attribution narrative.
- **Horizon**: number of months ahead to forecast.
- **Job ID**: UUID used to track async forecast tasks.
- **ForecastData**: frontend-normalized data shape for charts and metrics.

---

## 21. Context For Next AI

### What to Focus On First
1. Establish the canonical backend path (FastAPI vs Node responsibilities).
2. Secure secrets and authentication immediately.
3. Normalize and document API contracts end-to-end.
4. Improve test coverage around job lifecycle and error states.
5. Refactor fallback-heavy frontend transformations to typed contracts.

### Critical Areas
- `api_server.py` job orchestration and endpoint behavior.
- `src/pipeline.py` and stage modules for forecast correctness.
- `frontend/src/services/api.ts` transformation logic and fallback behavior.
- `backend/src/app.ts` security posture around NIM proxy and hardcoded key.
- `backend/src/prisma/schema.prisma` + auth service flow for eventual production auth.

### Practical Guidance for Future Work
- Before adding features, run through complete data path: request -> background job -> persisted artifacts -> transformed UI render.
- Validate all changes against both real-data and fallback-data modes.
- Treat current credentials/auth settings as development-only and non-secure.

---

## 22. Placeholder For User Request

User wants help with: ________

