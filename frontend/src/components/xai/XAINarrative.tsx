import React, { useRef } from 'react';
import { motion } from 'framer-motion';
import { useDashboardStore } from '../../store/useDashboardStore';
import { Bot, Cpu, Sparkles, Brain, ChevronLeft, ChevronRight, Activity } from 'lucide-react';

const ICON_MAP: Record<string, any> = {
  Bot,
  Cpu,
  Sparkles,
  Brain,
};

export const XAINarrative: React.FC = () => {
  const { forecastData, isLoading } = useDashboardStore();
  const scrollRef = useRef<HTMLDivElement>(null);

  if (isLoading || !forecastData) {
    return (
      <div className="h-64 bg-secondary/20 rounded-xl animate-pulse flex items-center justify-center border border-border">
        <Activity className="w-8 h-8 text-muted animate-spin" />
      </div>
    );
  }

  const scroll = (direction: 'left' | 'right') => {
    if (scrollRef.current) {
      const scrollAmount = 350;
      scrollRef.current.scrollBy({
        left: direction === 'left' ? -scrollAmount : scrollAmount,
        behavior: 'smooth'
      });
    }
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: { 
      opacity: 1,
      transition: { staggerChildren: 0.1, delayChildren: 0.3 }
    }
  };

  const itemVariants = {
    hidden: { opacity: 0, scale: 0.9, x: 20 },
    visible: { opacity: 1, scale: 1, x: 0 }
  };

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.6, delay: 0.4 }}
      className="flex flex-col h-full bg-background rounded-xl border border-border shadow-sm overflow-hidden"
    >
      <div className="px-6 py-4 border-b border-border flex justify-between items-center bg-secondary/20">
        <div>
          <h3 className="text-lg font-bold text-foreground flex items-center gap-2">
            Layer 3: Narrative Attribution
            <Sparkles className="w-4 h-4 text-accent" />
          </h3>
          <p className="text-xs text-muted-foreground uppercase tracking-wider font-semibold italic">Executive Insights & Milestones</p>
        </div>
        <div className="flex gap-1.5">
          <button 
            onClick={() => scroll('left')}
            className="p-1.5 bg-secondary text-secondary-foreground rounded-full hover:bg-muted transition-colors"
          >
            <ChevronLeft className="w-4 h-4" />
          </button>
          <button 
            onClick={() => scroll('right')}
            className="p-1.5 bg-secondary text-secondary-foreground rounded-full hover:bg-muted transition-colors"
          >
            <ChevronRight className="w-4 h-4" />
          </button>
        </div>
      </div>
      
      <motion.div 
        variants={containerVariants}
        initial="hidden"
        animate="visible"
        className="flex-1 overflow-x-auto no-scrollbar py-8 px-6 flex items-start gap-8" 
        ref={scrollRef}
      >
        {forecastData.events.map((event, idx) => {
          const Icon = ICON_MAP[event.icon || 'Bot'] || Bot;
          return (
            <motion.div 
              key={event.id} 
              variants={itemVariants}
              className="min-w-[320px] max-w-[320px] relative group"
            >
              {/* Timeline Line */}
              {idx < forecastData.events.length - 1 && (
                <div className="absolute top-6 left-full w-8 h-[2px] bg-border group-hover:bg-primary/20 transition-colors"></div>
              )}
              
              <div className="flex flex-col gap-4">
                <div className="flex items-center gap-3">
                  <div className={`p-3 rounded-xl bg-secondary text-primary group-hover:bg-primary group-hover:text-primary-foreground transition-all shadow-sm ${idx === 0 ? 'ring-2 ring-primary/20' : ''}`}>
                    <Icon className="w-6 h-6" />
                  </div>
                  <div>
                    <span className="text-xs font-bold text-muted-foreground tracking-tighter uppercase">{event.date}</span>
                    <h4 className="font-bold text-foreground leading-tight group-hover:text-primary transition-colors">{event.title}</h4>
                  </div>
                </div>
                
                <div className="p-4 rounded-xl bg-secondary/50 border border-border text-sm text-foreground group-hover:border-primary/20 transition-all min-h-[100px]">
                  {event.description}
                </div>
                
                <div className="flex items-center justify-between mt-1">
                  <div className="flex flex-col">
                    <span className="text-[10px] uppercase font-bold text-muted-foreground tracking-widest">Attribution</span>
                    <span className="text-lg font-black text-primary">+{Math.round(event.attribution * 100)}%</span>
                  </div>
                  <div className="h-1 flex-1 mx-4 bg-secondary rounded-full overflow-hidden">
                    <motion.div 
                      initial={{ width: 0 }}
                      animate={{ width: `${event.attribution * 100}%` }}
                      transition={{ duration: 1.5, delay: 0.8 + idx * 0.1, ease: "easeOut" }}
                      className="h-full bg-primary rounded-full shadow-[0_0_10px_rgba(124,58,237,0.5)]" 
                    />
                  </div>
                </div>
              </div>
            </motion.div>
          );
        })}
      </motion.div>
      
      <div className="px-6 py-4 bg-sidebar text-sidebar-foreground text-xs border-t border-border">
        <p>
          <span className="text-accent font-bold">PRO TIP:</span> Click on a milestone to drill down into keyword-specific residual spikes for that period.
        </p>
      </div>
    </motion.div>
  );
};
