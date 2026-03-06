import { create } from 'zustand';
import { authService } from '../services/authService';

export const useAuthStore = create((set) => ({
  user: null,
  token: localStorage.getItem('token'),
  isAuthenticated: !!localStorage.getItem('token'),
  isLoading: false,
  error: null,

  login: async (credentials) => {
    set({ isLoading: true, error: null });
    try {
      console.log('AuthStore: Appel de authService.login');
      const data = await authService.login(credentials);
      console.log('AuthStore: Données reçues:', data);
      
      set({ 
        user: data.user, 
        token: data.access_token, 
        isAuthenticated: true,
        isLoading: false 
      });
      
      console.log('AuthStore: État mis à jour avec succès');
      return data;
    } catch (error) {
      console.error('AuthStore: Erreur lors du login:', error);
      set({ 
        error: error.response?.data?.detail || 'Login failed',
        isLoading: false 
      });
      throw error;
    }
  },

  register: async (userData) => {
    set({ isLoading: true, error: null });
    try {
      const data = await authService.register(userData);
      set({ 
        user: data.user, 
        token: data.access_token, 
        isAuthenticated: true,
        isLoading: false 
      });
      return data;
    } catch (error) {
      set({ 
        error: error.response?.data?.detail || 'Registration failed',
        isLoading: false 
      });
      throw error;
    }
  },

  logout: () => {
    authService.logout();
    set({ 
      user: null, 
      token: null, 
      isAuthenticated: false 
    });
  },

  fetchUser: async () => {
    if (!localStorage.getItem('token')) return;
    
    try {
      const user = await authService.getCurrentUser();
      set({ user, isAuthenticated: true });
    } catch (error) {
      set({ user: null, isAuthenticated: false });
      localStorage.removeItem('token');
    }
  }
}));
