import React from 'react';
import { motion } from 'framer-motion';
import { ArrowUp, ArrowDown, Minus } from 'lucide-react';

interface BenchmarkData {
  model: string;
  accuracy: number;
  speed: number;
  complexity: string;
  trend: 'up' | 'down' | 'stable';
}

const mockData: BenchmarkData[] = [
  {
    model: 'Chronos-T5',
    accuracy: 94.2,
    speed: 85,
    complexity: 'High',
    trend: 'up'
  },
  {
    model: 'ARIMA',
    accuracy: 87.8,
    speed: 95,
    complexity: 'Medium',
    trend: 'stable'
  },
  {
    model: 'Prophet',
    accuracy: 89.1,
    speed: 88,
    complexity: 'Low',
    trend: 'up'
  },
  {
    model: 'LSTM',
    accuracy: 91.5,
    speed: 72,
    complexity: 'High',
    trend: 'down'
  }
];

export const BenchmarkTable: React.FC = () => {
  const getTrendIcon = (trend: string) => {
    switch (trend) {
      case 'up':
        return <ArrowUp className="w-4 h-4 text-green-500" />;
      case 'down':
        return <ArrowDown className="w-4 h-4 text-red-500" />;
      default:
        return <Minus className="w-4 h-4 text-yellow-500" />;
    }
  };

  return (
    <div className="p-6 bg-background rounded-2xl border border-border">
      <h3 className="text-lg font-bold mb-4">Model Performance Benchmark</h3>
      
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-border">
              <th className="text-left p-3 text-sm font-semibold text-foreground">Model</th>
              <th className="text-left p-3 text-sm font-semibold text-foreground">Accuracy</th>
              <th className="text-left p-3 text-sm font-semibold text-foreground">Speed</th>
              <th className="text-left p-3 text-sm font-semibold text-foreground">Complexity</th>
              <th className="text-left p-3 text-sm font-semibold text-foreground">Trend</th>
            </tr>
          </thead>
          <tbody>
            {mockData.map((item, index) => (
              <motion.tr
                key={item.model}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.1 }}
                className="border-b border-border hover:bg-muted/50 transition-colors"
              >
                <td className="p-3 font-medium">{item.model}</td>
                <td className="p-3">
                  <div className="flex items-center gap-2">
                    <span className="text-sm">{item.accuracy}%</span>
                    <div className="w-full max-w-[60px] h-2 bg-muted rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-accent"
                        style={{ width: `${item.accuracy}%` }}
                      />
                    </div>
                  </div>
                </td>
                <td className="p-3">
                  <div className="flex items-center gap-2">
                    <span className="text-sm">{item.speed}%</span>
                    <div className="w-full max-w-[60px] h-2 bg-muted rounded-full overflow-hidden">
                      <div 
                        className="h-full bg-primary"
                        style={{ width: `${item.speed}%` }}
                      />
                    </div>
                  </div>
                </td>
                <td className="p-3">
                  <span className={`px-2 py-1 text-xs rounded-full ${
                    item.complexity === 'High' ? 'bg-red-100 text-red-800' :
                    item.complexity === 'Medium' ? 'bg-yellow-100 text-yellow-800' :
                    'bg-green-100 text-green-800'
                  }`}>
                    {item.complexity}
                  </span>
                </td>
                <td className="p-3">
                  <div className="flex items-center gap-1">
                    {getTrendIcon(item.trend)}
                  </div>
                </td>
              </motion.tr>
            ))}
          </tbody>
        </table>
      </div>
      
      <div className="mt-4 p-3 bg-muted/50 rounded-lg">
        <p className="text-xs text-muted-foreground">
          Benchmark results based on 100 test cases with 12-month forecast horizon
        </p>
      </div>
    </div>
  );
};
