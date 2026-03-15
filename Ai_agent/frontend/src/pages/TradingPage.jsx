import React, { useState } from 'react';
import { Briefcase, BarChart3, TrendingUp, CheckSquare, Bell, Activity, Zap } from 'lucide-react';
import PortfolioTab from '../components/PortfolioTab';
import MarketAnalysisTab from '../components/MarketAnalysisTab';
import PaperTradingTab from '../components/PaperTradingTab';
import OrdersPositionsTab from '../components/OrdersPositionsTab';
import AlertsTab from '../components/AlertsTab';
import MonitoringTab from '../components/MonitoringTab';
import PredictionTab from '../components/PredictionTab';

const TradingPage = () => {
  const [activeTab, setActiveTab] = useState('portfolio');

  const tabs = [
    {
      id: 'portfolio',
      label: 'Mon Portefeuille',
      icon: Briefcase,
      component: PortfolioTab,
    },
    {
      id: 'market',
      label: 'Analyse du Marché',
      icon: BarChart3,
      component: MarketAnalysisTab,
    },
    {
      id: 'paper-trading',
      label: 'Trading Fictif',
      icon: TrendingUp,
      component: PaperTradingTab,
    },
    {
      id: 'orders',
      label: 'Ordres & Positions',
      icon: CheckSquare,
      component: OrdersPositionsTab,
    },
    {
      id: 'alerts',
      label: 'Alertes',
      icon: Bell,
      component: AlertsTab,
    },
    {
      id: 'monitoring',
      label: 'Monitoring IA',
      icon: Activity,
      component: MonitoringTab,
    },
    {
      id: 'predictions',
      label: 'Prédictions',
      icon: Zap,
      component: PredictionTab,
    },
  ];

  const currentTab = tabs.find(tab => tab.id === activeTab);
  const TabComponent = currentTab?.component;

  return (
    <div className="space-y-6">
      {/* Barre de navigation des onglets - Thème sombre cohérent */}
      <div className="bg-slate-800 rounded-lg shadow overflow-hidden border border-slate-700">
        <div className="flex overflow-x-auto border-b border-slate-700">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center gap-2 px-6 py-4 font-medium transition-all border-b-2 whitespace-nowrap ${
                  isActive
                    ? 'border-blue-500 text-blue-400 bg-slate-700'
                    : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-700/50'
                }`}
              >
                <Icon size={20} />
                {tab.label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Contenu de l'onglet actif */}
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700 animate-fadeIn">
        {TabComponent ? (
          <TabComponent />
        ) : (
          <div className="flex items-center justify-center h-96">
            <p className="text-slate-400 text-lg">Chargement...</p>
          </div>
        )}
      </div>
    </div>
  );
};

export default TradingPage;
