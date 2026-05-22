import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Play, Calendar, Clock, Database, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle } from '../ui/card';
import { useDashboardStore } from '../../store/useDashboardStore';

const STAGES = [
  'Data Ingestion',
  'Preprocessing',
  'Baseline Models',
  'Chronos Core',
  'Hybrid Correction',
  'XAI Pipeline',
  'Evaluation'
];

export const ForecastRunner: React.FC = () => {
  const { keyword, horizon, dataset, startYear, endYear, includeXai, forecastData, setDateRange, setIncludeXai, fetchForecast, isLoading, progress, currentStage, error } = useDashboardStore();
  const [isCompleted, setIsCompleted] = useState(false);

  const currentStageIndex = Math.max(
    0,
    STAGES.findIndex(stage => currentStage.toLowerCase().includes(stage.toLowerCase()))
  );

  const startForecast = async () => {
    setIsCompleted(false);
    await fetchForecast();
    setIsCompleted(!useDashboardStore.getState().error);
  };

  return (
    <div className="space-y-8 p-6">
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        {/* Configuration Form */}
        <Card className="h-fit border-border/80 shadow-sm">
          <CardHeader>
            <div className="flex items-center justify-between gap-3">
              <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Model Protocol Configuration</CardTitle>
              {forecastData && (
                <span className={`px-2.5 py-1 rounded border text-[9px] font-black uppercase tracking-widest ${
                  forecastData.runMode === 'cached'
                    ? 'bg-blue-500/10 text-blue-500 border-blue-500/30'
                    : forecastData.runMode === 'offline_fallback'
                    ? 'bg-amber-500/10 text-amber-500 border-amber-500/30'
                    : 'bg-emerald-500/10 text-emerald-500 border-emerald-500/30'
                }`}>
                  {forecastData.runMode === 'cached' ? 'Cached Result' : forecastData.runMode === 'offline_fallback' ? 'Fallback Data' : 'Live Pipeline'}
                </span>
              )}
            </div>
          </CardHeader>
          <CardContent className="space-y-6">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Active Keyword</label>
                <div className="flex items-center gap-3 p-3.5 bg-muted/70 border border-border rounded-lg">
                  <Database className="w-4 h-4 text-accent" />
                  <span className="text-xs font-bold uppercase tracking-widest truncate">{keyword}</span>
                </div>
              </div>
              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Forecast Horizon</label>
                <div className="flex items-center gap-3 p-3.5 bg-muted/70 border border-border rounded-lg">
                  <Clock className="w-4 h-4 text-accent" />
                  <span className="text-xs font-bold uppercase tracking-widest">{horizon} Months</span>
                </div>
              </div>
            </div>

            <div className="space-y-2">
              <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Intelligence Source</label>
              <div className="flex items-center gap-3 p-3.5 bg-muted/70 border border-border rounded-lg">
                <Calendar className="w-4 h-4 text-accent" />
                <span className="text-xs font-bold uppercase tracking-widest">{dataset} Intelligence Protocol</span>
              </div>
            </div>

            <div className="grid grid-cols-2 gap-4">
              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">Start Year</label>
                <input
                  type="number"
                  min={2015}
                  max={endYear}
                  value={startYear}
                  onChange={(e) => setDateRange(Number(e.target.value), endYear)}
                  className="w-full p-3.5 bg-muted/70 border border-border rounded-lg text-xs font-bold uppercase tracking-widest text-foreground focus:outline-none focus:ring-2 focus:ring-accent/60 focus:border-accent transition-colors"
                />
              </div>
              <div className="space-y-2">
                <label className="text-[10px] font-black uppercase tracking-widest text-muted-foreground">End Year</label>
                <input
                  type="number"
                  min={startYear}
                  max={new Date().getFullYear()}
                  value={endYear}
                  onChange={(e) => setDateRange(startYear, Number(e.target.value))}
                  className="w-full p-3.5 bg-muted/70 border border-border rounded-lg text-xs font-bold uppercase tracking-widest text-foreground focus:outline-none focus:ring-2 focus:ring-accent/60 focus:border-accent transition-colors"
                />
              </div>
            </div>

            <div className="p-4 bg-accent/5 rounded-lg border border-accent/20">
              <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest leading-relaxed">
                The Chronos-T5 transformer architecture will be initialized with a zero-shot parameter set. 
                Hybrid residual corrections (XGBoost/ARIMA) will be applied after the core inference stage.
              </p>
            </div>

            <label className="flex items-center justify-between gap-4 p-3.5 bg-muted/50 border border-border rounded-lg cursor-pointer">
              <span>
                <span className="block text-[10px] font-black uppercase tracking-widest text-foreground">XAI Analysis</span>
                <span className="block text-[9px] font-bold uppercase tracking-widest text-muted-foreground">Enable for full explanations, disable for faster runs</span>
              </span>
              <input
                type="checkbox"
                checked={includeXai}
                onChange={(e) => setIncludeXai(e.target.checked)}
                className="h-4 w-4 accent-accent"
              />
            </label>

            <motion.button
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
              disabled={isLoading}
              onClick={startForecast}
              className={`w-full py-4 flex items-center justify-center gap-3 rounded-lg font-black text-sm uppercase tracking-[0.2em] shadow-lg transition-all ${
                isLoading ? 'bg-muted text-muted-foreground cursor-not-allowed' : 'bg-accent text-accent-foreground hover:bg-accent/90 shadow-accent/20'
              }`}
            >
              {isLoading ? <RefreshCw className="w-5 h-5 animate-spin" /> : <Play className="w-5 h-5" />}
              {isLoading ? 'Pipeline Running...' : 'Initialize Forecast Protocol'}
            </motion.button>
          </CardContent>
        </Card>

        {/* Progress Indicator */}
        <AnimatePresence mode="wait">
          {(isLoading || isCompleted || error) && (
            <motion.div
              initial={{ opacity: 0, scale: 0.95 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.95 }}
            >
              <Card className="h-full border-border/80 shadow-sm">
                <CardHeader className="flex flex-row items-center justify-between">
                  <CardTitle className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Pipeline Execution Progress</CardTitle>
                  <div className="flex items-center gap-2">
                    <span className="text-[10px] font-black text-accent uppercase tracking-widest">{Math.round(progress)}%</span>
                  </div>
                </CardHeader>
                <CardContent className="space-y-8">
                  <div className="w-full bg-muted rounded-full h-3 overflow-hidden border border-border">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: `${progress}%` }}
                      className="bg-accent h-full"
                    />
                  </div>

                  <div className="space-y-3">
                    {STAGES.map((stage, index) => (
                      <div key={stage} className="flex items-center justify-between">
                        <div className="flex items-center gap-4">
                          <div className={`w-6 h-6 rounded-full flex items-center justify-center border transition-colors ${
                            progress >= ((index + 1) / STAGES.length) * 100 || isCompleted ? 'bg-accent/20 border-accent text-accent' :
                            index === currentStageIndex && isLoading ? 'bg-accent animate-pulse border-accent text-accent-foreground' :
                            'bg-muted border-border text-muted-foreground'
                          }`}>
                            {progress >= ((index + 1) / STAGES.length) * 100 || isCompleted ? <CheckCircle2 className="w-3.5 h-3.5" /> : <span className="text-[10px] font-black">{index + 1}</span>}
                          </div>
                          <span className={`text-[11px] font-black uppercase tracking-tight ${
                            index <= currentStageIndex || isCompleted ? 'text-foreground' : 'text-muted-foreground'
                          }`}>
                            {stage}
                          </span>
                        </div>
                        {index === currentStageIndex && isLoading && (
                          <span className="text-[9px] font-black text-accent uppercase tracking-[0.2em] animate-pulse">{currentStage || 'Processing...'}</span>
                        )}
                        {progress >= ((index + 1) / STAGES.length) * 100 || isCompleted ? (
                          <span className="text-[9px] font-black text-accent uppercase tracking-[0.2em]">Completed</span>
                        ) : null}
                      </div>
                    ))}
                  </div>

                  {isCompleted && (
                    <motion.div 
                      initial={{ opacity: 0, y: 10 }}
                      animate={{ opacity: 1, y: 0 }}
                      className="p-6 bg-accent/10 rounded-lg border border-accent/20 flex flex-col items-center text-center"
                    >
                      <CheckCircle2 className="w-10 h-10 text-accent mb-3" />
                      <h4 className="text-sm font-black text-foreground uppercase tracking-tighter mb-1">Inference Sequence Successful</h4>
                      <p className="text-[10px] font-bold text-muted-foreground uppercase tracking-widest">Protocol metrics updated across all dashboard layers.</p>
                    </motion.div>
                  )}

                  {error && (
                    <div className="p-4 bg-destructive/10 rounded-xl border border-destructive/20 flex items-start gap-3">
                      <AlertCircle className="w-5 h-5 text-destructive mt-0.5" />
                      <p className="text-xs font-bold text-destructive">{error}</p>
                    </div>
                  )}
                </CardContent>
              </Card>
            </motion.div>
          )}
        </AnimatePresence>
      </div>
    </div>
  );
};
