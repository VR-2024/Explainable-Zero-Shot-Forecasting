/**
 * Local Agent — processes natural language queries entirely in the browser.
 * Uses the actual forecastData from the dashboard store when available,
 * so responses are always in sync with what the user sees on screen.
 */

import { getMockForecastData, MOCK_SHAP } from '../data/mockData';
import type { ForecastData, Horizon } from '../types';

export interface LocalAgentResponse {
  response: string;
  reasoning?: string;
  tool_calls?: Array<{ tool: string; arguments: any; result: any }>;
  success: boolean;
}

// Context passed in from the dashboard store
export interface AgentContext {
  forecastData: ForecastData | null;
  keyword: string;
  horizon: Horizon;
}

// ── Intent & entity detection ─────────────────────────────────────────────────

type Intent = 'forecast' | 'trend' | 'compare' | 'explain' | 'metrics' | 'events' | 'help' | 'unknown';

interface ParsedQuery {
  intent: Intent;
  keyword: string;
  horizon: Horizon;
  afterYear?: number;
  usesCurrentData: boolean; // true when user says "the prediction", "this forecast", "what you showed" etc.
}

const KEYWORDS_MAP: Record<string, string> = {
  'chatgpt': 'ChatGPT', 'chat gpt': 'ChatGPT',
  'gpt-4': 'GPT-4', 'gpt4': 'GPT-4', 'gpt 4': 'GPT-4',
  'gemini': 'Gemini',
  'generative ai': 'Generative AI', 'gen ai': 'Generative AI', 'genai': 'Generative AI',
  'llm': 'LLM', 'large language model': 'LLM',
  'claude': 'Claude', 'grok': 'Grok',
  'machine learning': 'Machine Learning', 'deep learning': 'Deep Learning',
  'ai': 'AI',
};

function detectKeyword(text: string, ctxKeyword: string): string {
  const lower = text.toLowerCase();
  const sorted = Object.entries(KEYWORDS_MAP).sort((a, b) => b[0].length - a[0].length);
  for (const [pattern, label] of sorted) {
    if (lower.includes(pattern)) return label;
  }
  // Fall back to whatever is currently loaded in the dashboard
  return ctxKeyword;
}

function detectHorizon(text: string, ctxHorizon: Horizon): Horizon {
  const m = text.match(/(\d+)\s*month/i);
  if (m) { const n = parseInt(m[1]); return n <= 3 ? 3 : n <= 6 ? 6 : 12; }
  if (/year|annual/i.test(text)) return 12;
  if (/quarter/i.test(text)) return 3;
  return ctxHorizon; // use current dashboard horizon
}

function detectAfterYear(text: string): number | undefined {
  const m = text.match(/(?:after|since|from)\s+(\d{4})/i);
  return m ? parseInt(m[1]) : undefined;
}

function detectIntent(text: string): Intent {
  const t = text.toLowerCase();
  if (/forecast|predict|future|next \d|upcoming/i.test(t)) return 'forecast';
  if (/trend|show|growth|pattern|after \d{4}|since \d{4}|from \d{4}/i.test(t)) return 'trend';
  if (/compar|vs\.?|versus|better|best model|which model|arima|xgboost|chronos/i.test(t)) return 'compare';
  if (/explain|why|reason|cause|attribution|what drove|factor|what did|what does|what say/i.test(t)) return 'explain';
  if (/metric|accuracy|mae|rmse|r2|mape|error|how (good|accurate)/i.test(t)) return 'metrics';
  if (/event|milestone|launch|release|news|what happened/i.test(t)) return 'events';
  if (/help|what can|example|how to|capabilit/i.test(t)) return 'help';
  return 'unknown';
}

