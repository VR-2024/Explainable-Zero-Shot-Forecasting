import React, { useEffect, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDashboardStore } from '../../store/useDashboardStore';
import { Search, Brain, Clock, Database, Download, Moon, Sun, Keyboard, Calendar, ChevronDown, TrendingUp, BookOpen, Github, DollarSign, Briefcase, Layers } from 'lucide-react';
import { Dataset, Horizon } from '../../types';

const SOURCE_CONFIG: { id: Dataset; label: string; icon: React.ReactNode; description: string }[] = [
  { id: 'Trends',  label: 'Trends',  icon: <TrendingUp className="w-3 h-3" />,  description: 'Google Trends search interest' },
  { id: 'arXiv',   label: 'arXiv',   icon: <BookOpen className="w-3 h-3" />,    description: 'Research paper volume' },
  { id: 'GitHub',  label: 'GitHub',  icon: <Github className="w-3 h-3" />,      description: 'Repository activity' },
  { id: 'Funding', label: 'Funding', icon: <DollarSign className="w-3 h-3" />,  description: 'AI investment rounds' },
  { id: 'Jobs',    label: 'Jobs',    icon: <Briefcase className="w-3 h-3" />,   description: 'AI job postings' },
  { id: 'All',     label: 'All',     icon: <Layers className="w-3 h-3" />,      description: 'Combined signal' },
];

const CURRENT_YEAR = new Date().getFullYear();
const YEAR_OPTIONS = Array.from({ length: CURRENT_YEAR - 2018 + 1 }, (_, i) => 2019 + i);

