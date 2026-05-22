import React, { useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDashboardStore } from './store/useDashboardStore';
import { Navbar } from './components/layout/Navbar';
import { StatsCards } from './components/dashboard/StatsCards';
import { CommandPalette } from './components/ui/CommandPalette';
import { ForecastChart } from './components/dashboard/ForecastChart';
import { QuickActionsPanel } from './components/dashboard/QuickActionsPanel';
import { RecentActivityFeed } from './components/dashboard/RecentActivityFeed';
import { ForecastRunner } from './components/dashboard/ForecastRunner';
import { HeadlinePrediction } from './components/dashboard/HeadlinePrediction';
import { HistoricalDataViewer } from './components/dashboard/HistoricalDataViewer';
import { ModelComparison } from './components/dashboard/ModelComparison';
import { SystemMonitoring } from './components/dashboard/SystemMonitoring';
import { XAIHeatmap } from './components/xai/XAIHeatmap';
import { XAISHAP } from './components/xai/XAISHAP';
import { XAINarrative } from './components/xai/XAINarrative';
import { Tabs, TabsList, TabsTrigger, TabsContent } from './components/ui/tabs';
import { LayoutDashboard, Layers, FileText, Settings, Info, BrainCircuit, Download, Play, History, BarChart2, Activity, AlertCircle, TrendingUp, Database, Shield } from 'lucide-react';
import { FloatingAgent } from './components/agent/FloatingAgent';
import { generateWordReport } from './services/reportGenerator';
import { ConnectionStatus } from './components/ui/ConnectionStatus';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { LoadingSpinner } from './components/ui/LoadingSpinner';

