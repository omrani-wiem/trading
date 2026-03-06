import { create } from 'zustand';
import { tradingService } from '../services/tradingService';

export const useTradingStore = create((set, get) => ({
  dashboard: null,
  orders: [],
  positions: [],
  transactions: [],
  performance: null,
  isLoading: false,

  fetchDashboard: async () => {
    try {
      const dashboard = await tradingService.getDashboard();
      set({ dashboard });
    } catch (error) {
      console.error('Failed to fetch dashboard:', error);
    }
  },

  fetchOrders: async (status = null) => {
    try {
      const orders = await tradingService.getOrders(status);
      set({ orders });
    } catch (error) {
      console.error('Failed to fetch orders:', error);
    }
  },

  fetchPositions: async (openOnly = true) => {
    try {
      const positions = await tradingService.getPositions(openOnly);
      set({ positions });
    } catch (error) {
      console.error('Failed to fetch positions:', error);
    }
  },

  fetchTransactions: async (limit = 50) => {
    try {
      const transactions = await tradingService.getTransactions(limit);
      set({ transactions });
    } catch (error) {
      console.error('Failed to fetch transactions:', error);
    }
  },

  fetchPerformance: async () => {
    try {
      const performance = await tradingService.getPerformance();
      set({ performance });
    } catch (error) {
      console.error('Failed to fetch performance:', error);
    }
  },

  createOrder: async (orderData) => {
    set({ isLoading: true });
    try {
      await tradingService.createOrder(orderData);
      await get().fetchOrders();
      await get().fetchDashboard();
      set({ isLoading: false });
    } catch (error) {
      set({ isLoading: false });
      throw error;
    }
  },

  cancelOrder: async (orderId) => {
    try {
      await tradingService.cancelOrder(orderId);
      await get().fetchOrders();
    } catch (error) {
      throw error;
    }
  },

  closePosition: async (positionId) => {
    try {
      await tradingService.closePosition(positionId);
      await get().fetchPositions();
      await get().fetchDashboard();
    } catch (error) {
      throw error;
    }
  }
}));
