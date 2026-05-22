import React, { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Keyboard, X, Command } from 'lucide-react';

interface Shortcut {
  key: string;
  description: string;
  category: string;
}

const shortcuts: Shortcut[] = [
  { key: '/', description: 'Focus search bar', category: 'Navigation' },
  { key: 'Ctrl+1', description: 'Forecast Overview', category: 'Navigation' },
  { key: 'Ctrl+2', description: 'Run Forecast', category: 'Navigation' },
  { key: 'Ctrl+3', description: 'History', category: 'Navigation' },
  { key: 'Ctrl+4', description: 'Comparison', category: 'Navigation' },
  { key: 'Ctrl+5', description: 'XAI Explainer', category: 'Navigation' },
  { key: 'Ctrl+6', description: 'Data Sources', category: 'Navigation' },
  { key: 'Ctrl+7', description: 'Validation', category: 'Navigation' },
  { key: 'Ctrl+8', description: 'System', category: 'Navigation' },
  { key: 'Ctrl+9', description: 'Reports', category: 'Navigation' },
  { key: 'Ctrl+0', description: 'Settings', category: 'Navigation' },
  { key: 'Ctrl+R', description: 'Refresh forecast', category: 'Actions' },
  { key: 'Escape', description: 'Close dropdowns/modals', category: 'General' },
];

export const KeyboardShortcuts: React.FC = () => {
  const [isOpen, setIsOpen] = useState(false);
  const [isMac, setIsMac] = useState(false);

  useEffect(() => {
    setIsMac(navigator.platform.toUpperCase().indexOf('MAC') >= 0);
    
    const handleKeyDown = (e: KeyboardEvent) => {
      // Open shortcuts help with Ctrl+? or Cmd+?
      if ((e.ctrlKey || e.metaKey) && e.key === '?') {
        e.preventDefault();
        setIsOpen(!isOpen);
      }
      // Close with Escape
      if (e.key === 'Escape') {
        setIsOpen(false);
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isOpen]);

  const categories = Array.from(new Set(shortcuts.map(s => s.category)));

  return (
    <>
      {/* Keyboard shortcuts help button */}
      <motion.button
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        onClick={() => setIsOpen(true)}
        className="fixed bottom-4 right-4 z-35 p-3 bg-accent text-accent-foreground rounded-full shadow-lg hover:shadow-xl transition-shadow"
        title="Keyboard shortcuts (Ctrl+?)"
      >
        <Keyboard className="w-5 h-5" />
      </motion.button>

      {/* Shortcuts modal */}
      <AnimatePresence>
        {isOpen && (
          <>
            {/* Backdrop */}
            <motion.div
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              className="fixed inset-0 bg-black/50 z-40"
              onClick={() => setIsOpen(false)}
            />
            
            {/* Modal */}
            <motion.div
              initial={{ opacity: 0, scale: 0.9, y: 20 }}
              animate={{ opacity: 1, scale: 1, y: 0 }}
              exit={{ opacity: 0, scale: 0.9, y: 20 }}
              transition={{ duration: 0.2 }}
              className="fixed inset-4 md:inset-auto md:top-1/2 md:left-1/2 md:-translate-x-1/2 md:-translate-y-1/2 md:w-[600px] md:max-h-[80vh] bg-background border border-border rounded-xl shadow-2xl z-50 overflow-hidden"
            >
              {/* Header */}
              <div className="flex items-center justify-between p-6 border-b border-border bg-muted/30">
                <div className="flex items-center gap-3">
                  <div className="p-2 bg-accent rounded-lg">
                    <Keyboard className="w-5 h-5 text-accent-foreground" />
                  </div>
                  <div>
                    <h2 className="text-lg font-bold">Keyboard Shortcuts</h2>
                    <p className="text-sm text-muted-foreground">Quick navigation and actions</p>
                  </div>
                </div>
                <motion.button
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                  onClick={() => setIsOpen(false)}
                  className="p-2 rounded-lg hover:bg-muted transition-colors"
                >
                  <X className="w-5 h-5" />
                </motion.button>
              </div>

              {/* Content */}
              <div className="p-6 overflow-y-auto max-h-[60vh]">
                {categories.map(category => (
                  <div key={category} className="mb-6 last:mb-0">
                    <h3 className="text-sm font-bold text-muted-foreground uppercase tracking-wider mb-3">
                      {category}
                    </h3>
                    <div className="space-y-2">
                      {shortcuts
                        .filter(shortcut => shortcut.category === category)
                        .map((shortcut, index) => (
                          <motion.div
                            key={shortcut.key}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ delay: index * 0.05 }}
                            className="flex items-center justify-between p-3 rounded-lg hover:bg-muted/50 transition-colors"
                          >
                            <span className="text-sm">{shortcut.description}</span>
                            <div className="flex items-center gap-1">
                              {shortcut.key.includes('Ctrl') ? (
                                <>
                                  <kbd className="px-2 py-1 text-xs font-mono bg-background border border-border rounded">
                                    {isMac ? <Command className="w-3 h-3" /> : 'Ctrl'}
                                  </kbd>
                                  <span className="text-xs text-muted-foreground">+</span>
                                  <kbd className="px-2 py-1 text-xs font-mono bg-background border border-border rounded">
                                    {shortcut.key.split('+')[1]}
                                  </kbd>
                                </>
                              ) : (
                                <kbd className="px-3 py-1 text-xs font-mono bg-background border border-border rounded">
                                  {shortcut.key}
                                </kbd>
                              )}
                            </div>
                          </motion.div>
                        ))}
                    </div>
                  </div>
                ))}
              </div>

              {/* Footer */}
              <div className="p-4 border-t border-border bg-muted/20">
                <p className="text-xs text-muted-foreground text-center">
                  Press <kbd className="px-2 py-1 text-xs bg-background border border-border rounded">Ctrl+?</kbd> or <kbd className="px-2 py-1 text-xs bg-background border border-border rounded">Cmd+?</kbd> to toggle this help
                </p>
              </div>
            </motion.div>
          </>
        )}
      </AnimatePresence>
    </>
  );
};
