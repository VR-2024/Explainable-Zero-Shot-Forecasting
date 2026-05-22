import React, { useEffect, useRef, useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Bot, Brain, Code, Loader2, MessageCircle, RefreshCw, Send, TrendingUp, User, WifiOff } from 'lucide-react';
import { chatWithAgent, resetAgentConversation } from '../../services/api';
import { callNimAgentStream, getSuggestions } from '../../services/nimAgent';
import { runLocalAgent } from '../../services/localAgent';
import { useDashboardStore } from '../../store/useDashboardStore';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  reasoning?: string;
  toolCalls?: Array<{ tool: string; arguments: any; result: any }>;
  timestamp: Date;
  source?: 'nim' | 'local' | 'backend';
  streaming?: boolean;
}

export const AgentChat: React.FC<{ agentOffline?: boolean }> = ({ agentOffline = false }) => {
  const { forecastData, keyword, horizon } = useDashboardStore();
  const [messages, setMessages] = useState<Message[]>([]);
  const [nimHistory, setNimHistory] = useState<Array<{ role: string; content: string }>>([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [reasoningMode, setReasoningMode] = useState(true);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const useNim = agentOffline;

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  useEffect(() => {
    setNimHistory([]);
  }, [forecastData?.keyword, forecastData?.meanForecast.length]);

  const sendMessage = async () => {
    if (!input.trim() || loading) return;

    const currentInput = input.trim();
    setInput('');
    setLoading(true);
    setMessages(prev => [
      ...prev,
      { id: Date.now().toString(), role: 'user', content: currentInput, timestamp: new Date() },
    ]);

    try {
      const ctx = { forecastData, keyword, horizon };

      if (!agentOffline) {
        const response = await chatWithAgent(currentInput, reasoningMode);
        setMessages(prev => [
          ...prev,
          {
            id: (Date.now() + 1).toString(),
            role: 'assistant',
            content: response.response,
            reasoning: response.reasoning,
            toolCalls: response.tool_calls,
            timestamp: new Date(),
            source: 'backend',
          },
        ]);
      } else if (useNim) {
        const streamId = (Date.now() + 1).toString();
        let finalReasoning = '';

        setMessages(prev => [
          ...prev,
          {
            id: streamId,
            role: 'assistant',
            content: '',
            reasoning: '',
            timestamp: new Date(),
            source: 'nim',
            streaming: true,
          },
        ]);

        const result = await callNimAgentStream(
          currentInput,
          ctx,
          nimHistory,
          token => {
            setMessages(prev => prev.map(m => (m.id === streamId ? { ...m, content: m.content + token } : m)));
          },
          chunk => {
            finalReasoning += chunk;
            setMessages(prev => prev.map(m => (m.id === streamId ? { ...m, reasoning: finalReasoning } : m)));
          },
        );

        setMessages(prev => prev.map(m => (m.id === streamId ? { ...m, streaming: false } : m)));
        setNimHistory(prev => [
          ...prev,
          { role: 'user', content: currentInput },
          { role: 'assistant', content: result.response },
        ]);
      } else {
        const response = await runLocalAgent(currentInput, ctx);
        setMessages(prev => [
          ...prev,
          {
            id: (Date.now() + 1).toString(),
            role: 'assistant',
            content: response.response,
            reasoning: response.reasoning,
            toolCalls: response.tool_calls,
            timestamp: new Date(),
            source: 'local',
          },
        ]);
      }
    } catch (error: any) {
      setMessages(prev => [
        ...prev,
        {
          id: (Date.now() + 1).toString(),
          role: 'assistant',
          content: `Something went wrong: ${error.message || 'Unknown error'}. Try again or rephrase your question.`,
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
      // Ignore reset errors; local state still clears.
    }
    setMessages([]);
    setNimHistory([]);
  };

  const exampleQueries = getSuggestions(forecastData).slice(0, 6);

  return (
    <div className="flex h-full flex-col bg-background text-foreground">
      <div className="border-b border-border bg-background px-6 py-4">
        <div className="flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="rounded-lg border border-border bg-muted p-2">
              <Bot className="h-5 w-5 text-accent" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <h3 className="text-sm font-semibold">AI Assistant</h3>
                <span className="h-2 w-2 rounded-full bg-green-500" />
              </div>
              <p className="text-xs text-muted-foreground">
                {agentOffline ? 'Nemotron-49B - NIM API' : 'Nemotron-49B - vLLM'}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {agentOffline && (
              <div className="flex items-center gap-1.5 rounded-md border border-green-500/20 bg-green-500/10 px-2.5 py-1">
                <span className="h-1.5 w-1.5 rounded-full bg-green-500" />
                <span className="text-[9px] font-bold uppercase tracking-wider text-green-500">Live</span>
              </div>
            )}
            <button
              onClick={() => setReasoningMode(m => !m)}
              className={`rounded-md border px-3 py-1.5 text-[10px] font-bold uppercase tracking-wider transition-colors ${
                reasoningMode
                  ? 'border-accent bg-accent text-accent-foreground'
                  : 'border-border bg-muted text-muted-foreground hover:text-foreground'
              }`}
            >
              <Brain className="mr-1 inline h-3 w-3" />
              {reasoningMode ? 'Deep' : 'Fast'}
            </button>
            <button
              onClick={handleReset}
              className="rounded-md border border-border bg-muted p-2 text-muted-foreground transition-colors hover:text-foreground"
              title="Reset conversation"
            >
              <RefreshCw className="h-4 w-4" />
            </button>
          </div>
        </div>
      </div>

      <div className="flex-1 space-y-4 overflow-y-auto px-6 py-5">
        {messages.length === 0 && (
          <motion.div initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} className="mx-auto max-w-3xl py-12">
            <h4 className="mb-2 text-center text-2xl font-semibold">How can I help with this forecast?</h4>
            <p className="mx-auto mb-8 max-w-xl text-center text-sm leading-6 text-muted-foreground">
              Ask about drivers, reliability, risks, or what changed in the latest run.
            </p>
            <div className="grid grid-cols-1 gap-2 md:grid-cols-2">
              {exampleQueries.map((q, i) => (
                <motion.button
                  key={q}
                  initial={{ opacity: 0, y: 8 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: i * 0.04 }}
                  whileHover={{ y: -1 }}
                  whileTap={{ scale: 0.99 }}
                  onClick={() => setInput(q)}
                  className="rounded-lg border border-border bg-muted/40 p-3 text-left text-sm font-medium text-foreground transition-colors hover:bg-muted"
                >
                  {q}
                </motion.button>
              ))}
            </div>
          </motion.div>
        )}

        <AnimatePresence initial={false}>
          {messages.map(message => (
            <motion.div
              key={message.id}
              initial={{ opacity: 0, y: 10 }}
              animate={{ opacity: 1, y: 0 }}
              className={`flex gap-3 ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {message.role === 'assistant' && (
                <div className="mt-1 h-fit flex-shrink-0 rounded-lg border border-border bg-muted p-2">
                  <Bot className="h-4 w-4 text-accent" />
                </div>
              )}

              <div className={`flex max-w-[85%] flex-col gap-2 ${message.role === 'user' ? 'items-end' : 'items-start'}`}>
                {message.reasoning && (
                  <div className="w-full rounded-lg border border-border bg-muted/40 p-3">
                    <div className="mb-2 flex items-center gap-2">
                      <Brain className="h-4 w-4 text-accent" />
                      <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">Thinking Process</span>
                    </div>
                    <p className="font-mono text-xs leading-relaxed text-muted-foreground">{message.reasoning}</p>
                  </div>
                )}

                {message.toolCalls && message.toolCalls.length > 0 && (
                  <div className="w-full rounded-lg border border-border bg-muted/40 p-3">
                    <div className="mb-2 flex items-center gap-2">
                      <Code className="h-4 w-4 text-accent" />
                      <span className="text-[10px] font-bold uppercase tracking-wider text-muted-foreground">Actions Performed</span>
                    </div>
                    {message.toolCalls.map((call, i) => (
                      <div key={i} className="flex items-center gap-2 text-xs">
                        <span className="h-1.5 w-1.5 rounded-full bg-accent" />
                        <span className="font-medium text-foreground">{call.tool}</span>
                      </div>
                    ))}
                  </div>
                )}

                <div
                  className={`rounded-xl p-4 shadow-sm ${
                    message.role === 'user'
                      ? 'bg-accent text-accent-foreground'
                      : 'border border-border bg-muted/40 text-foreground'
                  }`}
                >
                  <p className="whitespace-pre-wrap text-sm leading-relaxed">
                    {message.content}
                    {message.streaming && <span className="ml-1 inline-block h-4 w-1.5 animate-pulse rounded-sm bg-accent" />}
                  </p>
                  {!message.streaming && (
                    <div className="mt-2 flex items-center gap-3 text-[10px] opacity-70">
                      <span>{message.timestamp.toLocaleTimeString()}</span>
                      {message.source === 'nim' && <span>Nemotron-49B</span>}
                      {message.source === 'local' && <span>Local</span>}
                    </div>
                  )}
                </div>
              </div>

              {message.role === 'user' && (
                <div className="mt-1 h-fit flex-shrink-0 rounded-lg border border-border bg-muted p-2">
                  <User className="h-4 w-4 text-muted-foreground" />
                </div>
              )}
            </motion.div>
          ))}
        </AnimatePresence>

        {loading && messages[messages.length - 1]?.role !== 'assistant' && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="flex gap-3">
            <div className="rounded-lg border border-border bg-muted p-2">
              <Bot className="h-4 w-4 text-accent" />
            </div>
            <div className="flex items-center gap-3 rounded-xl border border-border bg-muted/40 p-4">
              <Loader2 className="h-4 w-4 animate-spin text-accent" />
              <span className="text-sm font-medium text-muted-foreground">
                {useNim ? 'Nemotron is thinking...' : 'Processing...'}
              </span>
            </div>
          </motion.div>
        )}

        <div ref={messagesEndRef} />
      </div>

      <div className="border-t border-border bg-background p-4">
        {agentOffline && (
          <div className="mb-3 flex items-center gap-2 px-1">
            {forecastData ? (
              <div className="flex items-center gap-2 rounded-md border border-green-500/20 bg-green-500/10 px-3 py-1.5">
                <TrendingUp className="h-3 w-3 text-green-500" />
                <span className="text-[10px] font-bold uppercase tracking-wider text-green-500">
                  Reading {forecastData.keyword} - {forecastData.meanForecast.length}mo forecast
                </span>
              </div>
            ) : (
              <div className="flex items-center gap-2 rounded-md border border-amber-500/20 bg-amber-500/10 px-3 py-1.5">
                <WifiOff className="h-3 w-3 text-amber-500" />
                <span className="text-[10px] font-bold uppercase tracking-wider text-amber-500">
                  No forecast loaded - run one first
                </span>
              </div>
            )}
          </div>
        )}

        <div className="flex gap-3">
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={e => e.key === 'Enter' && !e.shiftKey && sendMessage()}
            placeholder={agentOffline ? 'Ask about your forecast...' : 'Ask the agent...'}
            disabled={loading}
            className="w-full rounded-lg border border-border bg-muted/40 px-4 py-3 text-sm text-foreground placeholder:text-muted-foreground focus:border-accent focus:outline-none focus:ring-2 focus:ring-accent/40 disabled:opacity-50"
          />
          <button
            onClick={sendMessage}
            disabled={loading || !input.trim()}
            className={`flex items-center gap-2 rounded-lg px-4 py-3 font-medium transition-colors ${
              loading || !input.trim()
                ? 'cursor-not-allowed bg-muted text-muted-foreground'
                : 'bg-accent text-accent-foreground hover:bg-accent/90'
            }`}
          >
            {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : <Send className="h-4 w-4" />}
          </button>
        </div>

        <div className="mt-3 flex items-center justify-between px-1 text-xs text-muted-foreground">
          <span className="flex items-center gap-1">
            <MessageCircle className="h-3 w-3" />
            Press Enter to send
          </span>
          <span className="font-mono">{agentOffline ? 'Nemotron-49B - NIM' : reasoningMode ? 'Deep Reasoning' : 'Fast Mode'}</span>
        </div>
      </div>
    </div>
  );
};
