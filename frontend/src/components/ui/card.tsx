import React from 'react';

export const Card = ({ children, className = "" }: any) => (
  <div className={`bg-background rounded-xl border border-border shadow-sm overflow-hidden ${className}`}>
    {children}
  </div>
);

export const CardHeader = ({ children, className = "" }: any) => (
  <div className={`px-6 py-4 border-b border-border flex justify-between items-center ${className}`}>
    {children}
  </div>
);

export const CardTitle = ({ children, className = "" }: any) => (
  <h3 className={`text-lg font-bold text-foreground ${className}`}>
    {children}
  </h3>
);

export const CardContent = ({ children, className = "" }: any) => (
  <div className={`p-6 ${className}`}>
    {children}
  </div>
);
