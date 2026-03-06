import api from './api';

const recommendationService = {
  /**
   * Obtenir les recommandations du marché
   */
  getMarketRecommendations: async (symbols = null) => {
    try {
      let url = '/recommendations/market';
      if (symbols && symbols.length > 0) {
        url += `?symbols=${symbols.join(',')}`;
      }
      const response = await api.get(url);
      return response.data;
    } catch (error) {
      console.error('Error getting market recommendations:', error);
      throw error;
    }
  },

  /**
   * Obtenir une recommandation pour un symbole spécifique
   */
  getSymbolRecommendation: async (symbol) => {
    try {
      const response = await api.get(`/recommendations/symbol/${symbol}`);
      return response.data;
    } catch (error) {
      console.error(`Error getting recommendation for ${symbol}:`, error);
      throw error;
    }
  },

  /**
   * Obtenir les recommandations de la watchlist
   */
  getWatchlistRecommendations: async () => {
    try {
      const response = await api.get('/recommendations/watchlist');
      return response.data;
    } catch (error) {
      console.error('Error getting watchlist recommendations:', error);
      throw error;
    }
  },

  /**
   * Obtenir les meilleures opportunités d'achat
   */
  getTopBuyRecommendations: async (limit = 5) => {
    try {
      const response = await api.get(`/recommendations/top-buy?limit=${limit}`);
      return response.data;
    } catch (error) {
      console.error('Error getting top buy recommendations:', error);
      throw error;
    }
  },

  /**
   * Obtenir les positions à vendre en priorité
   */
  getTopSellRecommendations: async (limit = 5) => {
    try {
      const response = await api.get(`/recommendations/top-sell?limit=${limit}`);
      return response.data;
    } catch (error) {
      console.error('Error getting top sell recommendations:', error);
      throw error;
    }
  }
};

export default recommendationService;
