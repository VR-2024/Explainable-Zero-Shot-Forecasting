import { errorHandler } from './middlewares/error.ts';
import ApiError from './utils/ApiError.ts';
import { Hono } from 'hono';
import { cors } from 'hono/cors';
import { secureHeaders } from 'hono/secure-headers';
import { stream } from 'hono/streaming';

const NIM_API_KEY = process.env.NIM_API_KEY || '';
const NIM_BASE_URL = 'https://integrate.api.nvidia.com/v1';

const app = new Hono();

// set security HTTP headers only in production
if (process.env.NODE_ENV === 'production') app.use(secureHeaders());

// enable cors
app.use(cors());

app.get('/', c => {
    return c.text('Server is up and running');
});

app.get('/version.json', c => {
    return c.json({ version: parseInt(process.env.VERSION || '0') });
});

app.get('/health', c => {
    return c.text('OK');
});

// ── NIM proxy — forwards chat completions to NVIDIA API with streaming ────────
app.post('/nim/chat', async c => {
    const body = await c.req.json();

    const nimRes = await fetch(`${NIM_BASE_URL}/chat/completions`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${NIM_API_KEY}`,
        },
        body: JSON.stringify({ ...body, stream: true }),
    });

    if (!nimRes.ok) {
        const err = await nimRes.json().catch(() => ({}));
        return c.json({ error: (err as any).detail || 'NIM API error', status: nimRes.status }, 502);
    }

    // Stream the SSE response straight through to the browser
    return stream(c, async s => {
        const reader = nimRes.body!.getReader();
        while (true) {
            const { done, value } = await reader.read();
            if (done) break;
            await s.write(value);
        }
    }, async (err, s) => {
        console.error('[NIM proxy] stream error:', err);
        await s.close();
    });
});

// Mount auth routes only if auth needs to be implemented
// app.route('/auth', authRoutes);

// send back a 404 error for any unknown api request
app.notFound(() => {
    throw new ApiError(404, 'Not found');
});

// handle error
app.onError((err, c) => {
    return errorHandler(err, c);
});

export default app;
