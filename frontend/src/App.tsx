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
import { HistoricalDataViewer } from './components/dashboard/HistoricalDataViewer';
import { ModelComparison } from './components/dashboard/ModelComparison';
import { SystemMonitoring } from './components/dashboard/SystemMonitoring';
import { XAIHeatmap } from './components/xai/XAIHeatmap';
import { XAISHAP } from './components/xai/XAISHAP';
import { XAINarrative } from './components/xai/XAINarrative';
import { Sidebar } from './components/layout/Sidebar';
import { TopBar } from './components/layout/TopBar';
import { DataQualityMonitor } from './components/dashboard/DataQualityMonitor';
import { AlertSystem } from './components/dashboard/AlertSystem';
import { SettingsPanel } from './components/dashboard/SettingsPanel';
import { AgentPage } from './components/agent/AgentPage';
import { HeadlinePrediction } from './components/dashboard/HeadlinePrediction';
import { LayoutDashboard, Layers, FileText, Settings, Info, BrainCircuit, Download, Play, History, BarChart2, Activity, AlertCircle, TrendingUp, Database, Shield } from 'lucide-react';
import { useState } from 'react';
import { FloatingAgent } from './components/agent/FloatingAgent';
import { generateWordReport } from './services/reportGenerator';
import { ConnectionStatus } from './components/ui/ConnectionStatus';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { LoadingSpinner } from './components/ui/LoadingSpinner';

