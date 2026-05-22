import React from 'react';
import { motion } from 'framer-motion';
import { Play, History, BarChart2, Download, PlusCircle, Bot } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

export const QuickActionsPanel: React.FC = () => {
  const { fetchForecast, forecastData } = useDashboardStore();

  const handleExport = () => {
    if (!forecastData) { alert('No forecast data to export. Run a forecast first.'); return; }
    const csv = [
      'Date,Value',
      ...forecastData.historical.map(d => `${d.date},${d.value}`),
      '---Forecast---',
      ...forecastData.meanForecast.map(d => `${d.date},${d.value}`)
    ].join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = `forecast_${forecastData.keyword}.csv`; a.click();
    URL.revokeObjectURL(url);
  };

  const actions = [
    { label: 'Run New Forecast', icon: Play, color: 'bg-accent text-accent-foreground', hover: 'hover:bg-accent/90', onClick: () => fetchForecast() },
    { label: 'View Historical Data', icon: History, color: 'bg-primary text-primary-foreground', hover: 'hover:bg-primary/90', onClick: () => { window.location.hash = '#history'; } },
    { label: 'Compare Models', icon: BarChart2, color: 'bg-muted text-muted-foreground', hover: 'hover:bg-muted/90', onClick: () => { window.location.hash = '#comparison'; } },
    { label: 'Export Results', icon: Download, color: 'bg-muted text-muted-foreground', hover: 'hover:bg-muted/90', onClick: handleExport },
    { label: 'AI Agent', icon: Bot, color: 'bg-muted text-muted-foreground', hover: 'hover:bg-accent/20 hover:text-accent', onClick: () => { const btn = document.querySelector('[title="Open AI Agent"]') as HTMLElement; btn?.click(); } },
  ];

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 p-6 shadow-lg"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <PlusCircle className="w-4 h-4 text-accent" />
          <h3 className="text-xs font-black uppercase tracking-wider text-muted-foreground">Quick Actions</h3>
        </div>
      </div>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
        {actions.map((action, i) => (
          <motion.button
            key={i}
            whileHover={{ y: -2, scale: 1.02 }}
            whileTap={{ scale: 0.98 }}
            className={`flex items-center justify-center gap-3 p-4 rounded-xl font-bold text-xs uppercase tracking-wider transition-all shadow-sm ${action.color} ${action.hover}`}
            onClick={action.onClick}
          >
            <action.icon className="w-4 h-4" />
            {action.label}
          </motion.button>
        ))}
      </div>
    </motion.div>
  );
};
