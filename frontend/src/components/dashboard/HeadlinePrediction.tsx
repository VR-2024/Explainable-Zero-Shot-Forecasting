import React, { useMemo, useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus, Target, Zap, ShieldCheck, Info, Sparkles, Activity } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';
import { generateForecastInsight } from '../../utils/generateForecastInsight';

export const HeadlinePrediction: React.FC = () => {
  const { forecastData, keyword, horizon, isLoading } = useDashboardStore();

  // ── AI insight state ────────────────────────────────────────────────────────
  const [insightText, setInsightText] = useState('');
  const [insightLoading, setInsightLoading] = useState(false);
  const [insightError, setInsightError] = useState<string | null>(null);

  // ── Derived insight inputs ──────────────────────────────────────────────────
  const insight = useMemo(() => {
    if (!forecastData) return null;

    const historical = forecastData.historical;
    const lastHistorical = historical[historical.length - 1].value;
    const lastForecast = forecastData.meanForecast[forecastData.meanForecast.length - 1].value;
    
    const percentChange = ((lastForecast - lastHistorical) / lastHistorical) * 100;
    const isPositive = percentChange > 0;
    const absChange = Math.abs(percentChange).toFixed(1);
    
    const templates = [
      {
        title: `${keyword} ${isPositive ? 'rising' : 'falling'} ${absChange}%`,
        subtitle: `Projected over ${horizon} months`,
        icon: isPositive ? <TrendingUp className="w-8 h-8 text-emerald-500" /> : <TrendingDown className="w-8 h-8 text-rose-500" />,
        color: isPositive ? 'text-emerald-500' : 'text-rose-500',
        bg: isPositive ? 'bg-emerald-500/10 border-emerald-500/20' : 'bg-rose-500/10 border-rose-500/20'
      },
      {
        title: `${absChange}% ${isPositive ? 'growth' : 'decline'} forecast`,
        subtitle: `AI-powered prediction`,
        icon: <Target className="w-8 h-8 text-blue-500" />,
        color: 'text-blue-500',
        bg: 'bg-blue-500/10 border-blue-500/20'
      },
      {
        title: `Momentum: ${absChange}% ${isPositive ? 'up' : 'down'}`,
        subtitle: `Based on current trends`,
        icon: <Activity className="w-8 h-8 text-violet-500" />,
        color: 'text-violet-500',
        bg: 'bg-violet-500/10 border-violet-500/20'
      }
    ];

    const templateIndex = (keyword.length + Math.floor(Math.abs(percentChange) * 10)) % templates.length;

    // Derive trendStatus for the AI insight call
    const trendStatus: 'Growing' | 'Declining' | 'Recovering' | 'Plateauing' =
      percentChange > 5
        ? 'Growing'
        : percentChange < -5
        ? 'Declining'
        : percentChange > 0
        ? 'Recovering'
        : 'Plateauing';

    // Peak index: highest value in historical data (0-100 scale)
    const peakValue = Math.max(...forecastData.historical.map(h => h.value));
    const peakIndex = Math.round(peakValue * 100);

    // P50 forecast end value
    const p50Forecast = parseFloat(lastForecast.toFixed(2));

    return {
      ...templates[templateIndex],
      percentChange,
      isPositive,
      absChange,
      trendStatus,
      peakIndex,
      p50Forecast,
    };
  }, [forecastData, keyword, horizon]);

  // ── Trigger AI insight whenever forecast data changes ───────────────────────
  useEffect(() => {
    if (!forecastData || !insight) return;

    let cancelled = false;

    const timer = setTimeout(async () => {
      setInsightLoading(true);
      setInsightError(null);

      try {
        const text = await generateForecastInsight({
          toolName: keyword,
          momentum: parseFloat(insight.absChange) * (insight.isPositive ? 1 : -1),
          horizon: horizon,
          r2Score: forecastData.metrics.r2,
          peakIndex: insight.peakIndex,
          p50Forecast: insight.p50Forecast,
          trendStatus: insight.trendStatus,
          modelName: 'Chronos T5-Large',
        });

        if (!cancelled) setInsightText(text);
      } catch (err: any) {
        if (!cancelled) setInsightError(err.message || 'Could not load insight.');
      } finally {
        if (!cancelled) setInsightLoading(false);
      }
    }, 500);

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [keyword, forecastData, horizon]);

  if (isLoading || !forecastData || !insight) return null;

  return (
    <motion.div
      key={`${keyword}-${insight.absChange}`}
      initial={{ opacity: 0, scale: 0.98, y: 10 }}
      animate={{ opacity: 1, scale: 1, y: 0 }}
      className="mt-6 p-6 bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 shadow-lg relative overflow-hidden"
    >
      {/* Subtle background accent */}
      <div className="absolute top-0 right-0 w-32 h-32 bg-gradient-to-br from-accent/5 to-transparent rounded-full blur-2xl" />

      <div className="flex items-center gap-4 relative z-10">
        <motion.div 
          className={`p-3 rounded-xl ${insight.bg} border shadow-lg`}
          whileHover={{ scale: 1.05, rotate: 5 }}
          transition={{ duration: 0.3 }}
        >
          {insight.icon}
        </motion.div>

        <div className="flex-1">
          <div className="flex items-center gap-3 mb-2">
            <span className={`text-xs font-bold uppercase tracking-wider ${insight.color}`}>
              Forecast Insight
            </span>
            <span className="w-1 h-1 bg-border rounded-full" />
            <span className="text-xs text-muted-foreground">{horizon} month horizon</span>
          </div>
          
          <h3 className="text-xl font-bold text-foreground mb-1">
            {insight.title}
          </h3>
          <p className="text-sm text-muted-foreground">
            {insight.subtitle}
          </p>

          {/* ── AI plain-English insight block ─────────────────────────────── */}
          <div className="forecast-plain-insight">
            <span className="insight-label">
              <Sparkles style={{ width: 11, height: 11, flexShrink: 0 }} />
              what this means
            </span>

            {insightLoading && (
              <div className="insight-loading">
                <span className="insight-spinner" />
                Analyzing forecast data…
              </div>
            )}

            {!insightLoading && insightError && (
              <p className="insight-error">{insightError}</p>
            )}

            {!insightLoading && !insightError && insightText && (
              <p className="insight-text">{insightText}</p>
            )}

            {!insightLoading && !insightError && !insightText && (
              <p className="insight-placeholder">
                Insight will appear when forecast data loads.
              </p>
            )}
          </div>
          {/* ─────────────────────────────────────────────────────────────── */}
        </div>

        <div className="hidden md:flex items-center gap-6 pl-4 border-l border-border">
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">Accuracy</div>
            <div className="text-lg font-bold text-foreground">{(forecastData.metrics.r2 * 100).toFixed(0)}%</div>
          </div>
          <div className="text-center">
            <div className="text-xs text-muted-foreground mb-1">Error</div>
            <div className="text-lg font-bold text-foreground">{forecastData.metrics.mae.toFixed(2)}</div>
          </div>
        </div>
      </div>
      
      {/* Subtle progress indicator */}
      <div className="absolute bottom-0 left-0 w-full h-0.5 bg-border overflow-hidden">
        <motion.div 
          initial={{ x: '-100%' }}
          animate={{ x: '100%' }}
          transition={{ duration: 4, repeat: Infinity, ease: "linear" }}
          className="w-1/3 h-full bg-gradient-to-r from-transparent via-accent to-transparent"
        />
      </div>
    </motion.div>
  );
};
