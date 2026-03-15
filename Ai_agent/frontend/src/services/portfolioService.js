import api from './api';

export const portfolioService = {
  // Obtenir les insights du portfolio
  async getInsights(profile = 'equilibre') {
    try {
      const response = await api.get('/portfolio/insights', {
        params: { profile }
      });
      return response.data;
    } catch (error) {
      console.error('Erreur lors de la récupération des insights du portfolio:', error);
      throw error;
    }
  },

  // Allocation recommandée pour profil prudent
  async getPrudentAllocation() {
    return this.getInsights('prudent');
  },

  // Allocation recommandée pour profil équilibré
  async getBalancedAllocation() {
    return this.getInsights('equilibre');
  },

  // Allocation recommandée pour profil agressif
  async getAggressiveAllocation() {
    return this.getInsights('agressif');
  }
};

export default portfolioService;
