import api from './api';

export const monitoringService = {
  // Détecter toutes les anomalies
  async detectAnomalies(symbol, prices, volumes, bid = null, ask = null) {
    try {
      const response = await api.post('/monitoring/anomalies/detect', {
        symbol,
        prices,
        volumes,
        bid,
        ask
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la détection d\'anomalies:', error);
      throw error;
    }
  },

  // Anomalies de prix
  async getPriceAnomalies(symbol, prices) {
    try {
      const response = await api.post('/monitoring/anomalies/price', {
        symbol,
        prices
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des anomalies de prix:', error);
      throw error;
    }
  },

  // Anomalies de volume
  async getVolumeAnomalies(symbol, volumes) {
    try {
      const response = await api.post('/monitoring/anomalies/volume', {
        symbol,
        volumes
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des anomalies de volume:', error);
      throw error;
    }
  },

  // Anomalies de volatilité
  async getVolatilityAnomalies(symbol, prices) {
    try {
      const response = await api.post('/monitoring/anomalies/volatility', {
        symbol,
        prices
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des anomalies de volatilité:', error);
      throw error;
    }
  },

  // Détecter comportement suspect
  async detectSuspiciousBehavior(symbol, prices, volumes) {
    try {
      const response = await api.post('/monitoring/suspicious/detect-all', {
        symbol,
        prices,
        volumes
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la détection du comportement suspect:', error);
      throw error;
    }
  },

  // Détection pump & dump
  async detectPumpAndDump(symbol, prices, volumes) {
    try {
      const response = await api.post('/monitoring/suspicious/pump-and-dump', {
        symbol,
        prices,
        volumes
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la détection pump and dump:', error);
      throw error;
    }
  },

  // Mouvement inhabituel
  async detectUnusualMovement(symbol, prices, volumes) {
    try {
      const response = await api.post('/monitoring/suspicious/unusual-movement', {
        symbol,
        prices,
        volumes
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la détection du mouvement inhabituel:', error);
      throw error;
    }
  },

  // Prévisions avec tous les modèles
  async forecastAllMethods(symbol, data) {
    try {
      const response = await api.post('/monitoring/forecast/all-methods', {
        symbol,
        ...data
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors des prévisions avec tous les modèles:', error);
      throw error;
    }
  },

  // Prévisions ensemble (ensemble learning)
  async forecastEnsemble(symbol, data) {
    try {
      const response = await api.post('/monitoring/forecast/ensemble', {
        symbol,
        ...data
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors des prévisions ensemble:', error);
      throw error;
    }
  },

  // Prévisions ARIMA
  async forecastARIMA(symbol, prices) {
    try {
      const response = await api.post('/monitoring/forecast/arima', {
        symbol,
        prices
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors des prévisions ARIMA:', error);
      throw error;
    }
  },

  // Prévisions LSTM
  async forecastLSTM(symbol, prices) {
    try {
      const response = await api.post('/monitoring/forecast/lstm', {
        symbol,
        prices
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors des prévisions LSTM:', error);
      throw error;
    }
  },

  // Confiance des prévisions
  async getForecastConfidence(symbol, data) {
    try {
      const response = await api.post('/monitoring/forecast/confidence', {
        symbol,
        ...data
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération de la confiance des prévisions:', error);
      throw error;
    }
  },

  // Santé du marché
  async getMarketHealth() {
    try {
      const response = await api.post('/monitoring/intelligence/market-health');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération de la santé du marché:', error);
      throw error;
    }
  },

  // Statut du monitoring
  async getMonitoringStatus() {
    try {
      const response = await api.get('/monitoring/intelligence/status');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération du statut du monitoring:', error);
      throw error;
    }
  }
};

export default monitoringService;
