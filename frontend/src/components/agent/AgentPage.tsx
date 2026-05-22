import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Bot, Brain, ChevronRight, Clock, Code, Loader2, MessageCircle, RefreshCw, Send, TrendingUp, User, WifiOff, Zap } from 'lucide-react';
import { chatWithAgent, resetAgentConversation } from '../../services/api';
import { callNimAgentStream, getSuggestions } from '../../services/nimAgent';
import { useDashboardStore } from '../../store/useDashboardStore';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  reasoning?: string;
  toolCalls?: Array<{ tool: string; arguments: any; result: any }>;
  timestamp: Date;
  source?: 'nim' | 'backend';
  streaming?: boolean;
}

const ICON_MAP = [TrendingUp, Brain, Zap, ChevronRight, MessageCircle, Clock];

const renderChatText = (text: string) =>
  text.split('\n').map((line, lineIndex) => (
    <React.Fragment key={lineIndex}>
      {line.split(/(\*\*[^*]+\*\*)/g).map((part, partIndex) =>
        part.startsWith('**') && part.endsWith('**') ? (
          <strong key={partIndex}>{part.slice(2, -2)}</strong>
        ) : (
          <React.Fragment key={partIndex}>{part}</React.Fragment>
        ),
      )}
      {lineIndex < text.split('\n').length - 1 && <br />}
    </React.Fragment>
  ));

