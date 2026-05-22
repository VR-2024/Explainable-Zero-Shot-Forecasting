export type Horizon = 3 | 6 | 12;
export type Dataset = 'Trends' | 'arXiv' | 'GitHub' | 'Funding' | 'Jobs' | 'All';

export interface ForecastData {
  keyword: string;
  dataset: Dataset;
  runMode?: 'live_pipeline' | 'offline_fallback' | 'cached';
  historical: { date: string; value: number }[];
  meanForecast: { date: string; value: number }[];
  quantiles: {
    p10: { date: string; value: number }[];
    p50: { date: string; value: number }[];
    p90: { date: string; value: number }[];
  };
  metrics: {
    mae: number;
    rmse: number;
    mape: number;
    r2: number;
    dm_p: number;
  };
  events: AIEvent[];
}

export interface AIEvent {
  id: string;
  date: string;
  title: string;
  description: string;
  attribution: number;
  icon?: string;
}

export interface XAIAttention {
  timesteps: string[];
  heads: string[];
  weights: number[][]; // [heads][timesteps]
}

export interface SHAPData {
  features: string[];
  values: number[];
  importance: number[];
}

export interface MetricCard {
  label: string;
  value: string;
  change: number;
  trend: 'up' | 'down';
  description: string;
}
