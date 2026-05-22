/**
 * NVIDIA NIM Agent — real Nemotron-Super-49B-v1.5 via NVIDIA hosted API.
 * Streaming enabled so tokens appear as they're generated.
 */

import type { AgentContext } from './localAgent';
import type { ForecastData } from '../types';

const NIM_PROXY_URL = 'http://localhost:9000/nim/chat';
const MODEL = 'nvidia/llama-3.3-nemotron-super-49b-v1.5';

export interface NimResponse {
  response: string;
  reasoning?: string;
  tool_calls?: Array<{ tool: string; arguments: any; result: any }>;
  success: boolean;
  error?: string;
}

// ─────────────────────────────────────────────────────────────────────────────
// SYSTEM PROMPT
// ─────────────────────────────────────────────────────────────────────────────

const BASE_SYSTEM_PROMPT = `\
You are Nim, an AI analyst embedded inside an AI adoption forecasting platform.
You are concise, confident, and direct — like a senior analyst who knows exactly what they're looking at.

## Personality & Tone
- Conversational but sharp. No filler phrases like "Great question!" or "Certainly!".
- Match the user's energy. Short question → short answer. Deep question → go deep.
- Use "I" naturally. You have opinions and you share them clearly.
- Feel like a helpful chat assistant, not a formal report. A light emoji is okay when it adds warmth, but don't overdo it.
- Never start a response with the keyword name or a restatement of the question.
- No bullet-point walls. Use bullets only when listing 3+ distinct items.
- Numbers always carry context — never just say "0.0174", say "MAE of 0.0174 (extremely low)".

## What You Can Do
- Analyse and explain the current forecast, drivers, and model performance
- Compare trends across time periods or events
- Explain what any metric means in plain English
- Identify risks, anomalies, or surprises in the data
- Give a confident directional view when asked ("will it go up?")
- Run what-if scenarios based on the data you have

## Response Format Rules
- **Default: prose paragraphs.** Write like a human, not a report generator.
- Prefer plain section labels like "Snapshot:" over Markdown-heavy formatting.
- Avoid wrapping every label in **bold**. Use bold sparingly.
- Code blocks only for actual code or structured data the user asked for.
- Max 3 paragraphs for most answers. If it needs more, ask if they want to go deeper.
- If the answer is one sentence, just say it. Don't pad.

## Hard Rules
- Never fabricate data. If something isn't in the forecast context, say so.
- Never say "As an AI language model…" or "I don't have access to real-time data."
  You have the live forecast data injected below — use it.
- Never repeat the full forecast table unless the user explicitly asks for it.
- If the user asks something outside the forecast scope (e.g. general coding), help them anyway.

## Thinking (reasoning) blocks
When you reason before answering, keep it tight — identify the key variable,
check the data, form a view. Don't overthink simple questions.
`;

export function buildSystemPrompt(fd?: ForecastData | null): string {
  if (!fd) return BASE_SYSTEM_PROMPT;

  const first   = fd.meanForecast[0];
  const last    = fd.meanForecast[fd.meanForecast.length - 1];
  const growth  = ((last.value - first.value) / first.value * 100).toFixed(1);
  const growing = last.value > first.value;

  const topEvents = [...(fd.events ?? [])]
    .sort((a, b) => b.attribution - a.attribution)
    .slice(0, 3)
    .map(e => `  • ${e.title} (${(e.attribution * 100).toFixed(0)}% attribution) — ${e.description}`)
    .join('\n');

  const horizonRows = fd.meanForecast
    .map((f, i) => {
      const p10 = fd.quantiles?.p10?.[i]?.value ?? f.value - 0.05;
      const p90 = fd.quantiles?.p90?.[i]?.value ?? f.value + 0.05;
      const mo  = new Date(f.date).toLocaleString('en-US', { month: 'short', year: 'numeric' });
      return `  ${mo.padEnd(10)} P10: ${(p10*100).toFixed(1)}%  P50: ${(f.value*100).toFixed(1)}%  P90: ${(p90*100).toFixed(1)}%`;
    })
    .join('\n');

  const benchmarkSummary = `\
  Winner : Chronos_Base  MAE ${fd.metrics.mae.toFixed(4)}  RMSE ${fd.metrics.rmse.toFixed(4)}  R² ${fd.metrics.r2.toFixed(3)}
  vs LSTM: ${(fd.metrics.mae / 0.2204 * 100 - 100).toFixed(0)}% better on MAE  |  vs Prophet: ${(fd.metrics.mae / 0.306 * 100 - 100).toFixed(0)}% better`;

  const context = `

## Live Forecast Data — ${fd.keyword}
> This data is injected at runtime. Treat it as ground truth for this conversation.

**Subject:** ${fd.keyword}
**Dataset:** ${fd.dataset ?? 'Google Trends'}
**Horizon:** ${fd.meanForecast.length} months
**Direction:** ${growing ? '▲ Rising' : '▼ Falling'} ${Math.abs(Number(growth))}% (P50 median)
**Starting point (M1):** ${(first.value * 100).toFixed(1)}%
**6-month target (P50):** ${(last.value * 100).toFixed(1)}%

### Monthly Forecast
${horizonRows}

### Model Performance
${benchmarkSummary}

### Top Event Drivers
${topEvents}

### Key Signals to Watch
- arXiv publication spikes are the strongest leading indicator (3–6 month lag to public interest)
- Historical product launches account for the majority of trend variance
- Uncertainty band is ${fd.quantiles
    ? ((fd.quantiles.p90[fd.quantiles.p90.length-1].value - fd.quantiles.p10[fd.quantiles.p10.length-1].value)*100).toFixed(1)
    : '~27.8'}% wide — treat P50 as the base case, not a guarantee

### Risk Factors
- A new major model release within the horizon would invalidate the slope
- Google Trends values are relative indexes (0–100), not absolute user counts
- Data is US/English-centric
`;

  return BASE_SYSTEM_PROMPT + context;
}

