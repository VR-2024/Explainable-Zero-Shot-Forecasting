import React, { useState, useRef, useEffect, useCallback } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { useDashboardStore } from '../../store/useDashboardStore';
import { Search, Calendar, ChevronDown, Database, RefreshCw, Download, Moon, Sun, Clock, Keyboard, TrendingUp, BookOpen, Github, DollarSign, Briefcase, Layers } from 'lucide-react';
import { AlertSystem } from '../dashboard/AlertSystem';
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

export const TopBar: React.FC = () => {
  const {
    keyword, horizon, dataset, startYear, endYear,
    theme, setKeyword, setHorizon, setDataset, setDateRange, toggleTheme, fetchForecast, isLoading
  } = useDashboardStore();

  const searchInputRef = useRef<HTMLInputElement>(null);
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showSourcePicker, setShowSourcePicker] = useState(false);
  const [draftStart, setDraftStart] = useState(startYear);
  const [draftEnd, setDraftEnd] = useState(endYear);
  const [searchSuggestions, setSearchSuggestions] = useState<string[]>([]);
  const [showSuggestions, setShowSuggestions] = useState(false);
  const [recentSearches, setRecentSearches] = useState<string[]>([]);
  // Local draft for the search input — only committed to the store on Enter/click
  const [searchDraft, setSearchDraft] = useState(keyword);
  const dateRef = useRef<HTMLDivElement>(null);
  const sourceRef = useRef<HTMLDivElement>(null);
  const searchRef = useRef<HTMLDivElement>(null);

  const keywords = ['ChatGPT', 'Generative AI', 'Large Language Models', 'Computer Vision', 'Agentic AI', 'Natural Language Processing', 'GPT-4', 'Gemini', 'Claude', 'LLM'];
  const horizons: Horizon[] = [3, 6, 12];

  // Load recent searches from localStorage
  useEffect(() => {
    const saved = localStorage.getItem('recentSearches');
    if (saved) {
      setRecentSearches(JSON.parse(saved));
    }
  }, []);

  // Save recent searches
  const saveRecentSearch = useCallback((term: string) => {
    const updated = [term, ...recentSearches.filter(s => s !== term)].slice(0, 5);
    setRecentSearches(updated);
    localStorage.setItem('recentSearches', JSON.stringify(updated));
  }, [recentSearches]);

  // handleSearchChange: only updates local draft + suggestions — does NOT hit the store/backend
  const handleSearchChange = useCallback((value: string) => {
    setSearchDraft(value);
    if (value.length > 0) {
      const suggestions = keywords.filter(k =>
        k.toLowerCase().includes(value.toLowerCase())
      ).slice(0, 3);
      setSearchSuggestions(suggestions);
      setShowSuggestions(true);
    } else {
      setShowSuggestions(false);
    }
  }, []);

  // handleSearchSubmit: commits keyword to store and fires the real forecast
  const handleSearchSubmit = useCallback((value: string) => {
    const trimmed = value.trim();
    if (!trimmed) return;
    setSearchDraft(trimmed);
    setKeyword(trimmed);          // just sets the value, no auto-fetch
    saveRecentSearch(trimmed);
    setShowSuggestions(false);
    fetchForecast(trimmed);       // explicit single fetch with the committed keyword
  }, [setKeyword, saveRecentSearch, fetchForecast]);

  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === '/' && document.activeElement?.tagName !== 'INPUT') {
        e.preventDefault();
        searchInputRef.current?.focus();
      }
      if (e.key === 'Escape') { 
        setShowDatePicker(false); 
        setShowSourcePicker(false);
        setShowSuggestions(false);
      }
      // Ctrl+R to refresh forecast
      if ((e.ctrlKey || e.metaKey) && e.key === 'r') {
        e.preventDefault();
        fetchForecast();
      }
    };
    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [fetchForecast]);

  // Close dropdowns on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (dateRef.current && !dateRef.current.contains(e.target as Node)) setShowDatePicker(false);
      if (sourceRef.current && !sourceRef.current.contains(e.target as Node)) setShowSourcePicker(false);
      if (searchRef.current && !searchRef.current.contains(e.target as Node)) setShowSuggestions(false);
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
    <motion.div
      initial={{ y: -20, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: 'easeOut' }}
      className="sticky top-0 z-40 bg-background/80 backdrop-blur-xl border-b border-border/50 shadow-sm px-6 py-3"
    >
      <div className="flex items-center justify-between gap-4">
        <div className="flex items-center gap-3 flex-1">

          {/* Clean Search */}
          <div className="relative group" ref={searchRef}>
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-muted-foreground group-focus-within:text-accent transition-colors" />
            <input
              ref={searchInputRef}
              type="text"
              placeholder="Search keyword... (Enter to run)"
              value={searchDraft}
              onChange={(e) => handleSearchChange(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter') {
                  handleSearchSubmit(searchDraft);
                }
              }}
              className="pl-10 pr-4 py-2 bg-muted/50 border border-border/50 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-accent/50 focus:border-accent/50 w-64 text-foreground placeholder:text-muted-foreground/50 transition-all"
            />
            
            {/* Enhanced Search Suggestions */}
            <AnimatePresence>
              {showSuggestions && (searchSuggestions.length > 0 || recentSearches.length > 0) && (
                <motion.div
                  initial={{ opacity: 0, y: -8, scale: 0.97 }}
                  animate={{ opacity: 1, y: 0, scale: 1 }}
                  exit={{ opacity: 0, y: -8, scale: 0.97 }}
                  transition={{ duration: 0.15 }}
                  className="absolute top-full mt-2 left-0 z-50 bg-popover border border-border rounded-xl shadow-2xl w-80 backdrop-blur-xl"
                >
                  {searchSuggestions.length > 0 && (
                    <div className="p-2">
                      <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground px-2 py-1">Suggestions</p>
                      {searchSuggestions.map((suggestion, i) => (
                        <motion.button
                          key={suggestion}
                          whileHover={{ x: 2 }}
                          onClick={() => handleSearchSubmit(suggestion)}
                          className="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all text-muted-foreground hover:text-foreground hover:bg-muted/50"
                        >
                          <Search className="w-4 h-4" />
                          <span className="text-sm">{suggestion}</span>
                        </motion.button>
                      ))}
                    </div>
                  )}
                  
                  {recentSearches.length > 0 && (
                    <div className="p-2 border-t border-border">
                      <p className="text-[10px] font-black uppercase tracking-widest text-muted-foreground px-2 py-1">Recent</p>
                      {recentSearches.slice(0, 3).map((recent, i) => (
                        <motion.button
                          key={recent}
                          whileHover={{ x: 2 }}
                          onClick={() => handleSearchSubmit(recent)}
                          className="w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all text-muted-foreground hover:text-foreground hover:bg-muted/50"
                        >
                          <Clock className="w-4 h-4" />
                          <span className="text-sm">{recent}</span>
                        </motion.button>
                      ))}
                    </div>
                  )}
                </motion.div>
              )}
            </AnimatePresence>
          </div>

          {/* Compact Controls */}
          <div className="flex items-center gap-2">
            {/* Horizon Selector */}
            <div className="flex items-center bg-muted/50 border border-border/50 rounded-xl p-1">
              {horizons.map(h => (
                <motion.button
                  key={h}
                  whileTap={{ scale: 0.95 }}
                  onClick={() => setHorizon(h)}
                  className={`px-3 py-1.5 text-xs font-bold rounded-lg transition-all ${
                    horizon === h 
                      ? 'bg-accent text-accent-foreground shadow-sm' 
                      : 'text-muted-foreground hover:text-foreground'
                  }`}
                >
                  {h}m
                </motion.button>
              ))}
            </div>

            {/* Data Source */}
            <div className="relative" ref={sourceRef}>
              <motion.button
                whileTap={{ scale: 0.97 }}
                onClick={() => { setShowSourcePicker(v => !v); setShowDatePicker(false); }}
                className={`flex items-center gap-2 px-3 py-2 bg-muted/50 border rounded-xl text-xs font-bold transition-all ${
                  showSourcePicker 
                    ? 'border-accent text-accent bg-accent/10' 
                    : 'border-border/50 text-muted-foreground hover:text-foreground'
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
                    className="absolute top-full mt-2 right-0 z-50 bg-popover border border-border rounded-xl shadow-2xl p-2 w-48 backdrop-blur-xl"
                  >
                    {SOURCE_CONFIG.map(src => (
                      <motion.button
                        key={src.id}
                        whileHover={{ x: 2 }}
                        onClick={() => { setDataset(src.id); setShowSourcePicker(false); }}
                        className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-left transition-all ${
                          dataset === src.id
                            ? 'bg-accent/15 text-accent border border-accent/30'
                            : 'text-muted-foreground hover:bg-muted/50 hover:text-foreground'
                        }`}
                      >
                        <span className={dataset === src.id ? 'text-accent' : ''}>{src.icon}</span>
                        <div className="text-left">
                          <div className="text-xs font-bold">{src.label}</div>
                          <div className="text-[9px] opacity-70">{src.description}</div>
                        </div>
                      </motion.button>
                    ))}
                  </motion.div>
                )}
              </AnimatePresence>
            </div>
          </div>
        </div>

        {/* Clean Actions */}
        <div className="flex items-center gap-1">
          <AlertSystem />
          <motion.button
            whileHover={{ scale: isLoading ? 1 : 1.03 }}
            whileTap={{ scale: isLoading ? 1 : 0.97 }}
            onClick={() => fetchForecast()}
            disabled={isLoading}
            className={`hidden sm:flex items-center gap-2 px-3 py-2 rounded-lg border text-xs font-black uppercase tracking-widest transition-colors ${
              isLoading
                ? 'bg-muted text-muted-foreground border-border cursor-not-allowed'
                : 'bg-accent text-accent-foreground border-accent hover:bg-accent/90'
            }`}
            title="Run forecast"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isLoading ? 'animate-spin' : ''}`} />
            {isLoading ? 'Running' : 'Run'}
          </motion.button>
          <motion.button
            whileHover={{ scale: isLoading ? 1 : 1.1 }} whileTap={{ scale: isLoading ? 1 : 0.9 }}
            onClick={() => fetchForecast()}
            disabled={isLoading}
            className={`p-2 rounded-xl transition-colors ${isLoading ? 'text-muted-foreground cursor-not-allowed' : 'hover:bg-muted/50'}`}
            title="Refresh (Ctrl+R)"
          >
            <RefreshCw className={`w-4 h-4 ${isLoading ? 'animate-spin' : ''}`} />
          </motion.button>
          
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
            className="p-2 rounded-xl hover:bg-muted/50 transition-colors"
            title="Export CSV"
          >
            <Download className="w-4 h-4" />
          </motion.button>
          
          <motion.button
            whileHover={{ scale: 1.1, rotate: 180 }} whileTap={{ scale: 0.9 }}
            onClick={toggleTheme}
            className="p-2 rounded-xl hover:bg-muted/50 transition-all duration-500"
            title="Toggle theme"
          >
            {theme === 'dark'
              ? <Sun className="w-4 h-4 text-accent" />
              : <Moon className="w-4 h-4 text-primary" />}
          </motion.button>
        </div>
      </div>
    </motion.div>
  );
};
