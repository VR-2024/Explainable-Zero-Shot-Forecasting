import React, { useState, useEffect } from 'react';
import { motion } from 'framer-motion';
import { useDashboardStore } from '../../store/useDashboardStore';
import { 
  LayoutDashboard, 
  Play, 
  History, 
  BarChart2, 
  Layers, 
  Database, 
  Shield, 
  Activity, 
  FileText, 
  Settings,
  Bot,
} from 'lucide-react';

const navItems = [
  { id: 'forecast',   label: 'Overview',     icon: LayoutDashboard, shortcut: '1' },
  { id: 'agent',      label: 'AI Assistant', icon: Bot,             shortcut: 'A' },
  { id: 'run',        label: 'Forecast',     icon: Play,            shortcut: '2' },
  { id: 'history',    label: 'History',      icon: History,         shortcut: '3' },
  { id: 'comparison', label: 'Compare',      icon: BarChart2,       shortcut: '4' },
  { id: 'xai',        label: 'XAI',          icon: Layers,          shortcut: '5' },
  { id: 'data',       label: 'Data',         icon: Database,        shortcut: '6' },
  { id: 'validation', label: 'Validate',     icon: Shield,          shortcut: '7' },
  { id: 'system',     label: 'System',       icon: Activity,        shortcut: '8' },
  { id: 'reports',    label: 'Reports',      icon: FileText,        shortcut: '9' },
  { id: 'settings',   label: 'Settings',     icon: Settings,        shortcut: '0' },
];

interface SidebarProps {
  activeTab: string;
  onTabChange: (tab: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ activeTab, onTabChange }) => {
  const { theme, backendAvailable } = useDashboardStore();
  const [isCollapsed, setIsCollapsed] = useState(false);

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.ctrlKey || e.metaKey) {
        const shortcutMap: { [key: string]: string } = {
          '1': 'forecast', '2': 'run', '3': 'history', '4': 'comparison',
          '5': 'xai', '6': 'data', '7': 'validation', '8': 'system',
          '9': 'reports', '0': 'settings'
        };
        
        if (shortcutMap[e.key]) {
          e.preventDefault();
          onTabChange(shortcutMap[e.key]);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [onTabChange]);

  return (
    <motion.div
      initial={{ x: -20, opacity: 0 }}
      animate={{ x: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      className={`w-64 min-h-screen bg-background/80 backdrop-blur-xl border-r border-border/50 flex flex-col ${
        theme === 'dark' ? 'text-foreground' : 'text-foreground'
      }`}
    >
      {/* Minimal Logo Section */}
      <div className="p-4 border-b border-border/30">
        <div className="flex items-center justify-between">
          <div className={`flex items-center gap-2 ${isCollapsed ? 'hidden' : ''}`}>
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
              className="p-2 bg-gradient-to-br from-accent to-primary rounded-lg shadow-lg shadow-accent/20"
            >
              <LayoutDashboard className="w-5 h-5 text-white" />
            </motion.div>
            <div>
              <h1 className="text-lg font-bold">Dashboard</h1>
              <p className="text-[10px] text-muted-foreground">Analytics</p>
            </div>
          </div>
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={() => setIsCollapsed(!isCollapsed)}
            className="p-1.5 rounded-lg hover:bg-muted/50 transition-colors"
          >
            <svg className={`w-4 h-4 transition-transform ${isCollapsed ? 'rotate-180' : ''}`} fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 19l-7-7 7-7" />
            </svg>
          </motion.button>
        </div>
      </div>

      {/* Clean Navigation Items */}
      <nav className={`flex-1 p-3 space-y-1 ${isCollapsed ? 'px-2' : ''}`}>
        {navItems.map((item, index) => {
          const Icon = item.icon;
          const isActive = activeTab === item.id;
          
          return (
            <motion.div
              key={item.id}
              className="relative"
              whileHover={{ scale: 1.02 }}
              whileTap={{ scale: 0.98 }}
            >
              <motion.button
                onClick={() => onTabChange(item.id)}
                className={`w-full flex items-center ${isCollapsed ? 'justify-center' : ''} gap-3 px-3 py-2.5 rounded-xl text-left transition-all relative ${
                  isActive
                    ? 'bg-gradient-to-r from-accent/20 to-primary/20 text-accent border border-accent/30 shadow-lg shadow-accent/10'
                    : item.id === 'agent'
                    ? 'text-violet-400 hover:text-violet-300 hover:bg-violet-500/10 border border-transparent hover:border-violet-500/20'
                    : 'text-muted-foreground hover:text-foreground hover:bg-muted/50'
                }`}
                title={`${item.label} (Ctrl+${item.shortcut})`}
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: index * 0.05 }}
              >
                <Icon className="w-4 h-4 flex-shrink-0" />
                {!isCollapsed && (
                  <>
                    <span className="font-medium text-sm">{item.label}</span>
                    {isActive && (
                      <motion.div
                        layoutId="activeTab"
                        className="ml-auto w-1.5 h-1.5 bg-accent rounded-full"
                        initial={{ scale: 0 }}
                        animate={{ scale: 1 }}
                        transition={{ duration: 0.3 }}
                      />
                    )}
                  </>
                )}
              </motion.button>
              
              {/* Minimal tooltip for collapsed state */}
              {isCollapsed && (
                <motion.div
                  initial={{ opacity: 0, x: -10 }}
                  animate={{ opacity: 0, x: -10 }}
                  whileHover={{ opacity: 1, x: 0 }}
                  className="absolute left-full ml-2 top-1/2 -translate-y-1/2 bg-popover border border-border rounded-lg px-3 py-1.5 text-sm whitespace-nowrap z-50 shadow-lg"
                >
                  <div className="font-medium">{item.label}</div>
                  <div className="text-xs text-muted-foreground">Ctrl+{item.shortcut}</div>
                </motion.div>
              )}
            </motion.div>
          );
        })}
      </nav>

      {/* Minimal Bottom Section */}
      <div className={`p-3 border-t border-border/30 ${isCollapsed ? 'px-2' : ''}`}>
        {!isCollapsed ? (
          <div className="flex items-center gap-2 p-2 rounded-lg bg-muted/30">
            <div className={`w-2 h-2 rounded-full ${backendAvailable ? 'bg-green-500 shadow-green-500/50' : 'bg-amber-500 shadow-amber-500/50'} shadow-lg`} />
            <span className="text-xs font-medium text-muted-foreground">{backendAvailable ? 'Backend Online' : 'Backend Pending'}</span>
          </div>
        ) : (
          <div className="flex justify-center">
            <div className={`w-2 h-2 rounded-full ${backendAvailable ? 'bg-green-500' : 'bg-amber-500'} shadow-lg`} />
          </div>
        )}
      </div>
    </motion.div>
  );
};
