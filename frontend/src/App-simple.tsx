import React, { useEffect } from 'react';
import { useDashboardStore } from './store/useDashboardStore';
import { Navbar } from './components/layout/Navbar';
import { StatsCards } from './components/dashboard/StatsCards';
import { ForecastChart } from './components/dashboard/ForecastChart';
import { FloatingAgent } from './components/agent/FloatingAgent';

const App: React.FC = () => {
  const { fetchForecast, checkBackend, forecastData, backendAvailable } = useDashboardStore();

  useEffect(() => {
    checkBackend().then(() => {
      fetchForecast();
    });
  }, []);

  if (!backendAvailable) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h1 className="text-2xl font-bold mb-4">Connecting to Backend...</h1>
          <p className="text-muted-foreground">Please wait while we establish connection.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background text-foreground">
      <Navbar />
      <main className="max-w-6xl mx-auto p-6">
        <h1 className="text-3xl font-bold mb-6">EDI Forecasting Dashboard</h1>
        
        {forecastData ? (
          <>
            <StatsCards />
            <div className="mt-8">
              <ForecastChart />
            </div>
          </>
        ) : (
          <div className="text-center py-12">
            <p>Loading forecast data...</p>
          </div>
        )}
      </main>
      <FloatingAgent />
    </div>
  );
};

export default App;
