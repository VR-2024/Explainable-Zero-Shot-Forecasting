import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDashboardStore } from '../../store/useDashboardStore';
import { ArrowUpRight, ArrowDownRight, TrendingUp, ShieldAlert, BarChart3, Calendar, Sparkles, Zap, Activity } from 'lucide-react';
import { SkeletonCard } from '../ui/ProfessionalLoading';

export const StatsCards: React.FC = () => {
  const { forecastData, isLoading, horizon } = useDashboardStore();
  const [expandedCard, setExpandedCard] = useState<number | null>(null);
  const [hoveredCard, setHoveredCard] = useState<number | null>(null);

  if (isLoading || !forecastData) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4 p-6 pb-0">
        {[1, 2, 3, 4].map(i => (
          <SkeletonCard key={i} />
        ))}
      </div>
    );
  }

  const { metrics, meanForecast } = forecastData;
  const lastForecast = meanForecast[meanForecast.length - 1].value;
  const firstForecast = meanForecast[0].value;
  const projectedChange = ((lastForecast - firstForecast) / firstForecast) * 100;

  const stats = [
    {
      label: 'Adoption Rate',
      value: `${(lastForecast * 100).toFixed(1)}%`,
      change: projectedChange,
      icon: TrendingUp,
      description: `${projectedChange > 0 ? '+' : ''}${projectedChange.toFixed(1)}% growth`,
      color: 'text-emerald-600',
      bgGradient: 'from-emerald-400 via-green-500 to-emerald-600',
      bgLight: 'from-emerald-50 to-green-50',
      trend: projectedChange > 0 ? 'upward' : 'downward',
      glowColor: 'shadow-emerald-500/25'
    },
    {
      label: 'Forecast Accuracy',
      value: `${(metrics.r2 * 100).toFixed(0)}%`,
      change: metrics.r2 * 100,
      icon: ShieldAlert,
      description: 'R² Score',
      color: metrics.r2 > 0.9 ? 'text-blue-600' : 'text-amber-600',
      bgGradient: metrics.r2 > 0.9 ? 'from-blue-400 via-indigo-500 to-blue-600' : 'from-amber-400 via-orange-500 to-amber-600',
      bgLight: metrics.r2 > 0.9 ? 'from-blue-50 to-indigo-50' : 'from-amber-50 to-orange-50',
      trend: metrics.r2 > 0.9 ? 'optimal' : 'warning',
      glowColor: metrics.r2 > 0.9 ? 'shadow-blue-500/25' : 'shadow-amber-500/25'
    },
    {
      label: 'Model Confidence',
      value: `${horizon}m`,
      change: horizon,
      icon: Activity,
      description: `${horizon}-month horizon`,
      color: 'text-violet-600',
      bgGradient: 'from-violet-400 via-purple-500 to-violet-600',
      bgLight: 'from-violet-50 to-purple-50',
      trend: 'stable',
      glowColor: 'shadow-violet-500/25'
    },
    {
      label: 'Data Points',
      value: meanForecast.length.toString(),
      change: meanForecast.length,
      icon: BarChart3,
      description: 'Forecast periods',
      color: 'text-rose-600',
      bgGradient: 'from-rose-400 via-pink-500 to-rose-600',
      bgLight: 'from-rose-50 to-pink-50',
      trend: 'stable',
      glowColor: 'shadow-rose-500/25'
    }
  ];

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1
      }
    }
  };

  const item = {
    hidden: { opacity: 0, y: 20 },
    show: { opacity: 1, y: 0 }
  };

  return (
    <motion.div 
      variants={container}
      initial="hidden"
      animate="show"
      className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 p-6 pb-0"
    >
      {stats.map((stat, i) => (
        <motion.div 
          key={i} 
          variants={item}
          whileHover={{ 
            y: -12, 
            scale: 1.03, 
            transition: { duration: 0.3, ease: 'easeOut' }
          }}
          onHoverStart={() => setHoveredCard(i)}
          onHoverEnd={() => setHoveredCard(null)}
          onClick={() => setExpandedCard(expandedCard === i ? null : i)}
          className="relative group cursor-pointer"
        >
          {/* Glow effect */}
          <motion.div
            animate={{ 
              opacity: hoveredCard === i ? 1 : 0,
              scale: hoveredCard === i ? 1.1 : 0.9
            }}
            transition={{ duration: 0.3 }}
            className={`absolute inset-0 bg-gradient-to-r ${stat.bgGradient} rounded-2xl blur-xl ${stat.glowColor}`}
          />
          
          {/* Main card */}
          <div className="relative overflow-hidden rounded-2xl bg-white/90 dark:bg-gray-800/90 backdrop-blur-xl border border-white/20 dark:border-gray-700/20 shadow-xl hover:shadow-2xl transition-all duration-300">
            {/* Animated gradient background */}
            <motion.div
              animate={{ 
                background: hoveredCard === i 
                  ? `linear-gradient(135deg, ${stat.bgGradient})`
                  : 'transparent'
              }}
              transition={{ duration: 0.5 }}
              className={`absolute inset-0 bg-gradient-to-br ${stat.bgLight} opacity-0 group-hover:opacity-100 transition-opacity duration-300`}
            />
            
            <div className="relative p-6">
              {/* Header with animated icon */}
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-3">
                  <motion.div 
                    className={`p-3 rounded-2xl bg-gradient-to-br ${stat.bgGradient} shadow-lg`}
                    whileHover={{ 
                      rotate: 360, 
                      scale: 1.2,
                      boxShadow: `0 8px 32px ${stat.glowColor}`
                    }}
                    transition={{ duration: 0.6 }}
                  >
                    <stat.icon className="w-6 h-6 text-white" />
                  </motion.div>
                  <div>
                    <p className="text-sm font-bold text-gray-900 dark:text-white uppercase tracking-wider">{stat.label}</p>
                    <p className="text-xs text-gray-600 dark:text-gray-400">{stat.description}</p>
                  </div>
                </div>
                
                {/* Animated status indicator */}
                <motion.div
                  animate={{ 
                    scale: [1, 1.3, 1],
                    opacity: [0.6, 1, 0.6]
                  }}
                  transition={{ 
                    duration: 2, 
                    delay: i * 0.3,
                    repeat: Infinity
                  }}
                  className={`w-3 h-3 rounded-full ${
                    stat.trend === 'upward' ? 'bg-emerald-500' :
                    stat.trend === 'downward' ? 'bg-red-500' :
                    stat.trend === 'warning' ? 'bg-amber-500' :
                    stat.trend === 'optimal' ? 'bg-green-500' :
                    'bg-gray-500'
                  } shadow-lg`}
                />
              </div>
              
              {/* Value with animation */}
              <div className="flex items-baseline gap-3 mb-3">
                <motion.span 
                  initial={{ opacity: 0, y: 20 }}
                  animate={{ opacity: 1, y: 0 }}
                  transition={{ delay: 0.3 + i * 0.1, duration: 0.6 }}
                  className="text-4xl font-black text-gray-900 dark:text-white tracking-tight"
                >
                  {stat.value}
                </motion.span>
                {stat.change !== 0 && (
                  <motion.div 
                    initial={{ opacity: 0, x: -10 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 0.5 + i * 0.1 }}
                    className={`flex items-center gap-1 px-3 py-1.5 rounded-xl font-bold text-xs ${
                      stat.change > 0 
                        ? 'bg-gradient-to-r from-emerald-500 to-green-500 text-white shadow-lg' 
                        : 'bg-gradient-to-r from-red-500 to-rose-500 text-white shadow-lg'
                    }`}
                  >
                    {stat.change > 0 ? <ArrowUpRight className="w-3 h-3" /> : <ArrowDownRight className="w-3 h-3" />}
                    {Math.abs(stat.change).toFixed(1)}%
                  </motion.div>
                )}
              </div>
              
              {/* Progress bar */}
              <motion.div
                initial={{ width: 0 }}
                animate={{ width: '100%' }}
                transition={{ delay: 0.8 + i * 0.1, duration: 0.8 }}
                className="h-1 bg-gradient-to-r rounded-full"
                style={{
                  background: `linear-gradient(90deg, ${stat.bgGradient})`
                }}
              />
            </div>
            
            {/* Sparkle effects on hover */}
            <AnimatePresence>
              {hoveredCard === i && (
                <motion.div
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  className="absolute inset-0 pointer-events-none"
                >
                  <Sparkles className="absolute top-2 right-2 w-4 h-4 text-yellow-400" />
                  <Zap className="absolute bottom-2 left-2 w-3 h-3 text-blue-400" />
                </motion.div>
              )}
            </AnimatePresence>
          </div>
        </motion.div>
      ))}
    </motion.div>
  );
};

