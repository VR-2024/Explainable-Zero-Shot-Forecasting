import React, { useState } from 'react';

const TabsContext = React.createContext<{
  value: string;
  setValue: (value: string) => void;
}>({
  value: '',
  setValue: () => {},
});

export const Tabs = ({ children, defaultValue }: { children: React.ReactNode; defaultValue: string }) => {
  const [value, setValue] = useState(defaultValue);
  return (
    <TabsContext.Provider value={{ value, setValue }}>
      <div className="flex flex-col gap-6">{children}</div>
    </TabsContext.Provider>
  );
};

export const TabsList = ({ children, className = "" }: { children: React.ReactNode; className?: string }) => (
  <div className={`flex bg-muted p-1 rounded-2xl w-fit self-center md:self-start shadow-inner border border-border backdrop-blur-sm ${className}`}>
    {children}
  </div>
);

export const TabsTrigger = ({ children, value }: { children: React.ReactNode; value: string }) => {
  const context = React.useContext(TabsContext);
  const active = context.value === value;
  return (
    <button
      onClick={() => context.setValue(value)}
      className={`flex items-center gap-2 px-6 py-2.5 rounded-xl text-xs font-black uppercase tracking-widest transition-all ${
        active 
          ? 'bg-background text-accent shadow-[0_5px_15px_rgba(0,0,255,0.05)] border border-border drop-shadow-[0_0_8px_rgba(0,255,192,0.3)]' 
          : 'text-muted-foreground hover:text-foreground'
      }`}
    >
      {children}
    </button>
  );
};

export const TabsContent = ({ children, value }: { children: React.ReactNode; value: string }) => {
  const context = React.useContext(TabsContext);
  if (context.value !== value) return null;
  return <div className="w-full h-full">{children}</div>;
};
