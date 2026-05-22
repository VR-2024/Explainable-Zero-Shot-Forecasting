import React from 'react';
import { motion } from 'framer-motion';
import createPlotlyComponentFactory from 'react-plotly.js/factory';
import Plotly from 'plotly.js-dist-min';
import { MOCK_ATTENTION } from '../../data/mockData';
import { Info, HelpCircle } from 'lucide-react';

const Plot = ((createPlotlyComponentFactory as any).default?.default || (createPlotlyComponentFactory as any).default || createPlotlyComponentFactory)(Plotly);

export const XAIHeatmap: React.FC = () => {
  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6 }}
      className="flex flex-col h-full bg-background rounded-xl border border-border shadow-sm overflow-hidden group"
    >
      <div className="px-6 py-4 border-b border-border flex justify-between items-center bg-secondary/20">
        <div>
          <h3 className="text-lg font-bold text-foreground flex items-center gap-2">
            Layer 1: Attention Heatmap
            <HelpCircle className="w-4 h-4 text-muted-foreground cursor-help" />
          </h3>
          <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold">Chronos T5-Large Transformer Heads</p>
        </div>
        <div className="text-right">
          <span className="text-[10px] px-2 py-1 bg-secondary text-secondary-foreground rounded uppercase font-bold">L=24, H=8</span>
        </div>
      </div>
      <div className="flex-1 min-h-[550px] relative">
        {/* Animated grid overlay for tech feel */}
        <div className="absolute inset-0 bg-[linear-gradient(rgba(124,58,237,0.05)_1px,transparent_1px),linear-gradient(90deg,rgba(124,58,237,0.05)_1px,transparent_1px)] bg-[size:40px_40px] pointer-events-none opacity-20" />
        
        <Plot
          data={[{
            z: MOCK_ATTENTION.weights,
            x: MOCK_ATTENTION.timesteps,
            y: MOCK_ATTENTION.heads,
            type: 'heatmap',
            colorscale: 'Viridis',
            showscale: true,
            colorbar: {
              thickness: 10,
              len: 0.8,
              tickfont: { color: '#94a3b8', size: 12 }
            },
            hovertemplate: 'Head: %{y}<br>Timestep: %{x}<br>Weight: %{z:.3f}<extra></extra>'
          }]}
          layout={{
            autosize: true,
            margin: { l: 80, r: 20, t: 30, b: 60 },
            xaxis: {
              title: 'Historical Timesteps (Lags)',
              titlefont: { size: 12, color: '#94a3b8' },
              tickfont: { color: '#94a3b8', size: 12 }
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
      <div className="p-4 bg-secondary/30 border-t border-border">
        <div className="flex items-start gap-3">
          <Info className="w-4 h-4 text-primary mt-0.5 shrink-0" />
          <p className="text-xs text-foreground leading-relaxed">
            High intensity areas indicate timesteps the transformer prioritized for the current zero-shot forecast. 
            Vertical bands often align with structural breaks or major AI news events.
          </p>
        </div>
      </div>
    </motion.div>
  );
};
