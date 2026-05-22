import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Bell, BellOff, AlertTriangle, CheckCircle, Info, X } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

interface Alert {
  id: string;
  type: 'info' | 'warning' | 'success' | 'error';
  title: string;
  message: string;
  timestamp: Date;
  acknowledged: boolean;
}

export const AlertSystem: React.FC = () => {
  const { forecastData, isLoading } = useDashboardStore();
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [isMuted, setIsMuted] = useState(false);
  const [showDropdown, setShowDropdown] = useState(false);

  useEffect(() => {
    if (!forecastData) return;

    const newAlerts: Alert[] = [];
    
    // Check for model accuracy warnings
    if (forecastData.metrics.r2 < 0.85) {
      newAlerts.push({
        id: 'accuracy-warning',
        type: 'warning',
        title: 'Model Accuracy Low',
        message: `R² score is ${(forecastData.metrics.r2 * 100).toFixed(1)}%. Consider retraining with more data.`,
        timestamp: new Date(),
        acknowledged: false
      });
    }

    // Check for data freshness
    const lastDataPoint = new Date(forecastData.historical[forecastData.historical.length - 1].date);
    const daysSinceLastData = Math.floor((new Date().getTime() - lastDataPoint.getTime()) / (1000 * 60 * 60 * 24));
    
    if (daysSinceLastData > 7) {
      newAlerts.push({
        id: 'data-stale',
        type: 'warning',
        title: 'Data Stale Warning',
        message: `Last data point is ${daysSinceLastData} days old. Consider updating data sources.`,
        timestamp: new Date(),
        acknowledged: false
      });
    }

    // Success alert for good performance
    if (forecastData.metrics.r2 > 0.95) {
      newAlerts.push({
        id: 'high-accuracy',
        type: 'success',
        title: 'Excellent Model Performance',
        message: `Model achieved ${(forecastData.metrics.r2 * 100).toFixed(1)}% R² score.`,
        timestamp: new Date(),
        acknowledged: false
      });
    }

    // Info alert about forecast
    newAlerts.push({
      id: 'forecast-ready',
      type: 'info',
      title: 'Forecast Available',
      message: `New forecast for ${forecastData.keyword} is ready for analysis.`,
      timestamp: new Date(),
      acknowledged: false
    });

    setAlerts(newAlerts);
  }, [forecastData]);

  const acknowledgeAlert = (id: string) => {
    setAlerts(prev => prev.map(alert => 
      alert.id === id ? { ...alert, acknowledged: true } : alert
    ));
  };

  const clearAlert = (id: string) => {
    setAlerts(prev => prev.filter(alert => alert.id !== id));
  };

  const getAlertIcon = (type: string) => {
    switch (type) {
      case 'success': return <CheckCircle className="w-4 h-4 text-emerald-500" />;
      case 'warning': return <AlertTriangle className="w-4 h-4 text-amber-500" />;
      case 'error': return <AlertTriangle className="w-4 h-4 text-rose-500" />;
      case 'info': return <Info className="w-4 h-4 text-blue-500" />;
      default: return <Info className="w-4 h-4 text-muted-foreground" />;
    }
  };

  const getAlertColor = (type: string) => {
    switch (type) {
      case 'success': return 'border-emerald-500/20 bg-emerald-500/5';
      case 'warning': return 'border-amber-500/20 bg-amber-500/5';
      case 'error': return 'border-rose-500/20 bg-rose-500/5';
      case 'info': return 'border-blue-500/20 bg-blue-500/5';
      default: return 'border-border/50 bg-muted/30';
    }
  };

  const unacknowledgedCount = alerts.filter(a => !a.acknowledged).length;

  if (isLoading) return null;

  return (
    <div className="relative">
      {/* Alert Bell Button */}
      <motion.button
        whileHover={{ scale: 1.05 }}
        whileTap={{ scale: 0.95 }}
        onClick={() => setShowDropdown(!showDropdown)}
        className="relative p-2 rounded-lg hover:bg-muted/50 transition-colors"
        title="Notifications"
      >
        {isMuted ? <BellOff className="w-4 h-4 text-muted-foreground" /> : <Bell className="w-4 h-4 text-foreground" />}
        {unacknowledgedCount > 0 && (
          <motion.div
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            className="absolute -top-1 -right-1 w-5 h-5 bg-rose-500 text-white text-xs rounded-full flex items-center justify-center"
          >
            {unacknowledgedCount}
          </motion.div>
        )}
      </motion.button>

      {/* Alert Dropdown */}
      <AnimatePresence>
        {showDropdown && (
          <>
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 z-40"
              onClick={() => setShowDropdown(false)}
            />
            <motion.div
              initial={{ opacity: 0, y: -10, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: -10, scale: 0.95 }}
              transition={{ duration: 0.2 }}
              className="absolute top-full right-0 mt-2 w-96 bg-popover border border-border rounded-xl shadow-2xl z-50 max-h-96 overflow-hidden"
            >
              <div className="p-4 border-b border-border">
                <div className="flex items-center justify-between">
                  <h3 className="font-bold text-foreground">Notifications</h3>
                  <motion.button
                    whileHover={{ scale: 1.1 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => setIsMuted(!isMuted)}
                    className="p-1 rounded hover:bg-muted/50 transition-colors"
                    title={isMuted ? 'Unmute notifications' : 'Mute notifications'}
                  >
                    {isMuted ? <BellOff className="w-4 h-4" /> : <Bell className="w-4 h-4" />}
                  </motion.button>
                </div>
              </div>

              <div className="max-h-80 overflow-y-auto">
                {alerts.length === 0 ? (
                  <div className="p-8 text-center text-muted-foreground">
                    <Bell className="w-8 h-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No new notifications</p>
                  </div>
                ) : (
                  <div className="p-2 space-y-2">
                    {alerts.map((alert) => (
                      <motion.div
                        key={alert.id}
                        initial={{ opacity: 0, x: -20 }}
                        animate={{ opacity: 1, x: 0 }}
                        className={`p-3 rounded-lg border ${getAlertColor(alert.type)} ${
                          !alert.acknowledged ? 'font-medium' : 'opacity-60'
                        }`}
                      >
                        <div className="flex items-start gap-3">
                          {getAlertIcon(alert.type)}
                          <div className="flex-1 min-w-0">
                            <h4 className="text-sm font-medium text-foreground truncate">
                              {alert.title}
                            </h4>
                            <p className="text-xs text-muted-foreground mt-1">
                              {alert.message}
                            </p>
                            <p className="text-xs text-muted-foreground mt-1">
                              {alert.timestamp.toLocaleTimeString()}
                            </p>
                          </div>
                          <div className="flex items-center gap-1">
                            {!alert.acknowledged && (
                              <motion.button
                                whileHover={{ scale: 1.1 }}
                                whileTap={{ scale: 0.9 }}
                                onClick={() => acknowledgeAlert(alert.id)}
                                className="p-1 rounded hover:bg-muted/50 transition-colors"
                                title="Acknowledge"
                              >
                                <CheckCircle className="w-3 h-3" />
                              </motion.button>
                            )}
                            <motion.button
                              whileHover={{ scale: 1.1 }}
                              whileTap={{ scale: 0.9 }}
                              onClick={() => clearAlert(alert.id)}
                              className="p-1 rounded hover:bg-muted/50 transition-colors"
                              title="Dismiss"
                            >
                              <X className="w-3 h-3" />
                            </motion.button>
                          </div>
                        </div>
                      </motion.div>
                    ))}
                  </div>
                )}
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </div>
  );
};