export const Navbar: React.FC = () => {
  const {
    keyword, horizon, dataset, startYear, endYear,
    theme, setKeyword, setHorizon, setDataset, setDateRange, toggleTheme,
  } = useDashboardStore();

  const searchInputRef = useRef<HTMLInputElement>(null);
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showSourcePicker, setShowSourcePicker] = useState(false);
  const [draftStart, setDraftStart] = useState(startYear);
  const [draftEnd, setDraftEnd] = useState(endYear);
  const dateRef = useRef<HTMLDivElement>(null);
  const sourceRef = useRef<HTMLDivElement>(null);

  const keywords = ['ChatGPT', 'Generative AI', 'Large Language Models', 'Computer Vision', 'Agentic AI', 'Natural Language Processing', 'GPT-4', 'Gemini', 'Claude', 'LLM'];
  const horizons: Horizon[] = [3, 6, 12];

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === '/' && document.activeElement?.tagName !== 'INPUT') {
        e.preventDefault();
        searchInputRef.current?.focus();
      }
      if (e.key === 'Escape') { setShowDatePicker(false); setShowSourcePicker(false); }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, []);

  // Close dropdowns on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (dateRef.current && !dateRef.current.contains(e.target as Node)) setShowDatePicker(false);
      if (sourceRef.current && !sourceRef.current.contains(e.target as Node)) setShowSourcePicker(false);
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  const applyDateRange = () => {
    if (draftStart <= draftEnd) {
      setDateRange(draftStart, draftEnd);
      setShowDatePicker(false);
    }
  };

  const currentSource = SOURCE_CONFIG.find(s => s.id === dataset) ?? SOURCE_CONFIG[0];

  return (
    <motion.nav
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      className="sticky top-0 z-50 bg-sidebar text-sidebar-foreground px-6 py-4 shadow-lg flex flex-wrap items-center justify-between gap-4 border-b border-border"
    >
      {/* Logo */}
      <div className="flex items-center gap-3">
        <motion.div
          whileHover={{ rotate: 15, scale: 1.1 }}
          className="bg-accent p-2 rounded-lg shadow-[0_0_15px_rgba(124,58,237,0.4)] dark:shadow-[0_0_15px_rgba(0,255,192,0.4)]"
        >
          <Brain className="w-6 h-6 text-accent-foreground" />
        </motion.div>
        <div>
          <h1 className="text-xl font-bold tracking-tight">AI Adoption Forecast</h1>
          <p className="text-xs text-muted-foreground font-medium">Powered by Chronos T5-Large</p>
        </div>
      </div>

      <div className="flex flex-wrap items-center gap-3">

        {/* Keyword Search */}
        <div className="relative group">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-accent transition-colors" />
          <input
            ref={searchInputRef}
            type="text"
            list="keywords-list"
            placeholder="Search keyword..."
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
            className="pl-10 pr-12 py-2 bg-muted border border-border rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-accent w-[200px] text-foreground placeholder:text-muted-foreground/50"
          />
          <div className="absolute right-2 top-1/2 -translate-y-1/2 hidden md:flex items-center gap-1 px-1.5 py-0.5 bg-background/50 border border-border rounded text-[10px] text-muted-foreground pointer-events-none">
            <Keyboard className="w-3 h-3" /><span>/</span>
          </div>
          <datalist id="keywords-list">
            {keywords.map(k => <option key={k} value={k} />)}
          </datalist>
        </div>

        {/* Horizon */}
        <div className="flex items-center bg-muted rounded-lg p-1 border border-border">
          <div className="px-3 py-1 flex items-center gap-1.5 text-xs text-muted-foreground border-r border-border mr-1">
            <Clock className="w-3 h-3" />Horizon
          </div>
          {horizons.map(h => (
            <motion.button
              key={h}
              whileTap={{ scale: 0.95 }}
              onClick={() => setHorizon(h)}
              className={`px-3 py-1 text-xs font-bold rounded-md transition-all ${
                horizon === h ? 'bg-accent text-accent-foreground shadow-sm' : 'text-muted-foreground hover:text-foreground'
              }`}
            >
              {h}m
            </motion.button>
          ))}
        </div>

        {/* Custom Date Range */}
        <div className="relative" ref={dateRef}>
          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={() => { setShowDatePicker(v => !v); setShowSourcePicker(false); }}
            className={`flex items-center gap-2 px-3 py-2 bg-muted border rounded-lg text-xs font-bold transition-all ${
              showDatePicker ? 'border-accent text-accent' : 'border-border text-muted-foreground hover:text-foreground'
            }`}
          >
            <Calendar className="w-3.5 h-3.5" />
            {startYear} – {endYear}
            <ChevronDown className={`w-3 h-3 transition-transform ${showDatePicker ? 'rotate-180' : ''}`} />
          </motion.button>

          <AnimatePresence>
            {showDatePicker && (
              <motion.div
                initial={{ opacity: 0, y: -8, scale: 0.97 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -8, scale: 0.97 }}
                transition={{ duration: 0.15 }}
                className="absolute top-full mt-2 left-0 z-50 bg-sidebar border border-border rounded-xl shadow-2xl p-4 w-64"
              >
                <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground mb-3">Custom Timeline</p>

                <div className="space-y-3">
                  <div>
                    <label className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1 block">Start Year</label>
                    <div className="flex flex-wrap gap-1">
                      {YEAR_OPTIONS.filter(y => y <= draftEnd).map(y => (
                        <button
                          key={y}
                          onClick={() => setDraftStart(y)}
                          className={`px-2 py-1 text-[10px] font-bold rounded-md transition-all ${
                            draftStart === y ? 'bg-accent text-accent-foreground' : 'bg-muted text-muted-foreground hover:text-foreground'
                          }`}
                        >
                          {y}
                        </button>
                      ))}
                    </div>
                  </div>

                  <div>
                    <label className="text-[10px] text-muted-foreground uppercase tracking-wider mb-1 block">End Year</label>
                    <div className="flex flex-wrap gap-1">
                      {YEAR_OPTIONS.filter(y => y >= draftStart).map(y => (
                        <button
                          key={y}
                          onClick={() => setDraftEnd(y)}
                          className={`px-2 py-1 text-[10px] font-bold rounded-md transition-all ${
                            draftEnd === y ? 'bg-accent text-accent-foreground' : 'bg-muted text-muted-foreground hover:text-foreground'
                          }`}
                        >
                          {y}
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex gap-2 mt-4">
                  <button
                    onClick={() => { setDraftStart(2020); setDraftEnd(CURRENT_YEAR); }}
                    className="flex-1 py-1.5 text-[10px] font-bold bg-muted rounded-lg text-muted-foreground hover:text-foreground transition-colors"
                  >
                    Reset
                  </button>
                  <button
                    onClick={applyDateRange}
                    className="flex-1 py-1.5 text-[10px] font-bold bg-accent text-accent-foreground rounded-lg hover:bg-accent/90 transition-colors"
                  >
                    Apply
                  </button>
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Data Source Picker */}
        <div className="relative" ref={sourceRef}>
          <motion.button
            whileTap={{ scale: 0.97 }}
            onClick={() => { setShowSourcePicker(v => !v); setShowDatePicker(false); }}
            className={`flex items-center gap-2 px-3 py-2 bg-muted border rounded-lg text-xs font-bold transition-all ${
              showSourcePicker ? 'border-accent text-accent' : 'border-border text-muted-foreground hover:text-foreground'
            }`}
          >
            <Database className="w-3.5 h-3.5" />
            <span className="flex items-center gap-1">
              {currentSource.icon}
              {currentSource.label}
            </span>
            <ChevronDown className={`w-3 h-3 transition-transform ${showSourcePicker ? 'rotate-180' : ''}`} />
          </motion.button>

          <AnimatePresence>
            {showSourcePicker && (
              <motion.div
                initial={{ opacity: 0, y: -8, scale: 0.97 }}
                animate={{ opacity: 1, y: 0, scale: 1 }}
                exit={{ opacity: 0, y: -8, scale: 0.97 }}
                transition={{ duration: 0.15 }}
                className="absolute top-full mt-2 right-0 z-50 bg-sidebar border border-border rounded-xl shadow-2xl p-2 w-52"
              >
                <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground px-2 py-1.5 mb-1">Data Sources</p>
                {SOURCE_CONFIG.map(src => (
                  <motion.button
                    key={src.id}
                    whileHover={{ x: 2 }}
                    onClick={() => { setDataset(src.id); setShowSourcePicker(false); }}
                    className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all ${
                      dataset === src.id
                        ? 'bg-accent/15 text-accent border border-accent/30'
                        : 'text-muted-foreground hover:bg-muted hover:text-foreground'
                    }`}
                  >
                    <span className={dataset === src.id ? 'text-accent' : ''}>{src.icon}</span>
                    <div>
                      <div className="text-xs font-bold">{src.label}</div>
                      <div className="text-[9px] opacity-70">{src.description}</div>
                    </div>
                    {dataset === src.id && (
                      <div className="ml-auto w-1.5 h-1.5 bg-accent rounded-full" />
                    )}
                  </motion.button>
                ))}
              </motion.div>
            )}
          </AnimatePresence>
        </div>

        {/* Actions */}
        <div className="flex items-center gap-2 ml-1">
          <motion.button
            whileHover={{ scale: 1.1 }} whileTap={{ scale: 0.9 }}
            onClick={() => {
              const data = useDashboardStore.getState().forecastData;
              if (!data) { alert('No forecast data. Run a forecast first.'); return; }
              const csv = ['Date,Value', ...data.historical.map((d: any) => `${d.date},${d.value}`), '---Forecast---', ...data.meanForecast.map((d: any) => `${d.date},${d.value}`)].join('\n');
              const blob = new Blob([csv], { type: 'text/csv' });
              const url = URL.createObjectURL(blob);
              const a = document.createElement('a'); a.href = url; a.download = `forecast_${data.keyword}.csv`; a.click();
              URL.revokeObjectURL(url);
            }}
            title="Export CSV"
            className="p-2 text-muted-foreground hover:text-foreground transition-colors"
          >
            <Download className="w-5 h-5" />
          </motion.button>
          <motion.button
            whileHover={{ scale: 1.1, rotate: 180 }} whileTap={{ scale: 0.9 }}
            onClick={toggleTheme}
            className="p-2 text-muted-foreground hover:text-foreground transition-all duration-500"
          >
            {theme === 'dark'
              ? <Sun className="w-5 h-5 text-accent drop-shadow-[0_0_8px_rgba(0,255,192,0.5)]" />
              : <Moon className="w-5 h-5 text-primary drop-shadow-[0_0_8px_rgba(124,58,237,0.4)]" />}
          </motion.button>
        </div>
      </div>
    </motion.nav>
  );
};
