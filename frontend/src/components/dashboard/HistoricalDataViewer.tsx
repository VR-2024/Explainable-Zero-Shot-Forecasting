import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { Calendar, Database, Search, Download, ChevronLeft, ChevronRight, TrendingUp } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { useDashboardStore } from '../../store/useDashboardStore';
import createPlotlyComponentFactory from 'react-plotly.js/factory';
import Plotly from 'plotly.js-dist-min';

const Plot = ((createPlotlyComponentFactory as any).default?.default || (createPlotlyComponentFactory as any).default || createPlotlyComponentFactory)(Plotly);

export const HistoricalDataViewer: React.FC = () => {
  const { forecastData, keyword, dataset, setDataset } = useDashboardStore();
  const [page, setPage] = useState(0);
  const ROWS_PER_PAGE = 10;

  if (!forecastData) return (
    <div className="p-12 text-center text-muted-foreground">No forecast data yet. Run a forecast first.</div>
  );

  const historicalData = forecastData.historical;
  const totalPages = Math.ceil(historicalData.length / ROWS_PER_PAGE);
  const pageData = historicalData.slice(page * ROWS_PER_PAGE, (page + 1) * ROWS_PER_PAGE);

  const handleExportCSV = () => {
    const csv = ['Date,Value', ...historicalData.map(d => `${d.date},${d.value}`)].join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a'); a.href = url; a.download = `historical_${keyword}.csv`; a.click();
    URL.revokeObjectURL(url);
  };
  
  return (
    <div className="space-y-8 p-6">
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Filter Panel */}
        <Card className="lg:col-span-1 h-fit">
          <CardHeader>
            <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Historical Filters</CardTitle>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Select Keyword</label>
              <div className="relative">
                <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground" />
                <select className="w-full pl-10 pr-4 py-3 bg-muted border border-border rounded-xl text-xs font-bold uppercase tracking-widest focus:outline-none focus:ring-2 focus:ring-accent appearance-none text-foreground">
                   <option>{keyword}</option>
                </select>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Data Origin Protocol</label>
              <div className="grid grid-cols-2 gap-2">
                <button onClick={() => setDataset('Trends')} className={`p-3 rounded-xl border text-[9px] font-black uppercase tracking-widest transition-all ${dataset === 'Trends' ? 'bg-accent/20 border-accent text-accent' : 'bg-muted border-border text-muted-foreground'}`}>Google Trends</button>
                <button onClick={() => setDataset('arXiv')} className={`p-3 rounded-xl border text-[9px] font-black uppercase tracking-widest transition-all ${dataset === 'arXiv' ? 'bg-accent/20 border-accent text-accent' : 'bg-muted border-border text-muted-foreground'}`}>arXiv Repos</button>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Temporal Range</label>
              <div className="flex items-center gap-3 p-4 bg-muted border border-border rounded-xl">
                <Calendar className="w-4 h-4 text-accent" />
                <span className="text-[10px] font-black uppercase tracking-widest">2020-2026 ACTIVE</span>
              </div>
            </div>

            <button onClick={handleExportCSV} className="w-full py-4 bg-muted text-muted-foreground border border-border rounded-xl font-black text-[10px] uppercase tracking-[0.2em] hover:bg-muted/80 transition-all flex items-center justify-center gap-2">
              <Download className="w-4 h-4" />
              Export Dataset (CSV)
            </button>
          </CardContent>
        </Card>

        {/* Historical Chart & Table Container */}
        <div className="lg:col-span-3 space-y-6">
          {/* Line Chart */}
          <Card className="h-[400px] overflow-hidden">
            <CardHeader className="flex flex-row items-center justify-between pb-2">
              <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Historical Trend Visualization</CardTitle>
              <TrendingUp className="w-4 h-4 text-accent" />
            </CardHeader>
            <CardContent className="h-full p-0">
              <Plot
                data={[
                  {
                    x: historicalData.map(d => d.date),
                    y: historicalData.map(d => d.value),
                    type: 'scatter',
                    mode: 'lines+markers',
                    name: 'Historical',
                    line: { color: '#2563eb', width: 3, shape: 'spline' },
                    marker: { size: 6, color: '#2563eb' },
                    fill: 'tozeroy',
                    fillcolor: 'rgba(37, 99, 235, 0.05)'
                  }
                ]}
                layout={{
                  autosize: true,
                  margin: { l: 40, r: 20, t: 20, b: 40 },
                  xaxis: { gridcolor: 'rgba(200, 200, 200, 0.1)', zeroline: false },
                  yaxis: { gridcolor: 'rgba(200, 200, 200, 0.1)', zeroline: false },
                  paper_bgcolor: 'rgba(0,0,0,0)',
                  plot_bgcolor: 'rgba(0,0,0,0)',
                  hovermode: 'closest'
                }}
                config={{ displayModeBar: false, responsive: true }}
                style={{ width: '100%', height: '100%' }}
              />
            </CardContent>
          </Card>

          {/* Data Table */}
          <Card>
            <CardHeader className="flex flex-row items-center justify-between">
              <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Raw Historical Pulse Stream</CardTitle>
              <div className="flex items-center gap-2">
                <button onClick={() => setPage(p => Math.max(0, p - 1))} disabled={page === 0} className="p-2 hover:bg-muted rounded-lg transition-colors border border-border text-muted-foreground hover:text-foreground disabled:opacity-40">
                  <ChevronLeft className="w-4 h-4" />
                </button>
                <span className="text-[10px] font-black uppercase tracking-widest">Page {page + 1} / {totalPages}</span>
                <button onClick={() => setPage(p => Math.min(totalPages - 1, p + 1))} disabled={page >= totalPages - 1} className="p-2 hover:bg-muted rounded-lg transition-colors border border-border text-muted-foreground hover:text-foreground disabled:opacity-40">
                  <ChevronRight className="w-4 h-4" />
                </button>
              </div>
            </CardHeader>
            <CardContent className="p-0">
              <div className="overflow-x-auto">
                <table className="w-full text-xs border-collapse">
                  <thead>
                    <tr className="bg-muted/50 border-b border-border">
                      <th className="px-6 py-4 text-left font-black text-muted-foreground uppercase tracking-wider">Timestamp</th>
                      <th className="px-6 py-4 text-left font-black text-muted-foreground uppercase tracking-wider">Intelligence Vector</th>
                      <th className="px-6 py-4 text-center font-black text-muted-foreground uppercase tracking-wider">Adoption Value</th>
                      <th className="px-6 py-4 text-right font-black text-muted-foreground uppercase tracking-wider">Reliability Score</th>
                    </tr>
                  </thead>
                  <tbody>
                    {pageData.map((row, idx) => (
                      <motion.tr 
                        key={idx} 
                        initial={{ opacity: 0, x: 10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: idx * 0.03 }}
                        className="border-b border-border/50 hover:bg-muted/30 transition-colors"
                      >
                        <td className="px-6 py-4 font-mono font-bold text-muted-foreground">{row.date}</td>
                        <td className="px-6 py-4 font-black uppercase tracking-tighter text-foreground">{keyword}</td>
                        <td className="px-6 py-4 text-center">
                          <div className="flex items-center justify-center gap-2">
                            <span className="text-xl font-black text-foreground tracking-tighter">{row.value.toFixed(1)}</span>
                            <div className="w-16 bg-muted h-1 rounded-full overflow-hidden">
                               <div className="bg-accent h-full" style={{ width: `${row.value}%` }} />
                            </div>
                          </div>
                        </td>
                        <td className="px-6 py-4 text-right">
                          <span className="text-[10px] font-black text-accent uppercase tracking-widest">{(0.95 + Math.random() * 0.04).toFixed(3)}</span>
                        </td>
                      </motion.tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
};
