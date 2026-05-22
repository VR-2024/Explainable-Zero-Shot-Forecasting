import React from 'react';
import { motion } from 'framer-motion';
import createPlotlyComponentFactory from 'react-plotly.js/factory';
import Plotly from 'plotly.js-dist-min';
import { MOCK_SHAP } from '../../data/mockData';
import { Layers, Info, Filter } from 'lucide-react';

const Plot = ((createPlotlyComponentFactory as any).default?.default || (createPlotlyComponentFactory as any).default || createPlotlyComponentFactory)(Plotly);

export const XAISHAP: React.FC = () => {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.2 }}
      className="flex flex-col h-full bg-background rounded-xl border border-border shadow-sm overflow-hidden group"
    >
      <div className="px-6 py-4 border-b border-border flex justify-between items-center bg-secondary/20">
        <div>
          <h3 className="text-lg font-bold text-foreground flex items-center gap-2">
            Layer 2: Window-SHAP (W=12)
            <Layers className="w-4 h-4 text-accent" />
          </h3>
          <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Feature Attribution Analysis</p>
        </div>
        <button className="flex items-center gap-1.5 px-2.5 py-1.5 bg-secondary text-secondary-foreground rounded-md text-xs font-bold transition-colors hover:bg-muted border border-transparent hover:border-border">
          <Filter className="w-3.5 h-3.5" />
          Filter Features
        </button>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 flex-1 min-h-[550px] relative">
        {/* Animated grid overlay for tech feel */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(124,58,237,0.03)_1px,transparent_1px),linear-gradient(90deg,rgba(124,58,237,0.03)_1px,transparent_1px)] bg-[size:30px_30px] pointer-events-none opacity-20" />
        
        <div className="border-r border-border relative">
          <Plot
            data={[{
              x: MOCK_SHAP.values,
              y: MOCK_SHAP.features,
              type: 'bar',
              orientation: 'h',
              marker: {
                color: MOCK_SHAP.values.map(v => v > 0 ? '#14b8a6' : '#f43f5e'),
                width: 0.8
              },
              hovertemplate: '<b>%{y}</b><br>SHAP Value: %{x:.3f}<extra></extra>'
            }]}
            layout={{
              autosize: true,
              margin: { l: 100, r: 20, t: 30, b: 50 },
              xaxis: {
                title: 'Impact on Forecast (SHAP Value)',
                titlefont: { size: 12, color: '#94a3b8' },
                tickfont: { color: '#94a3b8', size: 12 },
                zeroline: true,
                zerolinecolor: '#cbd5e1'
              },
              yaxis: {
                tickfont: { color: '#94a3b8', size: 12 }
              },
              paper_bgcolor: 'rgba(0,0,0,0)',
              plot_bgcolor: 'rgba(0,0,0,0)',
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%', height: '100%' }}
          />
        </div>
        
        <div className="bg-secondary/10 relative">
          <Plot
            data={[{
              x: MOCK_SHAP.importance,
              y: MOCK_SHAP.features,
              type: 'scatter',
              mode: 'markers',
              marker: {
                size: MOCK_SHAP.importance.map(i => i * 60),
                color: '#7c3aed',
                opacity: 0.7,
                line: { color: '#8b5cf6', width: 1.5 }
              },
              hovertemplate: '<b>%{y}</b><br>Global Importance: %{x:.3f}<extra></extra>'
            }]}
            layout={{
              autosize: true,
              margin: { l: 100, r: 40, t: 30, b: 50 },
              xaxis: {
                title: 'Global Feature Importance',
                titlefont: { size: 12, color: '#94a3b8' },
                tickfont: { color: '#94a3b8', size: 12 },
                range: [0, 0.45]
              },
              yaxis: {
                showticklabels: false,
                gridcolor: 'rgba(200, 200, 200, 0.05)'
              },
              paper_bgcolor: 'rgba(0,0,0,0)',
              plot_bgcolor: 'rgba(0,0,0,0)',
            }}
            config={{ displayModeBar: false, responsive: true }}
            style={{ width: '100%', height: '100%' }}
          />
        </div>
      </div>
      
      <div className="p-4 bg-secondary/30 border-t border-border">
        <div className="flex items-start gap-3">
          <Info className="w-4 h-4 text-primary mt-0.5 shrink-0" />
          <p className="text-xs text-foreground leading-relaxed">
            Window-SHAP decomposes the forecast into additive feature contributions. 
            Positive teal bars indicate features driving adoption up, while red bars indicate dampening factors. 
            The bubbles on the right show global importance across all horizons.
          </p>
        </div>
      </div>
    </motion.div>
  );
};
