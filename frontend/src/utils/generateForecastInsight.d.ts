export interface GenerateForecastInsightParams {
  toolName: string;
  momentum: number;
  horizon: number;
  r2Score: number;
  peakIndex: number;
  p50Forecast: number;
  trendStatus: 'Growing' | 'Declining' | 'Plateauing' | 'Recovering';
  modelName: string;
}

export function generateForecastInsight(params: GenerateForecastInsightParams): Promise<string>;
