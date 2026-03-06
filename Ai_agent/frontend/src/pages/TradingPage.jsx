import React, { useState } from 'react';
import Dashboard from '../components/Dashboard';
import TradingChart from '../components/TradingChart';
import OrderForm from '../components/OrderForm';
import PositionsList from '../components/PositionsList';
import OrdersList from '../components/OrdersList';
import EconomicCalendar from '../components/EconomicCalendar';
import NewsFeed from '../components/NewsFeed';
import Recommendations from '../components/Recommendations';

const TradingPage = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('AAPL');

  return (
    <div className="space-y-6">
      {/* Dashboard */}
      <Dashboard />

      {/* Recommandations */}
      <Recommendations />

      {/* Graphique et Formulaire */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <TradingChart symbol={selectedSymbol} />
        </div>
        <div>
          <OrderForm symbol={selectedSymbol} />
        </div>
      </div>

      {/* Positions */}
      <PositionsList />

      {/* Ordres */}
      <OrdersList />

      {/* Calendrier et News */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <EconomicCalendar />
        <NewsFeed symbol={selectedSymbol} />
      </div>
    </div>
  );
};

export default TradingPage;
