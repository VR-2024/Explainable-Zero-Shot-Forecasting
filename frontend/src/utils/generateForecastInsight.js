/**
 * generateForecastInsight
 *
 * Calls the NIM proxy (same endpoint, same headers, same request shape as
 * nimAgent.ts) to produce a 2-3 sentence plain-English interpretation of the
 * current forecast numbers for a non-technical business reader.
 *
 * Key differences from the chat agent call:
 *  - stream: false  → single JSON response, no SSE parsing needed
 *  - max_tokens: 120 → keeps the answer to 2-3 sentences and returns fast
 *  - 30-second AbortController timeout
 */

const NIM_PROXY_URL = 'http://localhost:9000/nim/chat';
const MODEL = 'nvidia/llama-3.3-nemotron-super-49b-v1.5';

/**
 * @param {object} params
 * @param {string}  params.toolName      – e.g. "ChatGPT"
 * @param {number}  params.momentum      – e.g. 37.0 or -12.4
 * @param {number}  params.horizon       – months, e.g. 6
 * @param {number}  params.r2Score       – e.g. 0.983
 * @param {number}  params.peakIndex     – e.g. 79
 * @param {number}  params.p50Forecast   – e.g. 0.79
 * @param {string}  params.trendStatus   – "Growing" | "Declining" | "Plateauing" | "Recovering"
 * @param {string}  params.modelName     – e.g. "Chronos T5-Large"
 * @returns {Promise<string>} 2-3 sentence plain-English insight
 */
export async function generateForecastInsight({
  toolName,
  momentum,
  horizon,
  r2Score,
  peakIndex,
  p50Forecast,
  trendStatus,
  modelName,
}) {
  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 30000);

  const systemPrompt =
    '/no_think\n\n' +
    'You are a senior data analyst inside an AI Adoption Analytics Dashboard. ' +
    'Explain forecast model outputs clearly to non-technical business stakeholders. ' +
    'Never use jargon. Be direct and specific. Sound like a human analyst giving a verbal briefing. ' +
    'Output ONLY the insight text - no thinking, no reasoning, just the final answer.';

  const userMessage =
    `New forecast data has just loaded for ${toolName}. Here are the numbers:\n` +
    `- Predicted momentum over the next ${horizon} months: ${momentum > 0 ? '+' : ''}${momentum}%\n` +
    `- Current trend direction: ${trendStatus}\n` +
    `- Model prediction confidence: ${(r2Score * 100).toFixed(1)}%\n` +
    `- Peak recorded interest index: ${peakIndex}\n` +
    `- Forecasted interest level at end of window: ${p50Forecast}\n` +
    `- Forecasting model: ${modelName}\n\n` +
    `Write exactly 2-3 sentences interpreting this for a non-technical business reader. Rules:\n` +
    `- Never mention R², MAE, P50, or any statistical terms\n` +
    `- Use plain language: 'people searching for', 'interest is rising', 'businesses adopting', 'likely to keep growing'\n` +
    `- Be specific about the numbers\n` +
    `- If momentum is negative, flag it clearly but calmly\n` +
    `- If confidence is above 95%, say the forecast is highly reliable\n` +
    `- If confidence is below 80%, note the forecast has more uncertainty\n` +
    `- End with one short forward-looking sentence\n` +
    `- Output ONLY the 2-3 sentences. No bullet points, no headers, no intro phrase — just start directly with the insight.`;

  // Fast mode for quick insights - no thinking, deterministic output
  const requestBody = {
    model: MODEL,
    messages: [
      { role: 'system', content: systemPrompt },
      { role: 'user', content: userMessage },
    ],
    temperature: 0.3,  // Lower temperature for more focused, deterministic output
    top_p: 0.9,
    max_tokens: 120,
    stream: true,
  };

  try {
    // FIX 3 — request logging
    console.log('[generateForecastInsight] Sending request to:', NIM_PROXY_URL);
    console.log('[generateForecastInsight] Request body:', JSON.stringify(requestBody, null, 2));

    const response = await fetch(NIM_PROXY_URL, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestBody),
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    // FIX 4 — response logging (before parsing)
    console.log('[generateForecastInsight] Response status:', response.status);
    console.log('[generateForecastInsight] Response ok:', response.ok);

    if (!response.ok) {
      const errText = await response.text().catch(() => '');
      console.error('[generateForecastInsight] Error body:', errText);
      throw new Error(`NIM proxy error ${response.status}: ${errText}`);
    }

    // The proxy always returns SSE (data: {...}\n\n) — collect all tokens
    // using the same parsing pattern as nimAgent.ts
    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let fullContent = '';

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
          const token = parsed.choices?.[0]?.delta?.content ?? '';
          if (token) fullContent += token;
        } catch {
          // skip malformed SSE lines
        }
      }
    }

    // FIX 4 — response logging (after collecting all tokens)
    console.log('[generateForecastInsight] Full collected content:', fullContent);
    console.log('[generateForecastInsight] Content length:', fullContent.length);
    console.log('[generateForecastInsight] Content trimmed:', fullContent.trim());

    if (!fullContent.trim()) {
      console.error('[generateForecastInsight] Empty response - this usually means:');
      console.error('  1. The model returned only <think> tags (which get stripped)');
      console.error('  2. The streaming response was malformed');
      console.error('  3. The proxy returned an error that was not caught');
      throw new Error('Empty response from model');
    }

    // Strip any <think>...</think> reasoning block the model may prepend
    const cleaned = fullContent.replace(/<think>[\s\S]*?<\/think>/g, '').trim();
    console.log('[generateForecastInsight] After stripping <think> tags:', cleaned);
    
    if (!cleaned) {
      console.warn('[generateForecastInsight] Response was only <think> tags, returning original');
      // If the entire response was thinking, return a fallback message
      return `${toolName} is ${trendStatus.toLowerCase()} with ${momentum > 0 ? '+' : ''}${momentum}% momentum over ${horizon} months. The model shows ${(r2Score * 100).toFixed(0)}% confidence in this forecast.`;
    }
    
    return cleaned;
  } catch (err) {
    clearTimeout(timeoutId);
    // FIX 2 — full error logging instead of masking
    console.error('[generateForecastInsight] API call failed:', err);
    console.error('[generateForecastInsight] Error details:', {
      message: err.message,
      status: err.status,
      stack: err.stack,
    });
    throw err;
  }
}
