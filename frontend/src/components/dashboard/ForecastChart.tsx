import React, { useEffect, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import createPlotlyComponentFactory from 'react-plotly.js/factory';
import Plotly from 'plotly.js-dist-min';
import { useDashboardStore } from '../../store/useDashboardStore';
import { Card, CardContent } from '../ui/card';
import { Loader2, Table, TrendingUp, TrendingDown, Activity, Target, Zap, Sparkles } from 'lucide-react';

const Plot = ((createPlotlyComponentFactory as any).default?.default || (createPlotlyComponentFactory as any).default || createPlotlyComponentFactory)(Plotly);

const EV_COLORS = ['#8B5CF6', '#3B82F6', '#10B981', '#F59E0B', '#EF4444'];
const EV_SHAPES = ['circle', 'diamond', 'square', 'triangle-up', 'star'];

export const ForecastChart: React.FC = () => {
  const { forecastData, isLoading, keyword, horizon, dataset, startYear, endYear } = useDashboardStore();
  const [showTable, setShowTable] = useState(false);
  const [dark, setDark] = useState(true);

  useEffect(() => {
    const sync = () => setDark(document.documentElement.classList.contains('dark'));
    sync();
    const obs = new MutationObserver(sync);
    obs.observe(document.documentElement, { attributes: true, attributeFilter: ['class'] });
    return () => obs.disconnect();
  }, []);

  if (isLoading) {
    return (
      <Card className="h-[500px] flex flex-col items-center justify-center">
        <Loader2 className="w-10 h-10 text-accent animate-spin mb-3" />
        <p className="text-muted-foreground text-xs font-bold uppercase tracking-widest">Calibrating Chronos engines...</p>
      </Card>
    );
  }

  if (!forecastData) return null;

  const { historical, meanForecast, quantiles, events, metrics } = forecastData;
  const grid = dark ? 'rgba(139, 92, 246, 0.1)' : 'rgba(139, 92, 246, 0.08)';
  const tick = dark ? '#A78BFA' : '#6B7280';
  const histCol = dark ? '#8B5CF6' : '#7C3AED';
  const foreCol = dark ? '#10B981' : '#059669';
  const bandFill = dark ? 'rgba(139, 92, 246, 0.15)' : 'rgba(139, 92, 246, 0.1)';
  const sepCol = dark ? 'rgba(139, 92, 246, 0.3)' : 'rgba(139, 92, 246, 0.25)';
  const lastHist = historical[historical.length - 1]?.date;

  const traces = [
    { x: meanForecast.map(d => d.date), y: quantiles.p90.map(d => d.value), type: 'scatter', mode: 'lines', line: { width: 0 }, showlegend: false, hoverinfo: 'skip' },
    { x: meanForecast.map(d => d.date), y: quantiles.p10.map(d => d.value), type: 'scatter', mode: 'lines', name: 'P10–P90 Band', line: { width: 0 }, fill: 'tonexty', fillcolor: bandFill, hoverinfo: 'skip' },
    { x: historical.map(d => d.date), y: historical.map(d => d.value), type: 'scatter', mode: 'lines', name: 'Historical', line: { color: histCol, width: 2.5, shape: 'spline' }, hovertemplate: '<b>%{x}</b><br>Index: %{y:.3f}<extra></extra>' },
    { x: meanForecast.map(d => d.date), y: meanForecast.map(d => d.value), type: 'scatter', mode: 'lines', name: 'P50 Forecast', line: { color: foreCol, width: 2.5, dash: 'dash', shape: 'spline' }, hovertemplate: '<b>%{x}</b><br>Forecast: %{y:.3f}<extra></extra>' },
    ...events.map((ev, i) => ({
      x: [ev.date],
      y: [historical.find(d => d.date === ev.date)?.value ?? meanForecast[0]?.value ?? 0.5],
      type: 'scatter', mode: 'markers', name: ev.title,
      marker: { symbol: EV_SHAPES[i % 5], size: 11, color: EV_COLORS[i % 5], line: { color: dark ? '#1e293b' : '#fff', width: 1.5 } },
      hovertemplate: `<b>${ev.title}</b><br>${ev.date}<br>Attribution: ${(ev.attribution * 100).toFixed(0)}%<extra></extra>`,
    })),
  ];

  const chartLayout = {
    autosize: true,
    margin: { l: 60, r: 25, t: 15, b: 55 },
    showlegend: true,
    legend: { 
      orientation: 'h', 
      y: -0.18, 
      x: 0.5, 
      xanchor: 'center', 
      font: { size: 12, color: tick }, 
      bgcolor: 'rgba(0,0,0,0)',
      bordercolor: 'rgba(139, 92, 246, 0.2)',
      borderwidth: 1,
      itemwidth: 30
    },
    xaxis: { 
      title: { text: `Timeline · ${dataset} API`, font: { size: 12, color: tick }, standoff: 8 }, 
      gridcolor: grid, 
      zeroline: false, 
      tickfont: { color: tick, size: 11 }, 
      tickformat: '%b %y',
      showline: true,
      linecolor: sepCol,
      linewidth: 2
    },
    yaxis: { 
      title: { text: 'Interest Index (0–1)', font: { size: 12, color: tick }, standoff: 8 }, 
      gridcolor: grid, 
      zeroline: false, 
      tickfont: { color: tick, size: 11 }, 
      range: [0, 1.1], 
      tickformat: '.2f',
      showline: true,
      linecolor: sepCol,
      linewidth: 2
    },
    paper_bgcolor: 'rgba(0,0,0,0)', 
    plot_bgcolor: dark ? 'rgba(17, 24, 39, 0.5)' : 'rgba(249, 250, 251, 0.8)',
    hovermode: 'x unified',
    font: { family: 'Inter, sans-serif', color: tick },
    shapes: [{ 
      type: 'line', 
      x0: lastHist, 
      x1: lastHist, 
      y0: 0, 
      y1: 1, 
      yref: 'paper', 
      line: { color: sepCol, width: 3, dash: 'dot' }
    }],
    hoverlabel: {
      bgcolor: dark ? 'rgba(17, 24, 39, 0.95)' : 'rgba(255, 255, 255, 0.95)',
      bordercolor: 'rgba(139, 92, 246, 0.3)',
      font: { size: 12 }
    }
  };

  if (isLoading) {
    return (
      <Card className="h-[500px] flex flex-col items-center justify-center">
        <Loader2 className="w-10 h-10 text-accent animate-spin mb-3" />
        <p className="text-muted-foreground text-xs font-bold uppercase tracking-widest">Calibrating Chronos engines...</p>
      </Card>
    );
  }

  if (!forecastData) return null;

  if (!forecastData) return null;
  const first = meanForecast[0];
  const last  = meanForecast[meanForecast.length - 1];
  const peak  = meanForecast.reduce((a, b) => a.value > b.value ? a : b);
  const growth = ((last.value - first.value) / first.value * 100);
  const up = growth > 0.5, dn = growth < -0.5;

  const kpis = [
    { label: 'Peak Index', value: `${(peak.value * 100).toFixed(0)}`, sub: peak.date, icon: Target, color: 'text-violet-600' },
    { label: 'P50 Forecast', value: `~${last.value.toFixed(2)}`, sub: last.date, icon: Activity, color: 'text-blue-600' },
    { label: `${horizon}m Change`, value: `${up ? '+' : ''}${growth.toFixed(1)}%`, sub: up ? 'Growing' : dn ? 'Declining' : 'Stable', icon: up ? TrendingUp : TrendingDown, color: up ? 'text-emerald-600' : dn ? 'text-rose-600' : 'text-gray-600' },
    { label: 'Model', value: '710M', sub: 'Chronos T5-Large', icon: Zap, color: 'text-purple-600' },
    { label: 'R²', value: metrics.r2.toFixed(3), sub: `MAE ${metrics.mae.toFixed(4)}`, icon: Sparkles, color: 'text-amber-600' },
  ];

  return (
    <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.6 }} className="space-y-8">
      {/* Main Chart Card */}
      <Card className="overflow-hidden border-0 shadow-2xl bg-white dark:bg-gray-900">
        {/* Enhanced Header */}
        <div className="relative overflow-hidden">
          {/* Animated gradient background */}
          <div className="absolute inset-0 bg-gradient-to-r from-violet-600 via-purple-600 to-indigo-600 opacity-10" />
          <motion.div
            animate={{ 
              backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
            }}
            transition={{ duration: 8, repeat: Infinity, ease: 'linear' }}
            className="absolute inset-0 bg-gradient-to-r from-transparent via-violet-500/20 to-transparent"
            style={{ backgroundSize: '200% 200%' }}
          />
          
          <div className="relative px-8 py-6 border-b border-violet-200 dark:border-violet-700">
            <div className="flex items-center justify-between gap-6">
              <div className="flex-1">
                <div className="flex items-center gap-4 flex-wrap mb-3">
                  <motion.div
                    className="px-3 py-1.5 bg-accent text-accent-foreground rounded-lg font-black text-sm shadow-sm"
                  >
                    {keyword}
                  </motion.div>
                  <span className="font-bold text-2xl text-gray-900 dark:text-white">Adoption Trends</span>
                  <div className="flex items-center gap-2 px-3 py-1.5 bg-muted border border-border rounded-lg">
                    <Sparkles className="w-4 h-4 text-accent" />
                    <span className="text-[11px] font-bold text-foreground">Chronos T5</span>
                  </div>
                  <div className="px-3 py-1.5 bg-muted border border-border text-foreground rounded-lg text-[11px] font-bold">
                    {horizon}m Window
                  </div>
                  <div className={`px-3 py-1.5 rounded-lg border text-[11px] font-bold ${
                    forecastData.runMode === 'cached'
                      ? 'bg-blue-500/10 text-blue-500 border-blue-500/30'
                      : forecastData.runMode === 'offline_fallback'
                      ? 'bg-amber-500/10 text-amber-500 border-amber-500/30'
                      : 'bg-emerald-500/10 text-emerald-500 border-emerald-500/30'
                  }`}>
                    {forecastData.runMode === 'cached' ? 'Cached Result' : forecastData.runMode === 'offline_fallback' ? 'Fallback Data' : 'Live Pipeline'}
                  </div>
                </div>
                <p className="text-sm text-gray-600 dark:text-gray-400 flex items-center gap-2">
                  <Activity className="w-4 h-4 text-violet-600" />
                  MinMax-scaled interest [0–1] · <b>{startYear}-{endYear}</b> · {dataset} API
                </p>
              </div>
              <motion.button 
                whileHover={{ scale: 1.05 }} 
                whileTap={{ scale: 0.95 }}
                onClick={() => setShowTable(v => !v)} 
                className="flex items-center gap-2 px-4 py-2.5 text-sm font-bold text-violet-700 dark:text-violet-300 bg-violet-100 dark:bg-violet-900 rounded-xl border border-violet-200 dark:border-violet-700 transition-all shadow-lg hover:shadow-xl"
              >
                <Table className="w-4 h-4" />
                {showTable ? 'Hide Data' : 'Show Data'}
              </motion.button>
            </div>
          </div>
        </div>

        {/* Enhanced KPI Strip */}
        <div className="grid grid-cols-5 divide-x divide-violet-200 dark:divide-violet-700 border-b border-violet-200 dark:border-violet-700 bg-gradient-to-r from-gray-50 via-violet-50 to-purple-50 dark:from-gray-800 dark:via-violet-900/20 dark:to-purple-900/20">
          {kpis.map((k, i) => (
            <motion.div 
              key={i} 
              initial={{ opacity: 0, y: 30 }}
              animate={{ opacity: 1, y: 0 }}
              transition={{ delay: i * 0.15, type: 'spring' }}
              whileHover={{ 
                backgroundColor: 'rgba(139, 92, 246, 0.08)',
                transform: 'translateY(-2px)'
              }}
              className="px-6 py-4 relative group cursor-pointer"
            >
              <div className="flex items-center gap-2 mb-2">
                <motion.div
                  animate={{ rotate: [0, 360] }}
                  transition={{ duration: 20, repeat: Infinity, ease: 'linear' }}
                  className="p-1.5 rounded-lg bg-white dark:bg-gray-800 shadow-sm"
                >
                  <k.icon className={`w-4 h-4 ${k.color}`} />
                </motion.div>
                <div className="text-[10px] font-black uppercase tracking-wider text-gray-600 dark:text-gray-400">{k.label}</div>
              </div>
              <motion.div 
                initial={{ scale: 0.8 }}
                animate={{ scale: 1 }}
                transition={{ delay: i * 0.15 + 0.3, type: 'spring' }}
                className={`text-2xl font-black leading-none ${k.color} mb-1`}
              >
                {k.value}
              </motion.div>
              <div className="text-[10px] text-gray-500 dark:text-gray-400 truncate">{k.sub}</div>
              
              {/* Enhanced hover effect */}
              <motion.div
                initial={{ opacity: 0 }}
                whileHover={{ opacity: 1 }}
                className="absolute inset-0 bg-gradient-to-r from-violet-500/5 to-purple-500/5 pointer-events-none rounded-lg"
              />
            </motion.div>
          ))}
        </div>

        {/* Enhanced Main Chart */}
        <div className="p-6 bg-gradient-to-br from-white to-gray-50 dark:from-gray-900 dark:to-gray-800">
          <div style={{ height: 450 }} className="rounded-xl overflow-hidden shadow-inner">
            <Plot key={`main-${keyword}-${horizon}`} data={traces} layout={chartLayout} config={{ displayModeBar: false, responsive: true }} style={{ width: '100%', height: '100%' }} />
          </div>
        </div>

        {/* Enhanced Footnote */}
        <div className="px-8 py-4 border-t border-violet-200 dark:border-violet-700 bg-gradient-to-r from-violet-50 to-purple-50 dark:from-violet-900/20 dark:to-purple-900/20">
          <div className="flex items-start gap-3">
            <motion.div
              animate={{ scale: [1, 1.2, 1] }}
              transition={{ duration: 2, repeat: Infinity }}
              className="w-2 h-2 bg-violet-600 rounded-full mt-1 flex-shrink-0"
            />
            <p className="text-sm text-gray-600 dark:text-gray-400">
              <b>Dotted line</b> = history/forecast boundary. <b>Shaded region</b> = P10–P90 confidence interval (80%). 
              <b>Wider bands</b> = higher uncertainty at longer horizons.
            </p>
          </div>
        </div>
      </Card>

      {/* Enhanced Benchmark Bar Chart */}
      <Card className="overflow-hidden border-0 shadow-2xl bg-white dark:bg-gray-900">
        <div className="relative overflow-hidden">
          {/* Animated gradient background */}
          <div className="absolute inset-0 bg-gradient-to-r from-violet-600 via-purple-600 to-indigo-600 opacity-10" />
          <motion.div
            animate={{ 
              backgroundPosition: ['0% 50%', '100% 50%', '0% 50%'],
            }}
            transition={{ duration: 10, repeat: Infinity, ease: 'linear' }}
            className="absolute inset-0 bg-gradient-to-r from-transparent via-purple-500/20 to-transparent"
            style={{ backgroundSize: '200% 200%' }}
          />
          
          <div className="relative px-8 py-5 border-b border-violet-200 dark:border-violet-700">
            <div className="flex items-center justify-between gap-6">
              <div className="flex items-center gap-4">
                <motion.div
                  animate={{ scale: [1, 1.1, 1], rotate: [0, 5, -5, 0] }}
                  transition={{ duration: 4, repeat: Infinity }}
                  className="p-3 bg-gradient-to-br from-violet-600 to-purple-600 rounded-xl shadow-xl"
                >
                  <Target className="w-5 h-5 text-white" />
                </motion.div>
                <div>
                  <div className="text-[11px] font-black uppercase tracking-wider text-gray-600 dark:text-gray-400 flex items-center gap-2">
                    <motion.div
                      animate={{ scale: [1, 1.5, 1] }}
                      transition={{ duration: 2, repeat: Infinity }}
                      className="w-2 h-2 bg-violet-600 rounded-full"
                    />
                    Benchmark · {horizon}-Month Horizon
                  </div>
                  <div className="text-lg font-black text-gray-900 dark:text-white">Model Comparison — MAE <span className="text-violet-600">(lower is better)</span></div>
                </div>
              </div>
              <motion.div
                animate={{ scale: [1, 1.05, 1] }}
                transition={{ duration: 3, repeat: Infinity }}
                className="flex items-center gap-2 px-3 py-1.5 bg-gradient-to-r from-emerald-500 to-green-600 rounded-full text-white text-[10px] font-bold shadow-lg"
              >
                <TrendingUp className="w-3 h-3" />
                Chronos Models
              </motion.div>
            </div>
          </div>
        </div>
        
        <div className="p-6 bg-gradient-to-br from-white to-gray-50 dark:from-gray-900 dark:to-gray-800">
          <div style={{ height: 220 }} className="rounded-xl overflow-hidden shadow-inner">
            <Plot
              key={`bench-${keyword}-${horizon}`}
              data={[{
                x: ['ARIMA', 'Prophet', 'LSTM', 'Transformer', 'XGBoost', 'Chronos Base', 'Chronos+ARIMA', 'Chronos+XGBoost'],
                y: [0.2358, 0.3060, 0.2204, 0.2214, 0.2206, metrics.mae, 0.0192, 0.0196],
                type: 'bar',
                marker: { 
                  color: [
                    'rgba(107, 114, 128, 0.6)', 
                    'rgba(107, 114, 128, 0.6)', 
                    'rgba(107, 114, 128, 0.6)', 
                    'rgba(107, 114, 128, 0.6)', 
                    'rgba(107, 114, 128, 0.6)', 
                    dark ? '#8B5CF6' : '#7C3AED', 
                    dark ? '#10B981' : '#059669', 
                    dark ? '#F59E0B' : '#D97706'
                  ],
                  line: {
                    color: [
                      'rgba(107, 114, 128, 0.8)',
                      'rgba(107, 114, 128, 0.8)',
                      'rgba(107, 114, 128, 0.8)',
                      'rgba(107, 114, 128, 0.8)',
                      'rgba(107, 114, 128, 0.8)',
                      dark ? '#A78BFA' : '#8B5CF6',
                      dark ? '#34D399' : '#10B981',
                      dark ? '#FCD34D' : '#F59E0B'
                    ],
                    width: 2
                  }
                },
                hovertemplate: '<b>%{x}</b><br>MAE: %{y:.4f}<extra></extra>',
              }]}
              layout={{
                autosize: true, 
                margin: { l: 60, r: 25, t: 20, b: 60 },
                paper_bgcolor: 'rgba(0,0,0,0)', 
                plot_bgcolor: 'rgba(0,0,0,0)',
                xaxis: { 
                  tickfont: { size: 11, color: dark ? '#A78BFA' : '#6B7280', family: 'Inter, sans-serif' }, 
                  gridcolor: 'rgba(0,0,0,0)',
                  showline: true,
                  linecolor: dark ? 'rgba(139, 92, 246, 0.3)' : 'rgba(139, 92, 246, 0.2)',
                  linewidth: 1
                },
                yaxis: { 
                  title: { 
                    text: 'MAE (Mean Absolute Error)', 
                    font: { size: 11, color: dark ? '#A78BFA' : '#6B7280', family: 'Inter, sans-serif' }
                  }, 
                  tickfont: { size: 11, color: dark ? '#A78BFA' : '#6B7280' }, 
                  gridcolor: dark ? 'rgba(139, 92, 246, 0.1)' : 'rgba(139, 92, 246, 0.08)',
                  showline: true,
                  linecolor: dark ? 'rgba(139, 92, 246, 0.3)' : 'rgba(139, 92, 246, 0.2)',
                  linewidth: 1,
                  zeroline: true,
                  zerolinecolor: dark ? 'rgba(139, 92, 246, 0.2)' : 'rgba(139, 92, 246, 0.15)',
                  zerolinewidth: 1
                },
                bargap: 0.2, 
                font: { family: 'Inter, sans-serif' },
                hoverlabel: {
                  bgcolor: dark ? 'rgba(17, 24, 39, 0.95)' : 'rgba(255, 255, 255, 0.95)',
                  bordercolor: 'rgba(139, 92, 246, 0.3)',
                  font: { size: 11, color: dark ? '#fff' : '#1f2937' }
                }
              }}
              config={{ displayModeBar: false, responsive: true }}
              style={{ width: '100%', height: '100%' }}
            />
          </div>
        </div>
      </Card>

      {/* Data table */}
      <AnimatePresence>
        {showTable && (
          <motion.div initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} className="overflow-hidden">
            <Card>
              <CardContent className="p-0 overflow-auto max-h-64 no-scrollbar">
                <table className="w-full text-xs border-collapse">
                  <thead>
                    <tr className="bg-muted/60 border-b border-border sticky top-0">
                      {['Month', 'P50', 'P10', 'P90', 'Confidence'].map(h => (
                        <th key={h} className="px-4 py-2.5 text-left font-black text-muted-foreground uppercase tracking-widest text-[10px]">{h}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {meanForecast.map((m, i) => (
                      <tr key={i} className="border-b border-border/40 hover:bg-muted/20 transition-colors">
                        <td className="px-4 py-2 font-mono font-bold text-foreground">{m.date}</td>
                        <td className="px-4 py-2 font-black text-accent">{m.value.toFixed(3)}</td>
                        <td className="px-4 py-2 font-mono text-muted-foreground">{(quantiles.p10[i]?.value ?? m.value - 0.05).toFixed(3)}</td>
                        <td className="px-4 py-2 font-mono text-muted-foreground">{(quantiles.p90[i]?.value ?? m.value + 0.05).toFixed(3)}</td>
                        <td className="px-4 py-2"><span className="text-[9px] font-black px-1.5 py-0.5 rounded bg-accent/10 text-accent border border-accent/20 uppercase">{metrics.r2 > 0.95 ? 'High' : 'Medium'}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </CardContent>
            </Card>
          </motion.div>
        )}
      </AnimatePresence>
    </motion.div>
  );
};

