import api from './api';

export const marketService = {
  // Récupérer le cours d'un symbole
  async getQuote(symbol) {
    const response = await api.get(`/market/quote/${symbol}`);
    return response.data;
  },

  // Récupérer plusieurs cours
  async getMultipleQuotes(symbols) {
    const response = await api.get('/market/quotes', {
      params: { symbols: symbols.join(',') }
    });
    return response.data;
  },

  // Données historiques
  async getHistoricalData(symbol, interval = '1d', period = '1mo') {
    const response = await api.get(`/market/historical/${symbol}`, {
      params: { interval, period }
    });
    return response.data;
  },

  // Rechercher des symboles
  async searchSymbols(query) {
    const response = await api.get('/market/search', {
      params: { query }
    });
    return response.data;
  },

  // Calendrier économique
  async getEconomicCalendar(startDate, endDate) {
    const response = await api.get('/market/calendar', {
      params: { start_date: startDate, end_date: endDate }
    });
    return response.data;
  },

  // Actualités
  async getNews(symbol = null, limit = 10) {
    const params = { limit };
    if (symbol) params.symbol = symbol;
    
    const response = await api.get('/market/news', { params });
    return response.data;
  },

  // Watchlist
  async getWatchlist() {
    const response = await api.get('/market/watchlist');
    return response.data;
  },

  async addToWatchlist(symbol) {
    const response = await api.post('/market/watchlist', { symbol });
    return response.data;
  },

  async removeFromWatchlist(symbol) {
    const response = await api.delete(`/market/watchlist/${symbol}`);
    return response.data;
  }
};
