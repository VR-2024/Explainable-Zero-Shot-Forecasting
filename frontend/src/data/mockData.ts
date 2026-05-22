import { ForecastData, AIEvent, Dataset, Horizon } from '../types';
import { addMonths, format, subMonths } from 'date-fns';

// ── Seeded pseudo-random (mulberry32) ─────────────────────────────────────────
// Same seed → same sequence every time. Keyword + horizon → unique but stable data.

function makeSeed(keyword: string, horizon: number): number {
  let h = horizon * 31;
  for (let i = 0; i < keyword.length; i++) {
    h = (Math.imul(31, h) + keyword.charCodeAt(i)) | 0;
  }
  return h >>> 0;
}

function seededRng(seed: number) {
  let s = seed;
  return () => {
    s += 0x6d2b79f5;
    let t = Math.imul(s ^ (s >>> 15), 1 | s);
    t ^= t + Math.imul(t ^ (t >>> 7), 61 | t);
    return ((t ^ (t >>> 14)) >>> 0) / 0xffffffff;
  };
}

// ── Per-keyword stable config ─────────────────────────────────────────────────

interface KeywordConfig {
  baseValue: number;   // normalized 0-1 starting level
  trend: number;       // monthly drift
  volatility: number;  // noise amplitude
  mae: number;
  rmse: number;
  mape: number;
  r2: number;
  dm_p: number;
}

const KEYWORD_CONFIGS: Record<string, KeywordConfig> = {
  'ChatGPT':        { baseValue: 0.55, trend: 0.018, volatility: 0.04, mae: 0.0174, rmse: 0.0243, mape: 1.74, r2: 0.983, dm_p: 0.001 },
  'GPT-4':          { baseValue: 0.45, trend: 0.012, volatility: 0.035, mae: 0.0189, rmse: 0.0265, mape: 1.89, r2: 0.979, dm_p: 0.002 },
  'Gemini':         { baseValue: 0.38, trend: 0.022, volatility: 0.05, mae: 0.0201, rmse: 0.0281, mape: 2.01, r2: 0.975, dm_p: 0.003 },
  'Generative AI':  { baseValue: 0.42, trend: 0.025, volatility: 0.045, mae: 0.0196, rmse: 0.0274, mape: 1.96, r2: 0.977, dm_p: 0.002 },
  'LLM':            { baseValue: 0.35, trend: 0.020, volatility: 0.04, mae: 0.0183, rmse: 0.0256, mape: 1.83, r2: 0.981, dm_p: 0.001 },
  'Claude':         { baseValue: 0.30, trend: 0.015, volatility: 0.038, mae: 0.0210, rmse: 0.0294, mape: 2.10, r2: 0.972, dm_p: 0.004 },
  'Grok':           { baseValue: 0.22, trend: 0.010, volatility: 0.05, mae: 0.0225, rmse: 0.0315, mape: 2.25, r2: 0.968, dm_p: 0.005 },
  'Machine Learning': { baseValue: 0.60, trend: 0.008, volatility: 0.03, mae: 0.0168, rmse: 0.0235, mape: 1.68, r2: 0.985, dm_p: 0.001 },
  'Deep Learning':  { baseValue: 0.50, trend: 0.006, volatility: 0.03, mae: 0.0172, rmse: 0.0241, mape: 1.72, r2: 0.984, dm_p: 0.001 },
  'AI':             { baseValue: 0.65, trend: 0.015, volatility: 0.035, mae: 0.0174, rmse: 0.0243, mape: 1.74, r2: 0.983, dm_p: 0.001 },
};

function getConfig(keyword: string): KeywordConfig {
  return KEYWORD_CONFIGS[keyword] ?? KEYWORD_CONFIGS['AI'];
}

// ── Data generators ───────────────────────────────────────────────────────────

function generateHistorical(
  keyword: string,
  count: number,
  cfg: KeywordConfig,
  rng: () => number
): { date: string; value: number }[] {
  const now = new Date();
  const data: { date: string; value: number }[] = [];

  // Walk backwards from current value so the series ends at a realistic level
  let value = cfg.baseValue;
  const points: number[] = [value];
  for (let i = 1; i < count; i++) {
    const noise = (rng() - 0.5) * cfg.volatility;
    const seasonal = Math.sin((i / 12) * 2 * Math.PI) * 0.03;
    value = Math.max(0.05, Math.min(0.95, value - cfg.trend + noise + seasonal));
    points.unshift(value);
  }

  for (let i = 0; i < count; i++) {
    const date = format(subMonths(now, count - i), 'yyyy-MM');
    data.push({ date, value: parseFloat(points[i].toFixed(3)) });
  }
  return data;
}

function generateForecast(
  lastValue: number,
  horizon: Horizon,
  cfg: KeywordConfig,
  rng: () => number
): { date: string; value: number }[] {
  const now = new Date();
  const data: { date: string; value: number }[] = [];
  let value = lastValue;

  for (let i = 0; i < horizon; i++) {
    const date = format(addMonths(now, i + 1), 'yyyy-MM');
    const noise = (rng() - 0.5) * cfg.volatility * 0.6; // forecast is smoother than history
    const seasonal = Math.sin(((i + 1) / 12) * 2 * Math.PI) * 0.02;
    value = Math.max(0.05, Math.min(0.95, value + cfg.trend + noise + seasonal));
    data.push({ date, value: parseFloat(value.toFixed(3)) });
  }
  return data;
}

// ── Events — fixed per keyword, no randomness ─────────────────────────────────