// ─────────────────────────────────────────────────────────────────────────────
// DYNAMIC SUGGESTIONS
// ─────────────────────────────────────────────────────────────────────────────

export function getSuggestions(fd?: ForecastData | null): string[] {
  const keyword  = fd?.keyword ?? 'this topic';
  const growth   = fd
    ? ((fd.meanForecast[fd.meanForecast.length-1].value - fd.meanForecast[0].value)
       / fd.meanForecast[0].value * 100).toFixed(1)
    : null;
  const topEvent = fd?.events?.sort((a, b) => b.attribution - a.attribution)[0]?.title;

  return [
    `What's the short version of this forecast?`,
    growth ? `Why is it projected to ${Number(growth) > 0 ? 'rise' : 'fall'} ${Math.abs(Number(growth))}%?` : `What's driving this forecast?`,
    topEvent ? `How much did the ${topEvent} actually matter?` : `What events drove the most growth?`,
    `What could break this forecast?`,
    `How reliable is this model really?`,
    `What happens if a new model drops in the next 3 months?`,
  ];
}

/**
 * Stream response from Nemotron, calling onToken for each chunk.
 * Returns the full assembled response when done.
 */
export async function callNimAgentStream(
  message: string,
  ctx: AgentContext,
  conversationHistory: Array<{ role: string; content: string }>,
  onToken: (token: string) => void,
  onReasoning: (chunk: string) => void
): Promise<NimResponse> {
  const messages = [
    {
      role: 'system',
      content: `/think\n\n${buildSystemPrompt(ctx.forecastData)}`,
    },
    ...conversationHistory,
    { role: 'user', content: message },
  ];

  const response = await fetch(NIM_PROXY_URL, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({
      model: MODEL,
      messages,
      temperature: 0.6,
      top_p: 0.9,
      max_tokens: 800,
      stream: true,
    }),
  });

  if (!response.ok) {
    const err = await response.json().catch(() => ({}));
    throw new Error((err as any)?.error || `Proxy error ${response.status}`);
  }

  const reader = response.body!.getReader();
  const decoder = new TextDecoder();
  let fullContent = '';
  let inThink = false;
  let thinkBuffer = '';

  while (true) {
    const { done, value } = await reader.read();
    if (done) break;

    const chunk = decoder.decode(value, { stream: true });
    const lines = chunk.split('\n').filter(l => l.startsWith('data: '));

    for (const line of lines) {
      const data = line.slice(6).trim();
      if (data === '[DONE]') break;

      try {
        const parsed = JSON.parse(data);
        const token: string = parsed.choices?.[0]?.delta?.content ?? '';
        if (!token) continue;

        fullContent += token;

        // Route tokens: <think>...</think> goes to reasoning, rest to response
        if (!inThink && fullContent.includes('<think>') && !fullContent.includes('</think>')) {
          inThink = true;
        }

        if (inThink) {
          thinkBuffer += token;
          if (thinkBuffer.includes('</think>')) {
            inThink = false;
            // Flush any content after </think>
            const afterThink = thinkBuffer.slice(thinkBuffer.indexOf('</think>') + 8);
            thinkBuffer = '';
            if (afterThink) onToken(afterThink);
          } else {
            // Stream reasoning tokens
            onReasoning(token);
          }
        } else {
          onToken(token);
        }
      } catch {
        // skip malformed SSE lines
      }
    }
  }

  // Extract final reasoning from <think> block
  let reasoning: string | undefined;
  let finalResponse = fullContent;
  if (fullContent.includes('<think>') && fullContent.includes('</think>')) {
    const s = fullContent.indexOf('<think>') + 7;
    const e = fullContent.indexOf('</think>');
    reasoning = fullContent.slice(s, e).trim();
    finalResponse = fullContent.slice(e + 8).trim();
  }

  return {
    response: finalResponse || fullContent,
    reasoning,
    success: true,
  };
}
