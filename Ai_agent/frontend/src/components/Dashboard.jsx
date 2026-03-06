import React, { useEffect, useState } from 'react';
import { TrendingUp, TrendingDown, Activity, DollarSign, BarChart3, Clock } from 'lucide-react';
import { useTradingStore } from '../utils/tradingStore';

const Dashboard = () => {
  const { dashboard, fetchDashboard, fetchPerformance, performance } = useTradingStore();

  useEffect(() => {
    fetchDashboard();
    fetchPerformance();
    
    const interval = setInterval(() => {
      fetchDashboard();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  if (!dashboard) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
      </div>
    );
  }

  const stats = [
    {
      name: 'Solde Total',
      value: `$${dashboard.total_balance.toLocaleString('fr-FR', { minimumFractionDigits: 2 })}`,
      icon: DollarSign,
      color: 'bg-blue-500',
      change: performance?.total_return_percent || 0
    },
    {
      name: 'Solde Disponible',
      value: `$${dashboard.available_balance.toLocaleString('fr-FR', { minimumFractionDigits: 2 })}`,
      icon: Activity,
      color: 'bg-green-500'
    },
    {
      name: 'P&L Total',
      value: `$${dashboard.total_pnl.toLocaleString('fr-FR', { minimumFractionDigits: 2 })}`,
      icon: dashboard.total_pnl >= 0 ? TrendingUp : TrendingDown,
      color: dashboard.total_pnl >= 0 ? 'bg-green-500' : 'bg-red-500',
      isProfit: dashboard.total_pnl >= 0
    },
    {
      name: 'Positions Ouvertes',
      value: dashboard.open_positions,
      icon: BarChart3,
      color: 'bg-purple-500'
    },
    {
      name: 'Ordres en Attente',
      value: dashboard.pending_orders,
      icon: Clock,
      color: 'bg-orange-500'
    },
    {
      name: "Trades Aujourd'hui",
      value: dashboard.today_trades,
      icon: Activity,
      color: 'bg-cyan-500'
    }
  ];

  return (
    <div className="space-y-6">
      {/* En-tête */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-800 rounded-lg p-6 text-white">
        <h1 className="text-3xl font-bold mb-2">Tableau de Bord</h1>
        <p className="text-primary-100">Vue d'ensemble de votre compte de trading</p>
      </div>

      {/* Statistiques */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {stats.map((stat, index) => (
          <div key={index} className="bg-slate-800 rounded-lg p-6 border border-slate-700 hover:border-primary-500 transition-colors">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <p className="text-slate-400 text-sm font-medium mb-2">{stat.name}</p>
                <p className={`text-2xl font-bold ${stat.isProfit !== undefined ? (stat.isProfit ? 'text-green-400' : 'text-red-400') : 'text-white'}`}>
                  {stat.value}
                </p>
                {stat.change !== undefined && (
                  <p className={`text-sm mt-2 ${stat.change >= 0 ? 'text-green-400' : 'text-red-400'}`}>
                    {stat.change >= 0 ? '+' : ''}{stat.change.toFixed(2)}%
                  </p>
                )}
              </div>
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Performance Metrics */}
      {performance && (
        <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
          <h2 className="text-xl font-bold text-white mb-4">Métriques de Performance</h2>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-6">
            <div>
              <p className="text-slate-400 text-sm">Taux de Réussite</p>
              <p className="text-2xl font-bold text-white">{performance.win_rate.toFixed(1)}%</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">Total Trades</p>
              <p className="text-2xl font-bold text-white">{performance.total_trades}</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">Profit Factor</p>
              <p className="text-2xl font-bold text-white">{performance.profit_factor.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-slate-400 text-sm">Max Drawdown</p>
              <p className="text-2xl font-bold text-red-400">${performance.max_drawdown.toFixed(2)}</p>
            </div>
          </div>
        </div>
      )}

      {/* Compliance Badge */}
      <div className="bg-gradient-to-r from-green-900/50 to-green-800/50 border border-green-600 rounded-lg p-4">
        <div className="flex items-center space-x-3">
          <div className="bg-green-500 rounded-full p-2">
            <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5 13l4 4L19 7" />
            </svg>
          </div>
          <div>
            <p className="text-white font-semibold">Compte Réglementé & Sécurisé</p>
            <p className="text-green-200 text-sm">Régulé par AMF & FCA | Authentification 2FA Active</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Dashboard;
