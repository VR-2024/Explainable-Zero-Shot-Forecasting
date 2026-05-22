import React from 'react';
import { CheckCircle, WifiOff } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

export const ConnectionStatus: React.FC = () => {
  const { backendAvailable, forecastData } = useDashboardStore();

  if (backendAvailable) {
    return (
      <div className="flex items-center gap-2 px-4 py-2 bg-green-500/10 border border-green-500/20 text-green-600 text-sm">
        <CheckCircle className="w-4 h-4" />
        <span className="font-medium">Backend Connected</span>
        {forecastData && <span className="text-xs opacity-75">- Data Loaded</span>}
      </div>
    );
  }

  return (
    <div className="flex items-center gap-2 px-4 py-2 bg-red-500/10 border border-red-500/20 text-red-600 text-sm">
      <WifiOff className="w-4 h-4" />
      <span className="font-medium">Backend Offline</span>
    </div>
  );
};
