import api from './api';

export const tradingService = {
  // Créer un ordre
  async createOrder(orderData) {
    const response = await api.post('/trading/orders', orderData);
    return response.data;
  },

  // Récupérer les ordres
  async getOrders(status = null) {
    const params = status ? { status } : {};
    const response = await api.get('/trading/orders', { params });
    return response.data;
  },

  // Annuler un ordre
  async cancelOrder(orderId) {
    const response = await api.delete(`/trading/orders/${orderId}`);
    return response.data;
  },

  // Récupérer les positions
  async getPositions(openOnly = true) {
    const response = await api.get('/trading/positions', {
      params: { open_only: openOnly }
    });
    return response.data;
  },

  // Fermer une position
  async closePosition(positionId) {
    const response = await api.post(`/trading/positions/${positionId}/close`);
    return response.data;
  },

  // Dashboard
  async getDashboard() {
    const response = await api.get('/trading/dashboard');
    return response.data;
  },

  // Performance
  async getPerformance() {
    const response = await api.get('/trading/performance');
    return response.data;
  },

  // Insights portefeuille
  async getPortfolioInsights(profile = 'equilibre') {
    const response = await api.get('/portfolio/insights', {
      params: { profile }
    });
    return response.data;
  },

  // Transactions
  async getTransactions(limit = 50, offset = 0) {
    const response = await api.get('/trading/transactions', {
      params: { limit, offset }
    });
    return response.data;
  },

  // Dépôt
  async deposit(amount) {
    const response = await api.post('/trading/deposit', { amount });
    return response.data;
  },

  // Retrait
  async withdraw(amount) {
    const response = await api.post('/trading/withdraw', { amount });
    return response.data;
  }
};