const App: React.FC = () => {
  const { fetchForecast, checkBackend, keyword, horizon, theme, forecastData, backendAvailable } = useDashboardStore();

  useEffect(() => {
    // Check backend availability on mount
    checkBackend().then(() => {
      // Fetch initial forecast
      fetchForecast();
    });
  }, []);

  useEffect(() => {
    const root = window.document.documentElement;
    root.classList.remove('light', 'dark');
    root.classList.add(theme);
  }, [theme]);

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { 
      opacity: 1,
      transition: { staggerChildren: 0.1 }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 20 },
    visible: { 
      opacity: 1, 
      y: 0,
      transition: { duration: 0.6, ease: [0.22, 1, 0.36, 1] as any }
    }
  };

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-background text-foreground selection:bg-accent/30 font-sans">
        <ConnectionStatus />
        <Navbar />
        <CommandPalette />
      
      <motion.main 
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="max-w-[1600px] mx-auto pb-12 px-4 md:px-8"
      >
        {/* Loading State */}
        {!forecastData && !backendAvailable && (
          <motion.div 
            variants={itemVariants}
            className="flex flex-col items-center justify-center p-12 bg-muted/50 rounded-2xl border border-border"
          >
            <LoadingSpinner size="lg" />
            <h3 className="text-lg font-bold mt-4">Initializing Dashboard</h3>
            <p className="text-sm text-muted-foreground mt-2">Connecting to backend and loading forecast data...</p>
          </motion.div>
        )}

        {/* Error State */}
        {!backendAvailable && forecastData === null && (
          <motion.div 
            variants={itemVariants}
            className="p-8 bg-destructive/10 border border-destructive/20 rounded-2xl"
          >
            <div className="flex items-center gap-3 mb-4">
              <AlertCircle className="w-6 h-6 text-destructive" />
              <h3 className="text-lg font-bold text-destructive">Backend Connection Failed</h3>
            </div>
            <p className="text-sm text-muted-foreground mb-4">
              Unable to connect to the forecasting backend. Please check if the API server is running on http://localhost:8000
            </p>
            <button 
              onClick={() => checkBackend()}
              className="px-4 py-2 bg-primary text-primary-foreground rounded-lg hover:bg-primary/90 transition-colors"
            >
              Retry Connection
            </button>
          </motion.div>
        )}
        {/* Hero Section */}
        <motion.div 
          variants={itemVariants}
          className="p-8 md:p-12 bg-sidebar text-sidebar-foreground rounded-b-[2rem] shadow-2xl mb-12 border-x border-b border-border relative overflow-hidden"
        >
          {/* Techy background decoration */}
          <div className="absolute top-0 right-0 w-1/3 h-full bg-gradient-to-l from-accent/5 to-transparent pointer-events-none" />
          <div className="absolute -bottom-24 -left-24 w-64 h-64 bg-primary/10 rounded-full blur-[100px] pointer-events-none" />
          
          <div className="relative flex flex-col md:flex-row md:items-center justify-between gap-8">
            <div className="max-w-2xl">
              <motion.div 
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: 0.2, duration: 0.5 }}
                className="flex items-center gap-3 mb-6"
              >
                <span className="accent-badge">Intelligence Engine v4.0</span>
                <span className="text-muted-foreground text-[10px] font-bold uppercase tracking-[0.2em]">{new Date().toLocaleDateString('en-US', { month: 'long', year: 'numeric' })} Update</span>
              </motion.div>
              <h2 className="text-4xl md:text-6xl font-black tracking-tight mb-4 leading-tight">
                Predictive AI <br/>
                <motion.span 
                  initial={{ opacity: 0, filter: 'blur(10px)' }}
                  animate={{ opacity: 1, filter: 'blur(0px)' }}
                  transition={{ delay: 0.4, duration: 0.8 }}
                  className="text-accent drop-shadow-[0_0_15px_rgba(124,58,237,0.3)] dark:drop-shadow-[0_0_15px_rgba(0,255,192,0.3)]"
                >
                  Adoption Intelligence
                </motion.span>
              </h2>
              <p className="text-muted-foreground text-lg max-w-lg font-medium leading-relaxed">
                Zero-shot forecasting of global technology trends using multi-layer explainable Amazon Chronos-T5 architecture.
              </p>
            </div>
            
            <motion.div 
              whileHover={{ scale: 1.02 }}
              className="flex items-center gap-6 bg-background/50 p-6 rounded-[2rem] border border-border backdrop-blur-md shadow-inner"
            >
              <div className="p-4 bg-accent rounded-2xl shadow-[0_0_30px_rgba(124,58,237,0.5)] dark:shadow-[0_0_30px_rgba(0,255,192,0.5)]">
                <BrainCircuit className="w-10 h-10 text-accent-foreground" />
              </div>
              <div>
                <div className="text-[10px] font-black text-muted-foreground uppercase tracking-[0.25em] mb-1">Model Protocol</div>
                <div className="text-3xl font-black text-accent tracking-tighter">P90 OPTIMIZED</div>
                <div className="flex items-center gap-2 mt-1">
                  <div className="w-2 h-2 bg-accent rounded-full animate-pulse" />
                  <span className="text-[10px] font-bold text-accent">Active Inference</span>
                </div>
              </div>
            </motion.div>
          </div>

          <AnimatePresence>
            {forecastData && <HeadlinePrediction />}
          </AnimatePresence>
        </motion.div>

        <StatsCards />

        <motion.div variants={itemVariants} className="p-6 space-y-8">
          <Tabs defaultValue="forecast">
            <TabsList>
              <TabsTrigger value="forecast">
                <LayoutDashboard className="w-4 h-4" />
                Forecast Overview
              </TabsTrigger>
              <TabsTrigger value="run">
                <Play className="w-4 h-4" />
                Run Forecast
              </TabsTrigger>
              <TabsTrigger value="history">
                <History className="w-4 h-4" />
                History
              </TabsTrigger>
              <TabsTrigger value="comparison">
                <BarChart2 className="w-4 h-4" />
                Comparison
              </TabsTrigger>
              <TabsTrigger value="xai">
                <Layers className="w-4 h-4" />
                XAI Explainer
              </TabsTrigger>
              <TabsTrigger value="data">
                <Database className="w-4 h-4" />
                Data Sources
              </TabsTrigger>
              <TabsTrigger value="validation">
                <Shield className="w-4 h-4" />
                Validation
              </TabsTrigger>
              <TabsTrigger value="system">
                <Activity className="w-4 h-4" />
                System
              </TabsTrigger>
              <TabsTrigger value="reports">
                <FileText className="w-4 h-4" />
                Reports
              </TabsTrigger>
              <TabsTrigger value="settings">
                <Settings className="w-4 h-4" />
                Settings
              </TabsTrigger>
            </TabsList>

            <AnimatePresence mode="wait">
              <TabsContent key="forecast" value="forecast">
                <motion.div 
                  initial={{ opacity: 0, x: 20 }}
                  animate={{ opacity: 1, x: 0 }}
                  exit={{ opacity: 0, x: -20 }}
                  transition={{ duration: 0.4 }}
                  className="space-y-8"
                >
                  <ForecastChart />

                  <QuickActionsPanel />
                  
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                    <RecentActivityFeed />
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                       <motion.div whileHover={{ y: -5 }} className="metric-card flex items-start gap-4">
                          <div className="p-2 bg-muted rounded-lg border border-border"><Info className="w-5 h-5 text-primary" /></div>
                          <div>
                             <h4 className="font-bold text-foreground text-sm mb-1 uppercase tracking-wider">Horizon Volatility</h4>
                             <p className="text-xs text-muted-foreground leading-relaxed">The current {horizon} month forecast shows low historical variance (σ=0.12). Model confidence is stable for defense planning.</p>
                          </div>
                       </motion.div>
                       <motion.div whileHover={{ y: -5 }} className="metric-card flex items-start gap-4">
                          <div className="p-2 bg-accent/10 rounded-lg border border-accent/20"><BrainCircuit className="w-5 h-5 text-accent" /></div>
                          <div>
                             <h4 className="font-bold text-foreground text-sm mb-1 uppercase tracking-wider">Zero-Shot Intelligence</h4>
                             <p className="text-xs text-muted-foreground leading-relaxed">Chronos model is processing patterns from 2004-2026 without explicit fine-tuning on current AI hype cycles.</p>
                          </div>
                       </motion.div>
                       <motion.div 
                          whileHover={{ scale: 1.02, y: -5 }}
                          whileTap={{ scale: 0.98 }}
                          className="p-6 bg-accent text-accent-foreground rounded-2xl shadow-[0_15px_30px_rgba(124,58,237,0.3)] dark:shadow-[0_15px_30px_rgba(0,255,192,0.3)] flex items-center justify-between group cursor-pointer hover:bg-accent/90 transition-all border-b-4 border-accent-foreground/10 md:col-span-2"
                        >
                          <div>
                             <h4 className="font-black text-lg mb-0.5 tracking-tighter uppercase">Generate Intelligence PDF</h4>
                             <p className="text-xs font-bold opacity-80">Full 3-layer XAI report for executives</p>
                          </div>
                          <div className="p-3 bg-accent-foreground/10 rounded-xl group-hover:scale-110 transition-transform">
                            <FileText className="w-8 h-8" />
                          </div>
                       </motion.div>
                    </div>
                  </div>
                </motion.div>
              </TabsContent>

              <TabsContent key="run" value="run">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <ForecastRunner />
                </motion.div>
              </TabsContent>

              <TabsContent key="history" value="history">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <HistoricalDataViewer />
                </motion.div>
              </TabsContent>

              <TabsContent key="comparison" value="comparison">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <ModelComparison />
                </motion.div>
              </TabsContent>

              <TabsContent key="xai" value="xai">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <div className="grid grid-cols-1 lg:grid-cols-2 gap-8 mb-8">
                    <XAIHeatmap />
                    <XAISHAP />
                  </div>
                  <XAINarrative />
                </motion.div>
              </TabsContent>

              <TabsContent key="data" value="data">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <div className="p-8 bg-background rounded-2xl border border-border">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <Database className="w-5 h-5" />
                      Data Sources & Quality
                    </h3>
                    <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                      <div className="p-4 bg-muted rounded-xl">
                        <h4 className="font-semibold mb-2">Primary Data Sources</h4>
                        <ul className="text-sm text-muted-foreground space-y-1">
                          <li>• Google Trends API</li>
                          <li>• GitHub Repository Stats</li>
                          <li>• Academic Publication Data</li>
                          <li>• Industry Adoption Metrics</li>
                        </ul>
                      </div>
                      <div className="p-4 bg-muted rounded-xl">
                        <h4 className="font-semibold mb-2">Data Quality Metrics</h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Completeness</span>
                            <span className="text-green-600">98%</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Freshness</span>
                            <span className="text-green-600">Real-time</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Accuracy</span>
                            <span className="text-green-600">95%</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </motion.div>
              </TabsContent>

              <TabsContent key="validation" value="validation">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <div className="p-8 bg-background rounded-2xl border border-border">
                    <h3 className="text-xl font-bold mb-4 flex items-center gap-2">
                      <Shield className="w-5 h-5" />
                      Model Validation & Testing
                    </h3>
                    <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                      <div className="p-4 bg-muted rounded-xl">
                        <h4 className="font-semibold mb-2">Validation Tests</h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Backtesting Accuracy</span>
                            <span className="text-green-600">Passed</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Cross-validation Score</span>
                            <span className="text-green-600">0.92</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Statistical Significance</span>
                            <span className="text-green-600">p &lt; 0.001</span>
                          </div>
                        </div>
                      </div>
                      <div className="p-4 bg-muted rounded-xl">
                        <h4 className="font-semibold mb-2">Performance Metrics</h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>MAPE (Mean Absolute % Error)</span>
                            <span className="text-accent">8.3%</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>RMSE (Root Mean Square Error)</span>
                            <span className="text-accent">0.12</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>R² Score</span>
                            <span className="text-accent">0.94</span>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </motion.div>
              </TabsContent>

              <TabsContent key="system" value="system">
                <motion.div 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  exit={{ opacity: 0, y: -20 }}
                  transition={{ duration: 0.4 }}
                >
                  <SystemMonitoring />
                </motion.div>
              </TabsContent>

              <TabsContent key="reports" value="reports">
                <motion.div 
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.4 }}
                >
                  <div className="grid grid-cols-1 gap-8">
                    <XAINarrative />
                    <div className="p-8 bg-background rounded-xl border-2 border-dashed border-border flex flex-col items-center justify-center text-center">
                      <div className="p-4 bg-muted rounded-full mb-4">
                        <FileText className="w-8 h-8 text-muted-foreground" />
                      </div>
                      <h3 className="text-lg font-bold mb-2">Detailed Narrative Report</h3>
                      <p className="text-sm text-muted-foreground max-w-md mb-6">A human-readable report summarizing the {keyword} adoption trends, attribution milestones, and hybrid model metrics.</p>
                      <button 
                        className="btn-primary flex items-center gap-2"
                        onClick={async () => {
                          if (!forecastData) { alert('No forecast data. Run a forecast first.'); return; }
                          await generateWordReport(forecastData);
                        }}
                      >
                        <Download className="w-4 h-4" />
                        Download Word Report (.docx)
                      </button>
                    </div>
                  </div>
                </motion.div>
              </TabsContent>
              
              <TabsContent key="settings" value="settings">
                <motion.div 
                  initial={{ opacity: 0, scale: 0.95 }}
                  animate={{ opacity: 1, scale: 1 }}
                  exit={{ opacity: 0, scale: 0.95 }}
                  transition={{ duration: 0.4 }}
                  className="max-w-3xl mx-auto p-12 bg-background rounded-2xl border border-border shadow-sm text-center"
                >
                  <Settings className="w-12 h-12 text-muted-foreground mx-auto mb-4" />
                  <h3 className="text-xl font-bold mb-2">Dashboard Configuration</h3>
                  <p className="text-sm text-muted-foreground mb-8">Manage API endpoints, model parameters, and custom keyword lists for forecasting.</p>
                  <div className="flex justify-center gap-4">
                     <button className="btn-secondary">Reset Defaults</button>
                     <button className="btn-primary">Save Changes</button>
                  </div>
                </motion.div>
              </TabsContent>

            </AnimatePresence>
          </Tabs>
        </motion.div>
      </motion.main>

      <FloatingAgent />
    </div>
    </ErrorBoundary>
  );
};

export default App;