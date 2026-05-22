import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { Database, CheckCircle, AlertTriangle, XCircle, RefreshCw } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

interface DataSource {
  name: string;
  status: 'healthy' | 'warning' | 'error';
  lastUpdate: string;
  records: number;
  completeness: number;
}

export const DataQualityMonitor: React.FC = () => {
  const { dataset, isLoading, forecastData } = useDashboardStore();
  const [dataSources, setDataSources] = useState<DataSource[]>([]);
  const [isRefreshing, setIsRefreshing] = useState(false);

  useEffect(() => {
    const sources: DataSource[] = [
      {
        name: 'Google Trends API',
        status: 'healthy',
        lastUpdate: '2 min ago',
        records: 15420,
        completeness: 98
      },
      {
        name: 'GitHub Repository Stats',
        status: 'healthy',
        lastUpdate: '5 min ago',
        records: 8934,
        completeness: 95
      },
      {
        name: 'Academic Publications',
        status: 'warning',
        lastUpdate: '1 hour ago',
        records: 3210,
        completeness: 87
      },
      {
        name: 'Industry Adoption Metrics',
        status: 'healthy',
        lastUpdate: '30 min ago',
        records: 5670,
        completeness: 92
      }
    ];
    setDataSources(sources);
  }, [dataset]);

  const handleRefresh = async () => {
    setIsRefreshing(true);
    // Simulate data refresh
    setTimeout(() => {
      setDataSources(prev => prev.map(source => ({
        ...source,
        lastUpdate: 'Just now',
        completeness: Math.min(100, source.completeness + Math.random() * 5)
      })));
      setIsRefreshing(false);
    }, 2000);
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'healthy': return <CheckCircle className="w-4 h-4 text-emerald-500" />;
      case 'warning': return <AlertTriangle className="w-4 h-4 text-amber-500" />;
      case 'error': return <XCircle className="w-4 h-4 text-rose-500" />;
      default: return null;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'healthy': return 'border-emerald-500/20 bg-emerald-500/5';
      case 'warning': return 'border-amber-500/20 bg-amber-500/5';
      case 'error': return 'border-rose-500/20 bg-rose-500/5';
      default: return 'border-border/50 bg-muted/30';
    }
  };

  const overallHealth = dataSources.reduce((acc, source) => {
    if (source.status === 'error') return 'error';
    if (source.status === 'warning' && acc !== 'error') return 'warning';
    return 'healthy';
  }, 'healthy' as 'healthy' | 'warning' | 'error');

  if (isLoading) return null;

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="bg-background/80 backdrop-blur-sm rounded-2xl border border-border/50 p-6 shadow-lg"
    >
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-primary/10 rounded-lg border border-primary/20">
            <Database className="w-5 h-5 text-primary" />
          </div>
          <div>
            <h3 className="font-bold text-foreground">Data Quality Monitor</h3>
            <p className="text-xs text-muted-foreground">
              Overall Status: <span className={`font-medium ${
                overallHealth === 'healthy' ? 'text-emerald-500' :
                overallHealth === 'warning' ? 'text-amber-500' : 'text-rose-500'
              }`}>
                {overallHealth.charAt(0).toUpperCase() + overallHealth.slice(1)}
              </span>
              {forecastData && (
                <span className="ml-2">
                  {forecastData.runMode === 'offline_fallback' ? 'Fallback result' : 'Live pipeline result'}
                </span>
              )}
            </p>
          </div>
        </div>
        <motion.button
          whileHover={{ scale: 1.05 }}
          whileTap={{ scale: 0.95 }}
          onClick={handleRefresh}
          disabled={isRefreshing}
          className="p-2 rounded-lg hover:bg-muted/50 transition-colors"
          title="Refresh data sources"
        >
          <RefreshCw className={`w-4 h-4 ${isRefreshing ? 'animate-spin' : ''}`} />
        </motion.button>
      </div>

      <div className="space-y-3">
        {dataSources.map((source, index) => (
          <motion.div
            key={source.name}
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: index * 0.1 }}
            className={`p-4 rounded-xl border ${getStatusColor(source.status)}`}
          >
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                {getStatusIcon(source.status)}
                <div>
                  <h4 className="font-medium text-foreground text-sm">{source.name}</h4>
                  <p className="text-xs text-muted-foreground">
                    {source.records.toLocaleString()} records • {source.lastUpdate}
                  </p>
                </div>
              </div>
              <div className="text-right">
                <div className="text-sm font-bold text-foreground">{source.completeness}%</div>
                <div className="text-xs text-muted-foreground">Complete</div>
              </div>
            </div>
            
            {/* Progress bar */}
            <div className="mt-3 w-full bg-background/50 rounded-full h-1.5">
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: `${source.completeness}%` }}
                transition={{ duration: 1, delay: index * 0.2 }}
                className={`h-1.5 rounded-full ${
                  source.completeness >= 95 ? 'bg-emerald-500' :
                  source.completeness >= 85 ? 'bg-amber-500' : 'bg-rose-500'
                }`}
              />
            </div>
          </motion.div>
        ))}
      </div>
    </motion.div>
  );
};
