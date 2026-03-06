import api from './api';

export const analysisService = {
  // Backtest
  async runBacktest(backtestData) {
    const response = await api.post('/analysis/backtest', backtestData);
    return response.data;
  },

  // Indicateurs techniques
  async getTechnicalIndicators(symbol, interval = '1d', period = '6mo') {
    const response = await api.get(`/analysis/indicators/${symbol}`, {
      params: { interval, period }
    });
    return response.data;
  },

  // Signaux de trading
  async getTradingSignals(symbol, interval = '1d', period = '6mo') {
    const response = await api.get(`/analysis/signals/${symbol}`, {
      params: { interval, period }
    });
    return response.data;
  },

  // Données pour graphiques
  async getChartData(symbol, interval = '1d', period = '6mo') {
    const response = await api.get(`/analysis/chart-data/${symbol}`, {
      params: { interval, period }
    });
    return response.data;
  }
};