export const AgentPage: React.FC<{ agentOffline?: boolean }> = ({ agentOffline = true }) => {
  const { forecastData, keyword, horizon } = useDashboardStore();
  const [messages, setMessages] = useState<Message[]>([]);
  const [nimHistory, setNimHistory] = useState<Array<{ role: string; content: string }>>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [reasoningMode, setReasoningMode] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    setNimHistory([]);
  }, [forecastData?.keyword]);

  const send = async (text?: string) => {
    const msg = (text ?? input).trim();
    if (!msg || loading) return;

    setMessages(prev => [...prev, { id: Date.now().toString(), role: 'user', content: msg, timestamp: new Date() }]);
    setInput('');
    setLoading(true);

    try {
      const ctx = { forecastData, keyword, horizon };
      if (!agentOffline) {
        const res = await chatWithAgent(msg, reasoningMode);
        setMessages(prev => [
          ...prev,
          {
            id: (Date.now() + 1).toString(),
            role: 'assistant',
            content: res.response,
            reasoning: res.reasoning,
            toolCalls: res.tool_calls,
            timestamp: new Date(),
            source: 'backend',
          },
        ]);
      } else {
        const sid = (Date.now() + 1).toString();
        let finalReasoning = '';
        setMessages(prev => [
          ...prev,
          { id: sid, role: 'assistant', content: '', reasoning: '', timestamp: new Date(), source: 'nim', streaming: true },
        ]);

        const result = await callNimAgentStream(
          msg,
          ctx,
          nimHistory,
          token => setMessages(prev => prev.map(m => (m.id === sid ? { ...m, content: m.content + token } : m))),
          chunk => {
            finalReasoning += chunk;
            setMessages(prev => prev.map(m => (m.id === sid ? { ...m, reasoning: finalReasoning } : m)));
          },
        );

        setMessages(prev => prev.map(m => (m.id === sid ? { ...m, streaming: false } : m)));
        setNimHistory(prev => [...prev, { role: 'user', content: msg }, { role: 'assistant', content: result.response }]);
      }
    } catch (err: any) {
      setMessages(prev => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `Something went wrong: ${err.message || 'Unknown error'}.`,
          timestamp: new Date(),
        },
      ]);
    } finally {
      setLoading(false);
      inputRef.current?.focus();
    }
  };

  const handleReset = async () => {
    try {
      if (!agentOffline) await resetAgentConversation();
    } catch {
      // ignore
    }
    setMessages([]);
    setNimHistory([]);
  };

  const suggestions = getSuggestions(forecastData);

  return (
    <div className="flex h-full flex-col bg-background text-foreground">
      <div className="flex flex-shrink-0 items-center justify-between border-b border-border bg-background px-6 py-4">
        <div className="flex items-center gap-3">
          <div className="rounded-lg border border-border bg-muted p-2.5">
            <Bot className="h-5 w-5 text-accent" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base font-semibold">AI Assistant</h2>
              <span className="h-2 w-2 rounded-full bg-green-500" />
            </div>
            <p className="text-xs text-muted-foreground">Nemotron-49B - NIM API - Live</p>
          </div>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setReasoningMode(m => !m)}
            className={`flex items-center gap-1.5 rounded-md border px-3 py-1.5 text-xs font-bold uppercase tracking-wider transition-colors ${
              reasoningMode
                ? 'border-accent bg-accent text-accent-foreground'
                : 'border-border bg-muted text-muted-foreground hover:text-foreground'
            }`}
          >
            <Brain className="h-3.5 w-3.5" />
            {reasoningMode ? 'Deep' : 'Fast'}
          </button>
          {messages.length > 0 && (
            <button
              onClick={handleReset}
              className="flex items-center gap-1.5 rounded-md border border-border bg-muted px-3 py-1.5 text-xs font-medium text-muted-foreground transition-colors hover:text-foreground"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              Clear
            </button>
          )}
        </div>
      </div>

      {forecastData && (
        <div className="flex-shrink-0 border-b border-border/40 bg-muted/20 px-6 py-2">
          <div className="flex flex-wrap items-center gap-2 text-xs text-muted-foreground">
            <TrendingUp className="h-3.5 w-3.5 text-green-500" />
            <span>Context:</span>
            <span className="font-semibold text-foreground">{forecastData.keyword}</span>
            <span>-</span>
            <span>{forecastData.meanForecast.length}-month forecast</span>
            <span>-</span>
            <span>MAE {forecastData.metrics.mae.toFixed(4)}</span>
            <span>-</span>
            <span>R² {forecastData.metrics.r2.toFixed(3)}</span>
          </div>
        </div>
      )}

      <div className="flex-1 space-y-6 overflow-y-auto px-6 py-6">
        {messages.length === 0 && (
          <motion.div initial={{ opacity: 0, y: 16 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-3xl">
            <div className="mb-8 text-center">
              <h3 className="mb-2 text-2xl font-semibold">How can I help with this forecast?</h3>
              <p className="mx-auto max-w-lg text-sm leading-6 text-muted-foreground">
                Ask about the trend, model confidence, risks, or what the numbers mean in plain English 🙂
              </p>
            </div>

            <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
              {suggestions.map((text, i) => {
                const Icon = ICON_MAP[i % ICON_MAP.length];
                return (
                  <motion.button
                    key={text}
                    initial={{ opacity: 0, y: 10 }}
                    animate={{ opacity: 1, y: 0 }}
                    transition={{ delay: i * 0.04 }}
                    whileHover={{ y: -1 }}
                    whileTap={{ scale: 0.99 }}
                    onClick={() => send(text)}
                    className="flex items-start gap-3 rounded-lg border border-border bg-muted/40 p-4 text-left transition-colors hover:bg-muted"
                  >
                    <div className="flex-shrink-0 rounded-md border border-border bg-background p-2">
                      <Icon className="h-4 w-4 text-accent" />
                    </div>
                    <span className="text-sm font-medium leading-snug text-foreground/90">{text}</span>
                  </motion.button>
                );
              })}
            </div>
          </motion.div>
        )}

        <AnimatePresence initial={false}>
          {messages.map(msg => (
            <motion.div
              key={msg.id}
              initial={{ opacity: 0, y: 12 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex max-w-4xl gap-3 ${msg.role === 'user' ? 'ml-auto flex-row-reverse' : 'mr-auto'}`}
            >
              <div className="mt-1 flex-shrink-0">
                <div className="flex h-8 w-8 items-center justify-center rounded-lg border border-border bg-muted">
                  {msg.role === 'assistant' ? <Bot className="h-4 w-4 text-accent" /> : <User className="h-4 w-4 text-muted-foreground" />}
                </div>
              </div>

              <div className={`flex min-w-0 flex-col gap-2 ${msg.role === 'user' ? 'items-end' : 'items-start'}`} style={{ maxWidth: '75%' }}>
                {msg.reasoning && (
                  <div className="w-full rounded-lg border border-border bg-muted/40 p-3">
                    <div className="mb-1.5 flex items-center gap-1.5">
                      <Brain className="h-3.5 w-3.5 text-accent" />
                      <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">Thinking</span>
                    </div>
                    <p className="font-mono text-xs leading-relaxed text-muted-foreground">{msg.reasoning}</p>
                  </div>
                )}

                {msg.toolCalls && msg.toolCalls.length > 0 && (
                  <div className="w-full rounded-lg border border-border bg-muted/40 p-3">
                    <div className="mb-1.5 flex items-center gap-1.5">
                      <Code className="h-3.5 w-3.5 text-accent" />
                      <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">Actions</span>
                    </div>
                    {msg.toolCalls.map((c, i) => (
                      <div key={i} className="flex items-center gap-2 text-xs text-muted-foreground">
                        <span className="h-1.5 w-1.5 flex-shrink-0 rounded-full bg-accent" />
                        {c.tool}
                      </div>
                    ))}
                  </div>
                )}

                <div
                  className={`rounded-2xl px-4 py-3 shadow-sm ${
                    msg.role === 'user'
                      ? 'rounded-tr-sm bg-accent text-accent-foreground'
                      : 'rounded-tl-sm border border-border/60 bg-card text-foreground'
                  }`}
                >
                  <p className="whitespace-pre-wrap text-sm leading-relaxed">
                    {renderChatText(msg.content)}
                    {msg.streaming && <span className="ml-1 inline-block h-4 w-1.5 animate-pulse rounded-sm bg-accent align-middle" />}
                  </p>
                  {!msg.streaming && (
                    <div className={`mt-1.5 flex items-center gap-2 text-[10px] ${msg.role === 'user' ? 'justify-end text-accent-foreground/70' : 'text-muted-foreground'}`}>
                      <span>{msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}</span>
                      {msg.source === 'nim' && <span className="rounded-full bg-accent/10 px-1.5 py-0.5 text-accent">Nemotron-49B</span>}
                    </div>
                  )}
                </div>
              </div>
            </motion.div>
          ))}
        </AnimatePresence>

        {loading && messages[messages.length - 1]?.role !== 'assistant' && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mr-auto flex max-w-4xl gap-3">
            <div className="mt-1 flex h-8 w-8 flex-shrink-0 items-center justify-center rounded-lg border border-border bg-muted">
              <Bot className="h-4 w-4 text-accent" />
            </div>
            <div className="flex items-center gap-2 rounded-2xl rounded-tl-sm border border-border/60 bg-card px-4 py-3">
              <Loader2 className="h-4 w-4 animate-spin text-accent" />
              <span className="text-sm text-muted-foreground">Nemotron is typing...</span>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="flex-shrink-0 border-t border-border bg-background/95 px-6 py-4">
        {!forecastData && (
          <div className="mb-3 flex items-center gap-2 px-1">
            <WifiOff className="h-3.5 w-3.5 text-amber-400" />
            <span className="text-xs text-muted-foreground">No forecast loaded - run one from the Forecast tab first.</span>
          </div>
        )}

        <div className="flex items-end gap-3">
          <textarea
            ref={inputRef}
            rows={1}
            value={input}
            onChange={e => {
              setInput(e.target.value);
              e.target.style.height = 'auto';
              e.target.style.height = `${Math.min(e.target.scrollHeight, 120)}px`;
            }}
            onKeyDown={e => {
              if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                send();
              }
            }}
            placeholder="Message the assistant..."
            disabled={loading}
            className="min-h-12 max-h-[120px] w-full resize-none rounded-2xl border border-border/60 bg-muted/40 px-4 py-3 text-sm leading-relaxed placeholder:text-muted-foreground transition-all focus:border-accent/60 focus:outline-none focus:ring-2 focus:ring-accent/30 disabled:opacity-50"
          />
          <button
            onClick={() => send()}
            disabled={loading || !input.trim()}
            className={`flex h-12 w-12 flex-shrink-0 items-center justify-center rounded-2xl transition-colors ${
              loading || !input.trim()
                ? 'cursor-not-allowed bg-muted text-muted-foreground'
                : 'bg-accent text-accent-foreground hover:bg-accent/90'
            }`}
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </button>
        </div>

        <div className="mt-2 flex items-center justify-between px-1 text-[11px] text-muted-foreground">
          <span className="flex items-center gap-1">
            <MessageCircle className="h-3 w-3" />
            Enter to send - Shift+Enter for new line
          </span>
          <span>{agentOffline ? '🟢 Nemotron-49B via NIM' : reasoningMode ? '🧠 Deep Reasoning' : '⚡ Fast Mode'}</span>
        </div>
      </div>
    </div>
  );
};
