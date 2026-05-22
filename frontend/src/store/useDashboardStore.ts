import { create } from 'zustand';
import { Dataset, Horizon, ForecastData } from '../types';
import { getMockForecastData } from '../data/mockData';
import { fetchForecastData, checkHealth } from '../services/api';

// Check if we should use mock data
const USE_MOCK_DATA = import.meta.env.VITE_USE_MOCK_DATA === 'true';

interface DashboardState {
  keyword: string;
  horizon: Horizon;
  dataset: Dataset;
  startYear: number;
  endYear: number;
  includeXai: boolean;
  forecastData: ForecastData | null;
  isLoading: boolean;
  error: string | null;
  theme: 'light' | 'dark';
  progress: number;
  currentStage: string;
  backendAvailable: boolean;
  recentActivities: Array<{
    id: string;
    keyword: string;
    status: 'success' | 'failed';
    executionTime: string;
    timestamp: string;
  }>;
  
  setKeyword: (keyword: string) => void;
  setHorizon: (horizon: Horizon) => void;
  setDataset: (dataset: Dataset) => void;
  setDateRange: (startYear: number, endYear: number) => void;
  setIncludeXai: (includeXai: boolean) => void;
  fetchForecast: (keywordOverride?: string) => Promise<void>;
  toggleTheme: () => void;
  setTheme: (theme: 'light' | 'dark') => void;
  checkBackend: () => Promise<void>;
}

export const useDashboardStore = create<DashboardState>((set, get) => ({
  keyword: 'ChatGPT',
  horizon: 6,
  dataset: 'Trends',
  startYear: 2020,
  endYear: new Date().getFullYear(),
  includeXai: false,
  forecastData: null,
  isLoading: false,
  error: null,
  theme: (localStorage.getItem('theme') as 'light' | 'dark') || 'dark',
  progress: 0,
  currentStage: '',
  backendAvailable: false,
  recentActivities: JSON.parse(localStorage.getItem('recentActivities') || '[]'),
  
  // setKeyword only updates the value — caller must explicitly call fetchForecast()
  // to avoid firing a backend job on every keystroke while the user is typing.
  setKeyword: (keyword) => {
    set({ keyword });
  },
  
  setHorizon: (horizon) => {
    set({ horizon });
    get().fetchForecast();
  },
  
  setDataset: (dataset) => {
    set({ dataset });
    get().fetchForecast();
  },

  setDateRange: (startYear, endYear) => {
    set({ startYear, endYear });
  },

  setIncludeXai: (includeXai) => {
    set({ includeXai });
  },

  toggleTheme: () => {
    const newTheme = get().theme === 'light' ? 'dark' : 'light';
    localStorage.setItem('theme', newTheme);
    set({ theme: newTheme });
  },

  setTheme: (theme) => {
    localStorage.setItem('theme', theme);
    set({ theme });
  },

  checkBackend: async () => {
    // Retry up to 5 times with 2s delay to handle server startup race
    for (let attempt = 1; attempt <= 5; attempt++) {
      try {
        await checkHealth();
        set({ backendAvailable: true });
        console.log('[Store] Backend is available');
        return;
      } catch (error) {
        console.warn(`[Store] Backend check attempt ${attempt}/5 failed`);
        if (attempt < 5) await new Promise(r => setTimeout(r, 2000));
      }
    }
    set({ backendAvailable: false });
    console.warn('[Store] Backend not available after retries, using mock data');
  },
  
  fetchForecast: async (keywordOverride?: string) => {
    set({ isLoading: true, error: null, progress: 0, currentStage: 'Initializing...' });
    
    try {
      const state = get();
      const keyword = keywordOverride ?? state.keyword;
      const { dataset, horizon, backendAvailable, startYear, endYear, includeXai } = state;

      // Always try mock data path when flag is set
      if (USE_MOCK_DATA) {
        console.log('[Store] Using mock data for keyword:', keyword);
        await new Promise(resolve => setTimeout(resolve, 600));
        const data = getMockForecastData(keyword, dataset, horizon, startYear, endYear);
        set({ forecastData: data, isLoading: false, progress: 100, currentStage: 'Completed' });
        return;
      }

      // Try real backend — fall back to mock if unavailable
      if (!backendAvailable) {
        console.warn('[Store] Backend unavailable — falling back to mock data for keyword:', keyword);
        await new Promise(resolve => setTimeout(resolve, 400));
        const data = getMockForecastData(keyword, dataset, horizon, startYear, endYear);
        set({ forecastData: data, isLoading: false, progress: 100, currentStage: 'Completed (offline)' });
        return;
      }

      // Use real API
      console.log('[Store] Fetching from backend API for keyword:', keyword);
      const startedAt = Date.now();
      const data = await fetchForecastData(
        keyword,
        dataset,
        horizon,
        startYear,
        endYear,
        includeXai,
        (progress, stage) => {
          set({ progress, currentStage: stage });
        }
      );
      
      const executionTime = `${((Date.now() - startedAt) / 1000).toFixed(1)}s`;
      set((state) => {
        const recentActivities = [
          {
            id: `${Date.now()}`,
            keyword,
            status: 'success' as const,
            executionTime,
            timestamp: 'Just now',
          },
          ...state.recentActivities,
        ].slice(0, 5);
        localStorage.setItem('recentActivities', JSON.stringify(recentActivities));
        return {
          forecastData: data,
          isLoading: false,
          progress: 100,
          currentStage: 'Completed',
          recentActivities,
        };
      });
    } catch (err: any) {
      console.error('[Store] Forecast error:', err);
      const failedKeyword = keywordOverride ?? get().keyword;
      set((state) => {
        const recentActivities = [
          {
            id: `${Date.now()}`,
            keyword: failedKeyword,
            status: 'failed' as const,
            executionTime: '-',
            timestamp: 'Just now',
          },
          ...state.recentActivities,
        ].slice(0, 5);
        localStorage.setItem('recentActivities', JSON.stringify(recentActivities));
        return { recentActivities };
      });
      // On any backend error, fall back to mock so the UI stays usable
      try {
        const { keyword, dataset, horizon, startYear, endYear } = get();
        console.warn('[Store] Backend error — falling back to mock data');
        const data = getMockForecastData(keyword, dataset, horizon, startYear, endYear);
        set({ forecastData: data, isLoading: false, progress: 100, currentStage: 'Completed (fallback)' });
      } catch {
        const errorMessage = err.response?.data?.detail || err.message || 'Failed to fetch forecast data';
        set({ error: errorMessage, isLoading: false, progress: 0, currentStage: 'Failed' });
      }
    }
  },
}));