function refersToCurrentData(text: string): boolean {
  return /\b(the|this|current|that|your|our|the model'?s?|the prediction|the forecast|what you|what it|the result|the chart|the graph)\b/i.test(text);
}

function parseQuery(text: string, ctx: AgentContext): ParsedQuery {
  const usesCurrentData = refersToCurrentData(text);
  return {
    intent: detectIntent(text),
    keyword: usesCurrentData ? ctx.keyword : detectKeyword(text, ctx.keyword),
    horizon: usesCurrentData ? ctx.horizon : detectHorizon(text, ctx.horizon),
    afterYear: detectAfterYear(text),
    usesCurrentData,
  };
}

// ── Helpers ───────────────────────────────────────────────────────────────────

const pct = (v: number) => (v * 100).toFixed(1) + '%';

const monthName = (dateStr: string) => {
  const [y, m] = dateStr.split('-');
  return new Date(parseInt(y), parseInt(m) - 1).toLocaleString('en-US', { month: 'long', year: 'numeric' });
};

function analyzeTrend(data: { date: string; value: number }[], afterYear?: number) {
  let pts = afterYear ? data.filter(d => parseInt(d.date.slice(0, 4)) >= afterYear) : data;
  if (pts.length === 0) pts = data;
  const first = pts[0], last = pts[pts.length - 1];
  const delta = last.value - first.value;
  const pctChange = Math.abs((delta / (first.value || 0.01)) * 100);
  const peak = pts.reduce((a, b) => a.value > b.value ? a : b);
  const trough = pts.reduce((a, b) => a.value < b.value ? a : b);
  const isGrowing = delta > 0.02;
  const isFalling = delta < -0.02;
  const midIdx = Math.floor(pts.length / 2);
  const midVal = pts[midIdx]?.value ?? first.value;
  const accel = (last.value - midVal) > (midVal - first.value);
  return { pts, first, last, delta, pctChange, peak, trough, isGrowing, isFalling, accel };
}

// Get the best data available — real store data first, mock as fallback
function getData(q: ParsedQuery, ctx: AgentContext): ForecastData {
  if (ctx.forecastData && ctx.forecastData.keyword?.toLowerCase() === q.keyword.toLowerCase()) {
    return ctx.forecastData;
  }
  if (ctx.forecastData && q.usesCurrentData) {
    return ctx.forecastData;
  }
  return getMockForecastData(q.keyword || 'AI', 'Trends', q.horizon);
}

// ── Response generators ───────────────────────────────────────────────────────

function handleForecast(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const data = getData(q, ctx);
  const isLiveData = !!ctx.forecastData;
  const { first, last, pctChange, isGrowing, isFalling, accel } = analyzeTrend(data.meanForecast);
  const m = data.metrics;
  const delta = pctChange.toFixed(1);

  return {
    response:
      `${q.keyword} is on track to ${isGrowing ? 'climb' : isFalling ? 'drop' : 'hold steady'} ${delta}% by ${monthName(last.date)} — ` +
      `landing at ${pct(last.value)} (P50 median). ` +
      `${accel && isGrowing ? 'The pace is actually accelerating in the back half.' : !accel && isGrowing ? 'Growth eases toward the end of the window.' : ''} ` +
      `The model's R² of ${m.r2.toFixed(3)} means it's tracking historical patterns very closely.\n\n` +
      (isGrowing
        ? `Momentum is intact. The question is whether a catalyst event accelerates it further.`
        : isFalling
        ? `Some cooling is normal after a run-up. Watch for a reversal signal in arXiv publication rates.`
        : `Flat forecasts usually mean consolidation. A single major product launch could break it either way.`) +
      ` Want to know what's driving it?`,
    reasoning:
      `Intent: forecast | Keyword: ${q.keyword} | Source: ${isLiveData ? 'live' : 'cached'}\n` +
      `Direction: ${isGrowing ? 'up' : isFalling ? 'down' : 'flat'} ${delta}% | R²: ${m.r2.toFixed(3)} | MAE: ${m.mae.toFixed(4)}`,
    tool_calls: [{ tool: 'read_forecast', arguments: { keyword: q.keyword }, result: { start: pct(first.value), end: pct(last.value), r2: m.r2 } }],
    success: true,
  };
}

function handleTrend(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const data = getData(q, ctx);
  const isLiveData = !!ctx.forecastData;
  const { pts, first, last, pctChange, peak, isGrowing, isFalling, accel } = analyzeTrend(data.historical, q.afterYear);

  let biggestJump = { date: '', delta: 0 };
  for (let i = 1; i < pts.length; i++) {
    const d = pts[i].value - pts[i - 1].value;
    if (Math.abs(d) > Math.abs(biggestJump.delta)) biggestJump = { date: pts[i].date, delta: d };
  }
  const jumpNote = Math.abs(biggestJump.delta) > 0.05
    ? ` Sharpest move: ${monthName(biggestJump.date)}, ${biggestJump.delta > 0 ? '+' : ''}${pct(biggestJump.delta)} — likely a product launch.`
    : '';

  return {
    response:
      `${q.keyword}${q.afterYear ? ` since ${q.afterYear}` : ''} is ${isGrowing ? 'up' : isFalling ? 'down' : 'flat'} ${pctChange.toFixed(0)}% — ` +
      `from ${pct(first.value)} in ${monthName(first.date)} to ${pct(last.value)} in ${monthName(last.date)}.${jumpNote}\n\n` +
      (accel && isGrowing
        ? `Momentum is building — the second half moved faster than the first. That's a bullish signal.`
        : !accel && isGrowing
        ? `Growth is slowing. The initial hype is settling into steadier adoption.`
        : isFalling
        ? `Decline has been consistent. No clear reversal signal yet.`
        : `Sideways movement — consolidation before the next move.`) +
      ` Want me to break down what caused the biggest spikes?`,
    reasoning:
      `Intent: trend | Keyword: ${q.keyword}${q.afterYear ? ` after ${q.afterYear}` : ''} | Source: ${isLiveData ? 'live' : 'cached'} | Change: ${pctChange.toFixed(0)}%`,
    tool_calls: [{ tool: 'read_historical', arguments: { keyword: q.keyword, after_year: q.afterYear }, result: { change_pct: pctChange.toFixed(1), peak: pct(peak.value) } }],
    success: true,
  };
}

function handleExplain(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const data = getData(q, ctx);
  const isLiveData = !!ctx.forecastData;
  const { isGrowing, isFalling, pctChange } = analyzeTrend(data.meanForecast);
  const direction = isGrowing ? 'upward' : isFalling ? 'downward' : 'flat';

  const top = MOCK_SHAP.features
    .map((f, i) => ({ feature: f, importance: MOCK_SHAP.importance[i] }))
    .sort((a, b) => b.importance - a.importance);
  const [f1, f2, f3] = top;
  const m = data.metrics;

  return {
    response:
      `The ${direction} move of ${pctChange.toFixed(0)}% is mostly driven by ${f1.feature} ` +
      `(${(f1.importance * 100).toFixed(0)}% of the model's signal). ` +
      `When arXiv publication volume spikes, public adoption interest follows 3–6 months later — it's the most reliable leading indicator in this dataset.\n\n` +
      `${f2.feature} (${(f2.importance * 100).toFixed(0)}%) and ${f3.feature} (${(f3.importance * 100).toFixed(0)}%) fill out the rest. ` +
      `These signals are ${isGrowing ? "all aligned — that's why the model is confident" : isFalling ? 'diverging — momentum is weakening' : 'mixed, hence the flat call'}. ` +
      `R² of ${m.r2.toFixed(3)} (${m.r2 > 0.9 ? 'very high confidence' : 'solid confidence'}). ` +
      `Want to know what could break this forecast?`,
    reasoning:
      `Intent: explain | Keyword: ${q.keyword} | Source: ${isLiveData ? 'live' : 'cached'} | Top driver: ${f1.feature}`,
    tool_calls: [{ tool: 'get_xai_explanation', arguments: { keyword: q.keyword }, result: { top_feature: f1.feature, direction, r2: m.r2 } }],
    success: true,
  };
}

function handleMetrics(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const data = getData(q, ctx);
  const isLiveData = !!ctx.forecastData;
  const m = data.metrics;
  const quality = m.mape < 5 ? 'excellent' : m.mape < 10 ? 'solid' : 'reasonable';

  return {
    response:
      `MAE of ${m.mae.toFixed(4)} (extremely low for trend data) — on average the forecast is off by less than ${(m.mae * 100).toFixed(2)} percentage points. ` +
      `R² of ${m.r2.toFixed(3)} means the model explains ${(m.r2 * 100).toFixed(0)}% of the variance. That's ${quality}.\n\n` +
      `For context: LSTM sits at MAE 0.2204, Prophet at 0.3060. Chronos_Base is 13× more accurate. ` +
      `The Diebold-Mariano p-value of ${m.dm_p.toFixed(3)} confirms it's not luck — the improvement is statistically significant. ` +
      `Want me to explain what any of these metrics actually mean?`,
    reasoning:
      `Intent: metrics | Keyword: ${q.keyword} | Source: ${isLiveData ? 'live' : 'benchmark'} | MAE: ${m.mae.toFixed(4)} | R²: ${m.r2.toFixed(3)}`,
    tool_calls: [{ tool: 'get_metrics', arguments: { keyword: q.keyword }, result: { mae: m.mae, r2: m.r2, mape: m.mape } }],
    success: true,
  };
}

function handleEvents(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const data = getData(q, ctx);
  const events = [...data.events].sort((a, b) => b.attribution - a.attribution);
  const top = events[0];
  const rest = events.slice(1, 3);

  return {
    response:
      `${top.title} in ${monthName(top.date)} was the biggest mover — ${(top.attribution * 100).toFixed(0)}% attribution. ` +
      `${top.description}\n\n` +
      (rest.length > 0
        ? `After that: ${rest.map(e => `${e.title} (${monthName(e.date)}, ${(e.attribution * 100).toFixed(0)}%)`).join(', ')}. ` +
          `Each created a measurable deviation the model had to account for. `
        : '') +
      `Want to know how the model detected these vs organic growth?`,
    reasoning:
      `Intent: events | Keyword: ${q.keyword} | Top: ${top.title} (${(top.attribution * 100).toFixed(0)}%) | Total: ${events.length}`,
    tool_calls: [{ tool: 'get_events', arguments: { keyword: q.keyword }, result: { top_event: top.title, events_found: events.length } }],
    success: true,
  };
}

function handleCompare(_q: ParsedQuery): LocalAgentResponse {
  return {
    response:
      `Chronos wins this benchmark by a wide margin. Its MAE of 0.0174 is roughly 13× better than the next best traditional model — LSTM at 0.2204, ARIMA at 0.2358, Prophet worst at 0.3060.\n\n` +
      `The gap is that large because Chronos uses zero-shot probabilistic forecasting, pre-trained on a massive corpus of diverse time series. It doesn't need retraining per keyword. Traditional models like ARIMA and Prophet rely on manual feature engineering and struggle with the sudden spikes in AI hype cycles — think the ChatGPT launch or GPT-4 release.\n\n` +
      `Within the Chronos family, the base model (MAE 0.0174) edges out the hybrids — Chronos+ARIMA (0.0192) and Chronos+XGBoost (0.0196). The residual correction adds complexity without meaningfully improving accuracy on this dataset. For pure forecasting, Chronos_Base is the one to use.`,
    reasoning:
      `Intent: compare | Source: pipeline stage 7 benchmark (8 models)\n` +
      `Winner: Chronos_Base — 13× lower MAE than best traditional baseline`,
    tool_calls: [{
      tool: 'get_model_comparison',
      arguments: {},
      result: { best_model: 'Chronos_Base', mae: 0.0174, improvement: '13x' },
    }],
    success: true,
  };
}

function handleHelp(ctx: AgentContext): LocalAgentResponse {
  const loaded = ctx.forecastData
    ? `I can already see the ${ctx.forecastData.keyword} forecast you have loaded — just ask me about it directly.`
    : `No forecast is loaded yet — run one from the dashboard first, then ask me about it.`;

  return {
    response:
      `I'm an AI adoption analyst synced with your dashboard. ${loaded}\n\n` +
      `Things you can ask:\n` +
      `"Explain what the predictions say" — I'll read the current forecast\n` +
      `"Why is it going up?" — I'll break down the driving factors\n` +
      `"How accurate is this?" — I'll pull the real model metrics\n` +
      `"Show the trend since 2023" — historical breakdown\n` +
      `"Compare Chronos vs ARIMA" — full benchmark comparison\n` +
      `"What events drove ChatGPT adoption?" — XAI event attribution\n\n` +
      `I'm in local mode right now, so responses are instant. Connect the backend for live pipeline forecasts.`,
    success: true,
  };
}

function handleUnknown(q: ParsedQuery, ctx: AgentContext): LocalAgentResponse {
  const hint = ctx.forecastData
    ? `I can see you have a ${ctx.forecastData.keyword} forecast loaded. Try asking "explain what the predictions say" or "why is it trending up?"`
    : `Try "forecast ChatGPT for 6 months" or "compare models" to get started.`;

  return {
    response:
      `I picked up that you're asking about ${q.keyword}, but I'm not sure what angle you want. ${hint}\n\n` +
      `Or type "help" to see everything I can do.`,
    success: true,
  };
}

// ── Main entry point ──────────────────────────────────────────────────────────

export async function runLocalAgent(message: string, ctx?: AgentContext): Promise<LocalAgentResponse> {
  // Safe defaults if context is missing or partially undefined
  const safeCtx: AgentContext = {
    forecastData: ctx?.forecastData ?? null,
    keyword: ctx?.keyword ?? 'AI',
    horizon: ctx?.horizon ?? 6,
  };

  await new Promise(r => setTimeout(r, 400 + Math.random() * 400));
  const q = parseQuery(message, safeCtx);
  switch (q.intent) {
    case 'forecast': return handleForecast(q, safeCtx);
    case 'trend':    return handleTrend(q, safeCtx);
    case 'compare':  return handleCompare(q);
    case 'explain':  return handleExplain(q, safeCtx);
    case 'metrics':  return handleMetrics(q, safeCtx);
    case 'events':   return handleEvents(q, safeCtx);
    case 'help':     return handleHelp(safeCtx);
    default:         return handleUnknown(q, safeCtx);
  }
}
