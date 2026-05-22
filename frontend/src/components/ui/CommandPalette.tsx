import React, { useState, useEffect, useRef } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Search, Command, LayoutDashboard, History, BarChart2, Layers, Activity, FileText, Settings, Moon, Sun, X, ArrowRight } from 'lucide-react';
import { useDashboardStore } from '../../store/useDashboardStore';

interface CommandItem {
  id: string;
  title: string;
  description: string;
  icon: React.ReactNode;
  category: 'Pages' | 'Actions' | 'Keywords';
  action: () => void;
}

export const CommandPalette: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [selectedIndex, setSelectedIndex] = useState(0);
  const { setKeyword, toggleTheme, theme } = useDashboardStore();
  const inputRef = useRef<HTMLInputElement>(null);

  const keywords = ['ChatGPT', 'Generative AI', 'Large Language Models', 'Computer Vision', 'Agentic AI', 'Natural Language Processing'];

  const commands: CommandItem[] = [
    { id: 'forecast', title: 'Forecast Overview', description: 'View predictive adoption trends', icon: <LayoutDashboard className="w-4 h-4" />, category: 'Pages', action: () => { /* Switch tab logic if needed, but for now just close */ } },
    { id: 'history', title: 'Historical Data', description: 'Analyze past performance', icon: <History className="w-4 h-4" />, category: 'Pages', action: () => {} },
    { id: 'comparison', title: 'Model Comparison', description: 'Compare different architectures', icon: <BarChart2 className="w-4 h-4" />, category: 'Pages', action: () => {} },
    { id: 'xai', title: 'XAI Explainer', description: 'Understand model decisions', icon: <Layers className="w-4 h-4" />, category: 'Pages', action: () => {} },
    { id: 'system', title: 'System Monitoring', description: 'Check engine health', icon: <Activity className="w-4 h-4" />, category: 'Pages', action: () => {} },
    { id: 'theme', title: theme === 'dark' ? 'Switch to Light Mode' : 'Switch to Dark Mode', description: 'Toggle visual theme', icon: theme === 'dark' ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />, category: 'Actions', action: () => toggleTheme() },
    { id: 'report', title: 'Generate Report', description: 'Export intelligence PDF', icon: <FileText className="w-4 h-4" />, category: 'Actions', action: () => {} },
    { id: 'settings', title: 'Settings', description: 'Configure dashboard parameters', icon: <Settings className="w-4 h-4" />, category: 'Pages', action: () => {} },
    ...keywords.map(k => ({
      id: `keyword-${k}`,
      title: k,
      description: `Analyze adoption for ${k}`,
      icon: <Search className="w-4 h-4" />,
      category: 'Keywords' as const,
      action: () => setKeyword(k)
    }))
  ];

  const filteredCommands = commands.filter(c => 
    c.title.toLowerCase().includes(search.toLowerCase()) || 
    c.description.toLowerCase().includes(search.toLowerCase()) ||
    c.category.toLowerCase().includes(search.toLowerCase())
  );

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.metaKey || e.ctrlKey) && e.key === 'k') {
        e.preventDefault();
        setIsOpen(prev => !prev);
      }
      if (e.key === 'Escape') {
        setIsOpen(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  useEffect(() => {
    if (isOpen) {
      setSearch('');
      setSelectedIndex(0);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [isOpen]);

  const handleAction = (command: CommandItem) => {
    command.action();
    setIsOpen(false);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'ArrowDown') {
      e.preventDefault();
      setSelectedIndex(prev => (prev + 1) % filteredCommands.length);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      setSelectedIndex(prev => (prev - 1 + filteredCommands.length) % filteredCommands.length);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      if (filteredCommands[selectedIndex]) {
        handleAction(filteredCommands[selectedIndex]);
      }
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <div className="fixed inset-0 z-[200] flex items-start justify-center pt-[15vh] px-4">
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            className="absolute inset-0 bg-background/60 backdrop-blur-md"
            onClick={() => setIsOpen(false)}
          />

          <motion.div
            initial={{ opacity: 0, scale: 0.95, y: -20 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.95, y: -20 }}
            className="relative w-full max-w-2xl bg-sidebar border border-border rounded-2xl shadow-2xl overflow-hidden"
          >
            <div className="p-4 border-b border-border flex items-center gap-3">
              <Search className="w-5 h-5 text-muted-foreground" />
              <input
                ref={inputRef}
                type="text"
                placeholder="Search commands, pages, or keywords... (Ctrl+K)"
                value={search}
                onChange={(e) => {
                  setSearch(e.target.value);
                  setSelectedIndex(0);
                }}
                onKeyDown={handleKeyDown}
                className="flex-1 bg-transparent border-none outline-none text-foreground placeholder:text-muted-foreground text-lg"
              />
              <div className="flex items-center gap-1.5 px-1.5 py-0.5 bg-muted border border-border rounded text-[10px] text-muted-foreground font-bold">
                <Command className="w-3 h-3" />
                <span>K</span>
              </div>
              <button 
                onClick={() => setIsOpen(false)}
                className="p-1 hover:bg-muted rounded-lg transition-colors"
              >
                <X className="w-5 h-5 text-muted-foreground" />
              </button>
            </div>

            <div className="max-h-[60vh] overflow-y-auto p-2 no-scrollbar">
              {filteredCommands.length === 0 ? (
                <div className="py-12 text-center">
                  <p className="text-muted-foreground font-medium">No results found for "{search}"</p>
                </div>
              ) : (
                <div className="space-y-4 py-2">
                  {['Pages', 'Actions', 'Keywords'].map(category => {
                    const categoryCommands = filteredCommands.filter(c => c.category === category);
                    if (categoryCommands.length === 0) return null;

                    return (
                      <div key={category}>
                        <h4 className="px-3 py-1 text-[10px] font-black uppercase tracking-[0.2em] text-muted-foreground/60 mb-1">
                          {category}
                        </h4>
                        <div className="space-y-1">
                          {categoryCommands.map((command) => {
                            const index = filteredCommands.indexOf(command);
                            const isSelected = index === selectedIndex;

                            return (
                              <button
                                key={command.id}
                                onClick={() => handleAction(command)}
                                onMouseEnter={() => setSelectedIndex(index)}
                                className={`w-full flex items-center gap-4 px-3 py-3 rounded-xl transition-all text-left group ${
                                  isSelected ? 'bg-accent text-accent-foreground shadow-[0_0_20px_rgba(0,255,192,0.2)] scale-[1.01]' : 'hover:bg-muted text-muted-foreground'
                                }`}
                              >
                                <div className={`p-2 rounded-lg border transition-colors ${
                                  isSelected ? 'bg-accent-foreground/10 border-accent-foreground/20' : 'bg-muted border-border'
                                }`}>
                                  {command.icon}
                                </div>
                                <div className="flex-1 min-w-0">
                                  <div className={`font-black uppercase tracking-tighter leading-tight ${isSelected ? 'text-accent-foreground' : 'text-foreground'}`}>
                                    {command.title}
                                  </div>
                                  <div className={`text-[10px] font-bold truncate ${isSelected ? 'opacity-80' : 'opacity-60'}`}>
                                    {command.description}
                                  </div>
                                </div>
                                {isSelected && (
                                  <motion.div 
                                    layoutId="arrow"
                                    initial={{ x: -10, opacity: 0 }}
                                    animate={{ x: 0, opacity: 1 }}
                                    className="flex items-center gap-2"
                                  >
                                    <span className="text-[10px] font-black uppercase tracking-widest">Execute</span>
                                    <ArrowRight className="w-4 h-4" />
                                  </motion.div>
                                )}
                              </button>
                            );
                          })}
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}
            </div>

            <div className="p-4 border-t border-border bg-muted/30 flex items-center justify-between text-[10px] font-bold text-muted-foreground uppercase tracking-widest">
              <div className="flex items-center gap-4">
                <div className="flex items-center gap-1.5">
                  <span className="px-1.5 py-0.5 bg-background border border-border rounded">↑↓</span>
                  <span>Navigate</span>
                </div>
                <div className="flex items-center gap-1.5">
                  <span className="px-1.5 py-0.5 bg-background border border-border rounded">Enter</span>
                  <span>Select</span>
                </div>
              </div>
              <div className="flex items-center gap-1.5">
                <span className="px-1.5 py-0.5 bg-background border border-border rounded">Esc</span>
                <span>Close</span>
              </div>
            </div>
          </motion.div>
        </div>
      )}
    </AnimatePresence>
  );
};
