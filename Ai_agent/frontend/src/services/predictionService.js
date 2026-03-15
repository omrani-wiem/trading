import api from './api';

class PredictionService {
  async getSymbols() {
    try {
      const response = await api.get('/prediction/symbols');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des symboles:', error);
      throw error;
    }
  }

  async getStatus() {
    try {
      const response = await api.get('/prediction/status');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération du statut:', error);
      throw error;
    }
  }

  async forecast(symbol, lookbackDays = 365, forecastDays = 5) {
    try {
      const response = await api.post(
        `/prediction/forecast/${symbol}?lookback_days=${lookbackDays}&forecast_days=${forecastDays}`
      );
      return response.data;
    } catch (error) {
      console.error(`Erreur lors de la prédiction pour ${symbol}:`, error);
      throw error;
    }
  }

  async getLiquidity(symbol, lookbackDays = 365) {
    try {
      const response = await api.post(
        `/prediction/liquidity/${symbol}?lookback_days=${lookbackDays}`
      );
      return response.data;
    } catch (error) {
      console.error(`Erreur lors de la récupération de la liquidité pour ${symbol}:`, error);
      throw error;
    }
  }

  async getSignals(symbol, lookbackDays = 365) {
    try {
      const response = await api.post(
        `/prediction/signals/${symbol}?lookback_days=${lookbackDays}`
      );
      return response.data;
    } catch (error) {
      console.error(`Erreur lors de la récupération des signaux pour ${symbol}:`, error);
      throw error;
    }
  }

  async getVisualization(symbol, lookbackDays = 365) {
    try {
      const response = await api.post(
        `/prediction/visualization/${symbol}?lookback_days=${lookbackDays}`
      );
      return response.data;
    } catch (error) {
      console.error(`Erreur lors de la récupération des visualisations pour ${symbol}:`, error);
      throw error;
    }
  }

  async batchForecast(symbols, lookbackDays = 365, forecastDays = 5) {
    try {
      const symbolsParam = symbols.join(',');
      const response = await api.get(
        `/prediction/batch/forecast?symbols=${symbolsParam}&lookback_days=${lookbackDays}&forecast_days=${forecastDays}`
      );
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la prédiction batch:', error);
      throw error;
    }
  }
}

export default new PredictionService();
