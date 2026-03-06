import api from './api';

export const authService = {
  // Inscription
  async register(userData) {
    const response = await api.post('/auth/register', userData);
    if (response.data.access_token) {
      localStorage.setItem('token', response.data.access_token);
    }
    return response.data;
  },

  // Connexion
  async login(credentials) {
    try {
      console.log('authService.login: Préparation de la requête pour', credentials.username);
      
      const formData = new FormData();
      formData.append('username', credentials.username);
      formData.append('password', credentials.password);
      
      console.log('authService.login: Envoi de la requête POST à /auth/login');
      const response = await api.post('/auth/login', formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      console.log('authService.login: Réponse reçue:', response.data);
      
      if (response.data.access_token) {
        localStorage.setItem('token', response.data.access_token);
        console.log('authService.login: Token sauvegardé dans localStorage');
      }
      
      return response.data;
    } catch (error) {
      console.error('authService.login: Erreur lors de la connexion:', error);
      throw error;
    }
  },

  // Déconnexion
  logout() {
    localStorage.removeItem('token');
  },

  // Obtenir l'utilisateur actuel
  async getCurrentUser() {
    const response = await api.get('/auth/me');
    return response.data;
  },

  // Activer 2FA
  async enable2FA() {
    const response = await api.post('/auth/enable-2fa');
    return response.data;
  },

  // Vérifier 2FA
  async verify2FA(code) {
    const response = await api.post('/auth/verify-2fa', { code });
    return response.data;
  }
};
