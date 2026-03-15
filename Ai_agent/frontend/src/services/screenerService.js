import api from './api';

export const screenerService = {
  // Recherche par critères techniques
  async technicalSearch(criteria) {
    try {
      const response = await api.post('/screener/technical', criteria);
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la recherche technique:', error);
      throw error;
    }
  },

  // Screener momentum
  async getMomentumScreener() {
    try {
      const response = await api.get('/screener/momentum');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du screener momentum:', error);
      throw error;
    }
  },

  // Screener breakouts
  async getBreakoutsScreener() {
    try {
      const response = await api.get('/screener/breakouts');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du screener breakouts:', error);
      throw error;
    }
  },

  // Screener value
  async getValueScreener() {
    try {
      const response = await api.get('/screener/value');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du screener value:', error);
      throw error;
    }
  },

  // Top movers
  async getTopMovers() {
    try {
      const response = await api.get('/screener/top-movers');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des top movers:', error);
      throw error;
    }
  },

  // Preset: swing trading
  async getSwingTradingPreset() {
    try {
      const response = await api.get('/screener/presets/swing-trading');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du preset swing trading:', error);
      throw error;
    }
  },

  // Preset: day trading
  async getDayTradingPreset() {
    try {
      const response = await api.get('/screener/presets/day-trading');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du preset day trading:', error);
      throw error;
    }
  },

  // Preset: value investing
  async getValueInvestingPreset() {
    try {
      const response = await api.get('/screener/presets/value-investing');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du preset value investing:', error);
      throw error;
    }
  },

  // Preset: breakout trading
  async getBreakoutTradingPreset() {
    try {
      const response = await api.get('/screener/presets/breakout-trading');
      return response.data;
    } catch (error) {
      console.error('Erreur lors du preset breakout trading:', error);
      throw error;
    }
  },

  // Univers disponible
  async getUniverse() {
    try {
      const response = await api.get('/screener/universe');
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération de l\'univers:', error);
      throw error;
    }
  }
};

export default screenerService;

