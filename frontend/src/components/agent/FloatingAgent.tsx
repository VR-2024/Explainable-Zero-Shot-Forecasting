import React, { useState } from 'react';
import { AnimatePresence, motion } from 'framer-motion';
import { Bot, ChevronRight, MessageCircle, Minus, X } from 'lucide-react';
import { AgentChat } from './AgentChat';
import { checkAgentHealth } from '../../services/api';

export const FloatingAgent: React.FC = () => {
  const [open, setOpen] = useState(false);
  const [minimized, setMinimized] = useState(false);
  const [offline, setOffline] = useState(true);

  const handleOpen = async () => {
    setOpen(true);
    setMinimized(false);
    try {
      await checkAgentHealth();
      setOffline(false);
    } catch {
      setOffline(true);
    }
  };

  return (
    <>
      <AnimatePresence>
        {!open && (
          <motion.button
            key="fab"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 8 }}
            whileHover={{ y: -2 }}
            whileTap={{ scale: 0.98 }}
            onClick={handleOpen}
            className="fixed bottom-6 right-6 z-30 flex items-center gap-2 rounded-lg border border-border bg-background/95 px-3 py-2 text-sm font-medium text-foreground shadow-lg backdrop-blur transition-colors hover:bg-muted"
            title="AI Assistant"
          >
            <Bot className="h-4 w-4 text-accent" />
            Assistant
          </motion.button>
        )}
      </AnimatePresence>

      <AnimatePresence>
        {open && (
          <motion.div
            key="panel"
            initial={{ opacity: 0, y: 16 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: 16 }}
            transition={{ duration: 0.2 }}
            className="fixed bottom-6 right-6 z-30 flex flex-col overflow-hidden rounded-xl border border-border bg-background shadow-2xl"
            style={{ width: '440px', maxHeight: '72vh' }}
          >
            <div className="border-b border-border bg-background px-4 py-3">
              <div className="flex items-center justify-between gap-3">
                <div className="flex items-center gap-3">
                  <div className="rounded-lg border border-border bg-muted p-2">
                    <MessageCircle className="h-4 w-4 text-accent" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="text-sm font-semibold text-foreground">AI Assistant</h3>
                      <span className={`h-2 w-2 rounded-full ${offline ? 'bg-amber-500' : 'bg-green-500'}`} />
                    </div>
                    <p className="text-xs text-muted-foreground">{offline ? 'NIM proxy mode' : 'Agent backend online'}</p>
                  </div>
                </div>

                <div className="flex items-center gap-1">
                  <button
                    onClick={() => setMinimized(m => !m)}
                    className="rounded-md p-2 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
                    title={minimized ? 'Expand' : 'Minimize'}
                  >
                    {minimized ? <ChevronRight className="h-4 w-4 rotate-90" /> : <Minus className="h-4 w-4" />}
                  </button>
                  <button
                    onClick={() => setOpen(false)}
                    className="rounded-md p-2 text-muted-foreground transition-colors hover:bg-muted hover:text-foreground"
                    title="Close"
                  >
                    <X className="h-4 w-4" />
                  </button>
                </div>
              </div>
            </div>

            <AnimatePresence>
              {!minimized && (
                <motion.div
                  initial={{ height: 0, opacity: 0 }}
                  animate={{ height: 580, opacity: 1 }}
                  exit={{ height: 0, opacity: 0 }}
                  transition={{ duration: 0.2 }}
                  className="overflow-hidden"
                >
                  <AgentChat agentOffline={offline} />
                </motion.div>
              )}
            </AnimatePresence>
          </motion.div>
        )}
      </AnimatePresence>
    </>
  );
};