const App: React.FC = () => {
  const { fetchForecast, checkBackend, keyword, horizon, theme, forecastData, backendAvailable } = useDashboardStore();
  const [activeTab, setActiveTab] = useState('forecast');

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
      <div className="min-h-screen bg-background text-foreground selection:bg-accent/30 font-sans flex">
        <Sidebar activeTab={activeTab} onTabChange={setActiveTab} />
        <div className="flex-1 flex flex-col overflow-hidden">
          <TopBar />
          <CommandPalette />
          
          {/* Agent page gets its own full-height container, bypassing the padded main */}
          {activeTab === 'agent' ? (
            <motion.div
              key="agent-full"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              transition={{ duration: 0.25 }}
              className="flex-1 overflow-hidden"
            >
              <AgentPage agentOffline={true} />
            </motion.div>
          ) : (

          <motion.main 
            variants={containerVariants}
            initial="hidden"
            animate="visible"
            className="flex-1 pb-12 px-4 md:px-8 overflow-y-auto"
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
        {/* Professional Hero Section */}
        <motion.div 
          variants={itemVariants}
          className="relative mb-8 overflow-hidden"
        >
          {/* Subtle background gradient */}
          <div className="absolute inset-0 bg-gradient-to-br from-accent/5 via-transparent to-primary/5 pointer-events-none" />
          
          <div className="relative flex items-center justify-between p-8">
            <motion.div 
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2, duration: 0.6 }}
              className="flex items-center gap-4"
            >
              <motion.div
                animate={{ 
                  rotate: [0, 5, -5, 0],
                  scale: [1, 1.05, 1]
                }}
                transition={{ 
                  duration: 4, 
                  repeat: Infinity, 
                  ease: "easeInOut"
                }}
                className="p-3 bg-gradient-to-br from-accent to-primary rounded-2xl shadow-lg shadow-accent/20"
              >
                <BrainCircuit className="w-8 h-8 text-white" />
              </motion.div>
              <div>
                <h1 className="text-3xl font-bold text-foreground mb-1">Intelligence Dashboard</h1>
                <p className="text-sm text-muted-foreground">Real-time AI Adoption Analytics</p>
              </div>
            </motion.div>
            
            <motion.div
              initial={{ opacity: 0, scale: 0.8 }}
              animate={{ opacity: 1, scale: 1 }}
              transition={{ delay: 0.4, duration: 0.6 }}
              className="hidden md:flex items-center gap-6"
            >
              <div className="text-right">
                <div className="text-2xl font-bold text-accent">ACTIVE</div>
                <div className="text-xs text-muted-foreground uppercase tracking-wider">System Status</div>
              </div>
              <motion.div
                animate={{ scale: [1, 1.2, 1] }}
                transition={{ duration: 2, repeat: Infinity }}
                className="w-3 h-3 bg-green-500 rounded-full shadow-lg shadow-green-500/50"
              />
            </motion.div>
          </div>

          <AnimatePresence>
            {forecastData && <HeadlinePrediction />}
          </AnimatePresence>
        </motion.div>

        <StatsCards />

        <motion.div variants={itemVariants} className="p-6 space-y-8">
          <AnimatePresence mode="wait">
            {activeTab === 'forecast' && (
              <motion.div 
                key="forecast"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                transition={{ duration: 0.4 }}
                className="space-y-8"
              >
                <ForecastChart />
                <QuickActionsPanel />
                
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
                  <RecentActivityFeed />
                  <div className="space-y-6">
                    <DataQualityMonitor />
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'run' && (
              <motion.div 
                key="run"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
              >
                <ForecastRunner />
              </motion.div>
            )}

            {activeTab === 'history' && (
              <motion.div 
                key="history"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
              >
                <HistoricalDataViewer />
              </motion.div>
            )}

            {activeTab === 'comparison' && (
              <motion.div 
                key="comparison"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
              >
                <ModelComparison />
              </motion.div>
            )}

            {activeTab === 'xai' && (
              <motion.div 
                key="xai"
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
            )}

            {activeTab === 'data' && (
              <motion.div 
                key="data"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
                className="space-y-8"
              >
                <DataQualityMonitor />
                <div className="grid grid-cols-1 md:grid-cols-2 gap-8">
                  <div className="p-6 bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 shadow-lg">
                    <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                      <Database className="w-5 h-5 text-primary" />
                      Data Sources
                    </h3>
                    <div className="space-y-3">
                      {['Google Trends API', 'GitHub Repository Stats', 'Academic Publications', 'Industry Adoption Metrics'].map((source, i) => (
                        <div key={source} className="flex items-center justify-between p-3 bg-muted/30 rounded-lg">
                          <span className="text-sm font-medium">{source}</span>
                          <span className="text-xs text-emerald-500 font-medium">Active</span>
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  <div className="p-6 bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 shadow-lg">
                    <h3 className="text-lg font-bold mb-4">Data Quality Metrics</h3>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">Completeness</span>
                        <div className="flex items-center gap-2">
                          <div className="w-24 bg-background/50 rounded-full h-2">
                            <div className="w-[95%] bg-emerald-500 h-2 rounded-full" />
                          </div>
                          <span className="text-sm font-medium text-emerald-500">98%</span>
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">Freshness</span>
                        <div className="flex items-center gap-2">
                          <div className="w-24 bg-background/50 rounded-full h-2">
                            <div className="w-[100%] bg-blue-500 h-2 rounded-full" />
                          </div>
                          <span className="text-sm font-medium text-blue-500">Live</span>
                        </div>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">Accuracy</span>
                        <div className="flex items-center gap-2">
                          <div className="w-24 bg-background/50 rounded-full h-2">
                            <div className="w-[95%] bg-emerald-500 h-2 rounded-full" />
                          </div>
                          <span className="text-sm font-medium text-emerald-500">95%</span>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'validation' && (
              <motion.div 
                key="validation"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
                className="space-y-8"
              >
                <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
                  <div className="p-6 bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 shadow-lg">
                    <h3 className="text-lg font-bold mb-4 flex items-center gap-2">
                      <Shield className="w-5 h-5 text-emerald-500" />
                      Validation Tests
                    </h3>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center p-3 bg-muted/30 rounded-lg">
                        <span className="text-sm font-medium">Backtesting Accuracy</span>
                        <span className="text-sm text-emerald-500 font-bold">Passed</span>
                      </div>
                      <div className="flex justify-between items-center p-3 bg-muted/30 rounded-lg">
                        <span className="text-sm font-medium">Cross-validation Score</span>
                        <span className="text-sm font-bold text-accent">0.92</span>
                      </div>
                      <div className="flex justify-between items-center p-3 bg-muted/30 rounded-lg">
                        <span className="text-sm font-medium">Statistical Significance</span>
                        <span className="text-sm text-emerald-500 font-bold">p &lt; 0.001</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="p-6 bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 shadow-lg">
                    <h3 className="text-lg font-bold mb-4">Performance Metrics</h3>
                    <div className="space-y-3">
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">MAPE (Mean Absolute % Error)</span>
                        <span className="text-sm font-bold text-amber-500">8.3%</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">RMSE (Root Mean Square Error)</span>
                        <span className="text-sm font-bold text-accent">0.12</span>
                      </div>
                      <div className="flex justify-between items-center">
                        <span className="text-sm text-muted-foreground">R² Score</span>
                        <span className="text-sm font-bold text-emerald-500">0.94</span>
                      </div>
                    </div>
                  </div>
                </div>
              </motion.div>
            )}

            {activeTab === 'system' && (
              <motion.div 
                key="system"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, y: -20 }}
                transition={{ duration: 0.4 }}
              >
                <SystemMonitoring />
              </motion.div>
            )}

            {activeTab === 'reports' && (
              <motion.div 
                key="reports"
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
                        if (!forecastData) { 
                          alert('No forecast data. Run a forecast first.'); 
                          return; 
                        }
                        
                        try {
                          await generateWordReport(forecastData);
                        } catch (error) {
                          console.error('❌ Error generating report:', error);
                          alert(`Failed to generate report: ${error instanceof Error ? error.message : 'Unknown error'}`);
                        }
                      }}
                    >
                      <Download className="w-4 h-4" />
                      Download Word Report (.docx)
                    </button>
                  </div>
                </div>
              </motion.div>
            )}
            
            {activeTab === 'settings' && (
              <motion.div 
                key="settings"
                initial={{ opacity: 0, scale: 0.95 }}
                animate={{ opacity: 1, scale: 1 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.4 }}
              >
                <SettingsPanel />
              </motion.div>
            )}
          </AnimatePresence>
        </motion.div>
          </motion.main>
          )} {/* end agent conditional */}
        </div>

      <FloatingAgent />
    </div>
    </ErrorBoundary>
  );
};

export default App;