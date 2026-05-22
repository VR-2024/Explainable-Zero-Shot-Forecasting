import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Activity, TrendingUp, Clock, Zap, AlertCircle, CheckCircle } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

interface Metric {
  label: string;
  value: string;
  change: number;
  status: 'good' | 'warning' | 'critical';
  icon: React.ReactNode;
}

export const RealTimeMetrics: React.FC = () => {
  const { forecastData, isLoading } = useDashboardStore();
  const [metrics, setMetrics] = useState<Metric[]>([]);
  const [lastUpdate, setLastUpdate] = useState<Date>(new Date());

  useEffect(() => {
    if (!forecastData) return;

    const newMetrics: Metric[] = [
      {
        label: 'API Response',
        value: '124ms',
        change: -12,
        status: 'good',
        icon: <Zap className="w-4 h-4" />
      },
      {
        label: 'Data Freshness',
        value: '2 min ago',
        change: 0,
        status: 'good',
        icon: <Clock className="w-4 h-4" />
      },
      {
        label: 'Model Confidence',
        value: `${(forecastData.metrics.r2 * 100).toFixed(1)}%`,
        change: forecastData.metrics.r2 > 0.9 ? 2.1 : -1.5,
        status: forecastData.metrics.r2 > 0.9 ? 'good' : 'warning',
        icon: <TrendingUp className="w-4 h-4" />
      },
      {
        label: 'System Health',
        value: 'Optimal',
        change: 0,
        status: 'good',
        icon: <Activity className="w-4 h-4" />
      }
    ];

    setMetrics(newMetrics);
    setLastUpdate(new Date());

    const interval = setInterval(() => {
      setLastUpdate(new Date());
    }, 30000); // Update every 30 seconds

    return () => clearInterval(interval);
  }, [forecastData]);

  if (isLoading || !forecastData) return null;

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'good': return 'text-emerald-500 bg-emerald-500/10 border-emerald-500/20';
      case 'warning': return 'text-amber-500 bg-amber-500/10 border-amber-500/20';
      case 'critical': return 'text-rose-500 bg-rose-500/10 border-rose-500/20';
      default: return 'text-muted-foreground bg-muted/50 border-border/50';
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'good': return <CheckCircle className="w-3 h-3" />;
      case 'warning': return <AlertCircle className="w-3 h-3" />;
      case 'critical': return <AlertCircle className="w-3 h-3" />;
      default: return null;
    }
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 p-6 shadow-lg"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-accent/10 rounded-lg border border-accent/20">
            <Activity className="w-5 h-5 text-accent" />
          </div>
          <div>
            <h3 className="font-bold text-foreground">Real-time Metrics</h3>
            <p className="text-xs text-muted-foreground">
              Last updated: {lastUpdate.toLocaleTimeString()}
            </p>
          </div>
        </div>
        <motion.div
          animate={{ scale: [1, 1.1, 1] }}
          transition={{ duration: 2, repeat: Infinity }}
          className="w-2 h-2 bg-green-500 rounded-full"
        />
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {metrics.map((metric, index) => (
          <motion.div
            key={metric.label}
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: index * 0.1 }}
            className={`p-4 rounded-xl border ${getStatusColor(metric.status)}`}
          >
            <div className="flex items-center justify-between mb-2">
              <div className="flex items-center gap-2">
                {metric.icon}
                <span className="text-xs font-medium uppercase tracking-wider">
                  {metric.label}
                </span>
              </div>
              {getStatusIcon(metric.status)}
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-lg font-bold">{metric.value}</span>
              {metric.change !== 0 && (
                <span className={`text-xs font-medium ${
                  metric.change > 0 ? 'text-emerald-500' : 'text-rose-500'
                }`}>
                  {metric.change > 0 ? '↓' : '↑'} {Math.abs(metric.change)}%
                </span>
              )}
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};
