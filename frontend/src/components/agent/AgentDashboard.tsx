import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Bot, Activity, Zap, Brain, CheckCircle2, AlertCircle, Loader2 } from 'lucide-react';
import { checkAgentHealth, getAgentCapabilities } from '../../services/api';
import { AgentChat } from './AgentChat';

export const AgentDashboard: React.FC = () => {
  const [health, setHealth] = useState<any>(null);
  const [capabilities, setCapabilities] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [offline, setOffline] = useState(false);

  useEffect(() => {
    loadAgentInfo();
  }, []);

  const loadAgentInfo = async () => {
    setLoading(true);
    setOffline(false);
    try {
      const [healthData, capData] = await Promise.all([
        checkAgentHealth(),
        getAgentCapabilities()
      ]);
      setHealth(healthData);
      setCapabilities(capData);
    } catch (error) {
      console.error('Failed to load agent info:', error);
      setOffline(true);
      setHealth({ status: 'offline' });
      setCapabilities({
        capabilities: { reasoning: true, tool_calling: true, context_length: 128000, languages: Array(8) },
        available_tools: []
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-96">
        <Loader2 className="w-8 h-8 animate-spin text-accent" />
      </div>
    );
  }

  return (
    <div className="space-y-8 p-6">
      {offline && (
        <motion.div
          initial={{ opacity: 0, y: -10 }}
          animate={{ opacity: 1, y: 0 }}
          className="flex items-center gap-3 p-4 bg-destructive/10 border border-destructive/30 rounded-xl text-sm"
        >
          <AlertCircle className="w-5 h-5 text-destructive shrink-0" />
          <div className="flex-1">
            <span className="font-bold text-destructive">Agent backend offline.</span>
            <span className="text-muted-foreground ml-2">
              Start the API server with{' '}
              <code className="bg-muted px-1 rounded text-xs">python api_server.py</code>{' '}
              and ensure vLLM is running on port 5000.
            </span>
          </div>
          <button
            onClick={loadAgentInfo}
            className="px-3 py-1.5 bg-muted hover:bg-muted/80 rounded-lg text-xs font-bold transition-colors"
          >
            Retry
          </button>
        </motion.div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-accent/10 rounded-lg border border-accent/20">
              {health?.status === 'healthy' ? (
                <CheckCircle2 className="w-5 h-5 text-accent" />
              ) : (
                <AlertCircle className="w-5 h-5 text-destructive" />
              )}
            </div>
            <span className={`text-[10px] font-black uppercase tracking-widest px-2 py-1 rounded ${
              health?.status === 'healthy' ? 'bg-accent/20 text-accent' : 'bg-destructive/20 text-destructive'
            }`}>
              {health?.status || 'Unknown'}
            </span>
          </div>
          <h4 className="text-sm font-black uppercase tracking-wider text-muted-foreground mb-1">Agent Status</h4>
          <p className="text-2xl font-black text-foreground">
            {health?.status === 'healthy' ? 'Online' : 'Offline'}
          </p>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }} className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-primary/10 rounded-lg border border-primary/20">
              <Brain className="w-5 h-5 text-primary" />
            </div>
            <span className="text-[10px] font-black uppercase tracking-widest px-2 py-1 rounded bg-primary/20 text-primary">Active</span>
          </div>
          <h4 className="text-sm font-black uppercase tracking-wider text-muted-foreground mb-1">Reasoning Mode</h4>
          <p className="text-2xl font-black text-foreground">Deep Think</p>
        </motion.div>

        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.2 }} className="metric-card">
          <div className="flex items-center justify-between mb-4">
            <div className="p-2 bg-accent/10 rounded-lg border border-accent/20">
              <Zap className="w-5 h-5 text-accent" />
            </div>
            <span className="text-[10px] font-black uppercase tracking-widest px-2 py-1 rounded bg-accent/20 text-accent">Ready</span>
          </div>
          <h4 className="text-sm font-black uppercase tracking-wider text-muted-foreground mb-1">Available Tools</h4>
          <p className="text-2xl font-black text-foreground">{capabilities?.available_tools?.length || 0}</p>
        </motion.div>
      </div>

      <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.3 }} className="h-[600px]">
        <AgentChat agentOffline={offline} />
      </motion.div>

      {capabilities && (
        <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.4 }} className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="p-6 bg-sidebar rounded-xl border border-border">
            <h4 className="text-sm font-black uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-2">
              <Bot className="w-4 h-4 text-accent" />
              Model Capabilities
            </h4>
            <div className="space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-xs text-muted-foreground">Reasoning</span>
                <span className="text-xs font-bold text-accent">{capabilities.capabilities.reasoning ? '✓ Enabled' : '✗ Disabled'}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-muted-foreground">Tool Calling</span>
                <span className="text-xs font-bold text-accent">{capabilities.capabilities.tool_calling ? '✓ Enabled' : '✗ Disabled'}</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-muted-foreground">Context Length</span>
                <span className="text-xs font-bold text-foreground">{(capabilities.capabilities.context_length / 1000).toFixed(0)}K tokens</span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-xs text-muted-foreground">Languages</span>
                <span className="text-xs font-bold text-foreground">{capabilities.capabilities.languages?.length || 0}</span>
              </div>
            </div>
          </div>

          <div className="p-6 bg-sidebar rounded-xl border border-border">
            <h4 className="text-sm font-black uppercase tracking-wider text-muted-foreground mb-4 flex items-center gap-2">
              <Activity className="w-4 h-4 text-accent" />
              Available Tools
            </h4>
            {capabilities.available_tools?.length === 0 ? (
              <p className="text-xs text-muted-foreground">Tools load when the agent backend is online.</p>
            ) : (
              <div className="space-y-2 max-h-48 overflow-y-auto no-scrollbar">
                {capabilities.available_tools.map((tool: any, i: number) => (
                  <div key={i} className="flex items-start gap-2 p-2 bg-muted/50 rounded-lg">
                    <div className="w-2 h-2 bg-accent rounded-full mt-1.5" />
                    <div className="flex-1">
                      <div className="text-xs font-bold text-foreground">{tool.name}</div>
                      <div className="text-[10px] text-muted-foreground">{tool.description}</div>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
        </motion.div>
      )}
    </div>
  );
};
