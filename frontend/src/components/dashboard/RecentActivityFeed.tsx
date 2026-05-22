import React from 'react';
import { motion } from 'framer-motion';
import { Clock, CheckCircle2, AlertCircle } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

export const RecentActivityFeed: React.FC = () => {
  const activities = useDashboardStore((state) => state.recentActivities);

  return (
    <div className="bg-sidebar rounded-lg border border-border/80 p-6 shadow-sm">
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-2">
          <Clock className="w-4 h-4 text-accent" />
          <h3 className="text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground">Recent Activity Feed</h3>
        </div>
      </div>
      <div className="space-y-4">
        {activities.length === 0 && (
          <div className="p-4 bg-background/50 rounded-lg border border-dashed border-border text-[10px] font-bold uppercase tracking-widest text-muted-foreground">
            No forecast runs in this session
          </div>
        )}
        {activities.map((activity, i) => (
          <motion.div
            key={activity.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: i * 0.1 }}
            className="flex items-center justify-between p-4 bg-background/50 rounded-lg border border-border hover:border-accent/40 hover:bg-background/70 transition-colors group"
          >
            <div className="flex items-center gap-4">
              <div className={`p-2 rounded-md ${activity.status === 'success' ? 'bg-accent/10 text-accent' : 'bg-rose-500/10 text-rose-500'}`}>
                {activity.status === 'success' ? <CheckCircle2 className="w-4 h-4" /> : <AlertCircle className="w-4 h-4" />}
              </div>
              <div>
                <h4 className="text-[11px] font-black uppercase tracking-tight text-foreground max-w-[150px] truncate">{activity.keyword} Forecast</h4>
                <p className="text-[9px] font-bold text-muted-foreground uppercase tracking-widest">{activity.timestamp}</p>
              </div>
            </div>
            <div className="flex items-center gap-6">
              <div className="text-right">
                <div className="text-[10px] font-black text-foreground uppercase tracking-tighter">{activity.executionTime}</div>
                <div className="text-[8px] font-bold text-muted-foreground uppercase tracking-widest">Execution Time</div>
              </div>
              <div className={`px-2 py-0.5 rounded text-[8px] font-black uppercase tracking-widest border ${
                activity.status === 'success' ? 'bg-accent/20 text-accent border-accent/30' : 'bg-rose-500/20 text-rose-500 border-rose-500/30'
              }`}>
                {activity.status}
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
};
