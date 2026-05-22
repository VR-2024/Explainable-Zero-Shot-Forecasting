import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Activity, Cpu, Database, HardDrive, RefreshCw, CheckCircle2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';

export const SystemMonitoring: React.FC = () => {
  const [metrics, setMetrics] = useState({
    cpu: 45.2,
    memory: 2048,
    disk: 15360,
    activeModels: 5,
    cacheSize: 256,
    uptime: 3600,
    status: 'Healthy'
  });

  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    const interval = setInterval(() => {
      setMetrics(prev => ({
        ...prev,
        cpu: Math.max(10, Math.min(95, prev.cpu + (Math.random() - 0.5) * 5)),
        memory: Math.max(1024, Math.min(4096, prev.memory + (Math.random() - 0.5) * 100))
      }));
    }, 5000);
    return () => clearInterval(interval);
  }, []);

  const Gauge = ({ value, label, max, icon: Icon, unit }: any) => {
    const percentage = (value / max) * 100;
    const color = percentage > 80 ? 'text-rose-500 stroke-rose-500' : percentage > 60 ? 'text-amber-500 stroke-amber-500' : 'text-accent stroke-accent';
    
    return (
      <motion.div whileHover={{ scale: 1.05 }} className="bg-sidebar p-6 rounded-2xl border border-border shadow-sm flex flex-col items-center">
        <div className="relative w-32 h-32 flex items-center justify-center mb-4">
          <svg className="w-full h-full -rotate-90">
            <circle cx="64" cy="64" r="58" stroke="currentColor" strokeWidth="8" fill="transparent" className="text-muted/20" />
            <motion.circle 
              cx="64" cy="64" r="58" stroke="currentColor" strokeWidth="8" fill="transparent" 
              strokeDasharray={364.4} strokeDashoffset={364.4 - (364.4 * percentage) / 100}
              className={`${color} transition-all duration-1000 ease-in-out`}
            />
          </svg>
          <div className="absolute inset-0 flex flex-col items-center justify-center">
            <Icon className={`w-5 h-5 mb-1 ${color.split(' ')[0]}`} />
            <span className="text-xl font-black tracking-tighter">{Math.round(value)}{unit}</span>
          </div>
        </div>
        <span className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">{label}</span>
      </motion.div>
    );
  };

  return (
    <div className="space-y-8 p-6">
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Gauge value={metrics.cpu} max={100} label="CPU Usage" icon={Cpu} unit="%" />
        <Gauge value={metrics.memory} max={4096} label="Memory Usage" icon={Database} unit="MB" />
        <Gauge value={metrics.disk} max={20480} label="Disk Usage" icon={HardDrive} unit="MB" />
        <Gauge value={metrics.cacheSize} max={1024} label="Cache Size" icon={RefreshCw} unit="MB" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
        <Card className="lg:col-span-2">
          <CardHeader>
            <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Active Inference Models</CardTitle>
          </CardHeader>
          <CardContent className="p-0">
            <div className="overflow-x-auto">
              <table className="w-full text-xs border-collapse">
                <thead>
                  <tr className="bg-muted/50 border-b border-border">
                    <th className="px-6 py-4 text-left font-black text-muted-foreground uppercase tracking-wider">Model Protocol</th>
                    <th className="px-6 py-4 text-center font-black text-muted-foreground uppercase tracking-wider">Status</th>
                    <th className="px-6 py-4 text-center font-black text-muted-foreground uppercase tracking-wider">Load Time</th>
                    <th className="px-6 py-4 text-right font-black text-muted-foreground uppercase tracking-wider">VRAM Footprint</th>
                  </tr>
                </thead>
                <tbody>
                  {[
                    { name: 'Chronos T5-Large', status: 'Active', load: '1.2s', vram: '1.2 GB' },
                    { name: 'XGBoost Hybrid B', status: 'Active', load: '0.4s', vram: '240 MB' },
                    { name: 'ARIMA Hybrid A', status: 'Idle', load: '0.2s', vram: '12 MB' },
                    { name: 'SHAP Explainer', status: 'Active', load: '0.8s', vram: '450 MB' },
                    { name: 'Chronos Base', status: 'Idle', load: '0.6s', vram: '600 MB' },
                  ].map((model, idx) => (
                    <tr key={idx} className="border-b border-border/50 hover:bg-muted/30 transition-colors">
                      <td className="px-6 py-4 font-black uppercase tracking-tighter text-foreground">{model.name}</td>
                      <td className="px-6 py-4 text-center">
                        <span className={`px-2 py-0.5 rounded text-[8px] font-black uppercase tracking-widest border ${
                          model.status === 'Active' ? 'bg-accent/20 text-accent border-accent/30' : 'bg-muted text-muted-foreground border-border'
                        }`}>
                          {model.status}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-center font-mono font-bold text-muted-foreground">{model.load}</td>
                      <td className="px-6 py-4 text-right font-mono font-bold text-foreground">{model.vram}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </CardContent>
        </Card>

        <div className="space-y-6">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">System Health</CardTitle>
              <div className="p-1.5 bg-accent/10 rounded-lg border border-accent/20">
                <CheckCircle2 className="w-4 h-4 text-accent" />
              </div>
            </CardHeader>
            <CardContent>
              <div className="flex items-center justify-between mb-4">
                <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Status</span>
                <span className="text-xl font-black text-accent uppercase tracking-tighter">{metrics.status}</span>
              </div>
              <div className="flex items-center justify-between mb-4">
                <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Uptime</span>
                <span className="text-xl font-black text-foreground uppercase tracking-tighter">
                  {Math.floor(metrics.uptime / 3600)}h {Math.floor((metrics.uptime % 3600) / 60)}m
                </span>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-[10px] font-bold text-muted-foreground uppercase tracking-wider">Response Time</span>
                <span className="text-xl font-black text-accent uppercase tracking-tighter">142ms</span>
              </div>
            </CardContent>
          </Card>

          <Card className="bg-sidebar/50 border-dashed">
            <CardContent className="p-8 flex flex-col items-center justify-center text-center">
              <Activity className="w-10 h-10 text-muted-foreground/30 mb-4" />
              <h4 className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground mb-1">Pulse Monitor</h4>
              <p className="text-[9px] font-bold text-muted-foreground/50 uppercase tracking-widest leading-relaxed">
                Real-time latency spikes are being mitigated by the load distribution protocol.
              </p>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