const EVENTS_BY_KEYWORD: Record<string, AIEvent[]> = {
  'ChatGPT': [
    { id: '1', date: '2022-11', title: 'ChatGPT Launch', description: 'OpenAI released ChatGPT, triggering a massive surge in public interest and adoption.', attribution: 0.35, icon: 'Bot' },
    { id: '2', date: '2023-03', title: 'GPT-4 Release', description: 'GPT-4 set a new benchmark for multimodal capabilities, driving a second wave of adoption.', attribution: 0.22, icon: 'Cpu' },
    { id: '3', date: '2024-05', title: 'GPT-4o Launch', description: 'OpenAI released GPT-4o with real-time voice and vision, reigniting mainstream interest.', attribution: 0.18, icon: 'Sparkles' },
  ],
  'Generative AI': [
    { id: '1', date: '2022-11', title: 'ChatGPT Mainstreams GenAI', description: 'ChatGPT brought generative AI into public consciousness overnight.', attribution: 0.30, icon: 'Bot' },
    { id: '2', date: '2023-03', title: 'GPT-4 & Midjourney v5', description: 'Simultaneous advances in text and image generation accelerated enterprise adoption.', attribution: 0.25, icon: 'Cpu' },
    { id: '3', date: '2024-02', title: 'Sora Announcement', description: "OpenAI's Sora video model demonstrated a new frontier for generative AI capabilities.", attribution: 0.20, icon: 'Sparkles' },
  ],
  'Gemini': [
    { id: '1', date: '2023-12', title: 'Gemini 1.0 Launch', description: 'Google launched Gemini as its flagship AI model family, directly competing with GPT-4.', attribution: 0.38, icon: 'Sparkles' },
    { id: '2', date: '2024-02', title: 'Gemini 1.5 Pro', description: 'Gemini 1.5 introduced a 1M token context window, a major technical leap.', attribution: 0.28, icon: 'Cpu' },
  ],
};

function getEvents(keyword: string): AIEvent[] {
  return EVENTS_BY_KEYWORD[keyword] ?? [
    { id: '1', date: '2022-11', title: 'ChatGPT Launch', description: `ChatGPT triggered a surge in ${keyword} related interest globally.`, attribution: 0.30, icon: 'Bot' },
    { id: '2', date: '2023-03', title: 'GPT-4 Release', description: `GPT-4 set new benchmarks for ${keyword} capabilities.`, attribution: 0.20, icon: 'Cpu' },
    { id: '3', date: '2024-02', title: 'Gemini 1.5', description: `Google's Gemini 1.5 advanced the competitive landscape for ${keyword}.`, attribution: 0.15, icon: 'Sparkles' },
  ];
}

// ── Main export ───────────────────────────────────────────────────────────────

export const getMockForecastData = (keyword: string, dataset: Dataset, horizon: Horizon, startYear?: number, endYear?: number): ForecastData => {
  const cfg = getConfig(keyword);
  const seed = makeSeed(keyword, horizon);
  const rng = seededRng(seed);

  // How many months of history to show based on date range
  const now = new Date();
  const sy = startYear ?? 2020;
  const ey = endYear ?? now.getFullYear();
  const historyMonths = Math.max(6, Math.min(60, (ey - sy) * 12));

  // Source multiplier — different sources have different signal strengths
  const sourceMultiplier: Record<Dataset, number> = {
    'Trends':  1.0,
    'arXiv':   0.85,
    'GitHub':  0.90,
    'Funding': 1.10,
    'Jobs':    0.95,
    'All':     1.05,
  };
  const mult = sourceMultiplier[dataset] ?? 1.0;

  const adjustedCfg = {
    ...cfg,
    baseValue: Math.min(0.95, cfg.baseValue * mult),
    trend: cfg.trend * mult,
  };

  const historical = generateHistorical(keyword, historyMonths, adjustedCfg, rng);
  const lastValue = historical[historical.length - 1].value;
  const meanForecast = generateForecast(lastValue, horizon, adjustedCfg, rng);

  const band = cfg.mae * 8;
  const quantiles = {
    p10: meanForecast.map(f => ({ ...f, value: parseFloat(Math.max(0, f.value - band).toFixed(3)) })),
    p50: meanForecast,
    p90: meanForecast.map(f => ({ ...f, value: parseFloat(Math.min(1, f.value + band).toFixed(3)) })),
  };

  return {
    keyword,
    dataset,
    historical,
    meanForecast,
    quantiles,
    metrics: {
      mae: cfg.mae,
      rmse: cfg.rmse,
      mape: cfg.mape,
      r2: cfg.r2,
      dm_p: cfg.dm_p,
    },
    events: getEvents(keyword),
  };
};

// ── Static XAI data ───────────────────────────────────────────────────────────

export const MOCK_ATTENTION = {
  timesteps: Array.from({ length: 24 }, (_, i) => `T-${24 - i}`),
  heads: ['Head 1', 'Head 2', 'Head 3', 'Head 4', 'Head 5', 'Head 6', 'Head 7', 'Head 8'],
  // Deterministic weights using fixed pattern
  weights: Array.from({ length: 8 }, (_, h) =>
    Array.from({ length: 24 }, (_, t) =>
      parseFloat((0.3 + 0.5 * Math.abs(Math.sin((h * 7 + t * 3) / 10))).toFixed(3))
    )
  ),
};

export const MOCK_SHAP = {
  features: ['Lag 1', 'Lag 3', 'Lag 6', 'Lag 12', 'Trend', 'Seasonality', 'Google Trends', 'arXiv Spike', 'Volatility'],
  values:     [0.12, -0.05, 0.08, 0.15, 0.22, 0.04, 0.18, 0.31, -0.09],
  importance: [0.15,  0.08, 0.12, 0.20, 0.25, 0.06, 0.22, 0.35,  0.11],
};
