import React, { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Plus, Minus, X } from 'lucide-react';
import toast from 'react-hot-toast';

const PaperTradingTab = () => {
  const [balance, setBalance] = useState(10000); // 10 000 DT fictifs
  const [positions, setPositions] = useState([]);
  const [showOrderForm, setShowOrderForm] = useState(false);
  const [formData, setFormData] = useState({
    symbol: 'TTLC',
    quantity: 1,
    type: 'buy', // 'buy' ou 'sell'
  });
  const [portfolioValue, setPortfolioValue] = useState(10000);

  // Données fictives des prix
  const stockPrices = {
    'TTLC': 2.15,
    'SFBT': 12.50,
    'BT': 28.50,
    'ATL': 18.75,
    'UIB': 6.30,
  };

  // Mettre à jour la valeur du portefeuille
  useEffect(() => {
    const positionsValue = positions.reduce((sum, pos) => {
      return sum + (pos.quantity * stockPrices[pos.symbol]);
    }, 0);
    setPortfolioValue(balance + positionsValue);
  }, [positions, balance]);

  const handleOrder = (e) => {
    e.preventDefault();
    
    const { symbol, quantity, type } = formData;
    const cost = quantity * stockPrices[symbol];

    if (type === 'buy') {
      if (cost > balance) {
        toast.error('Solde insuffisant pour cet achat');
        return;
      }

      // Chercher si on a déjà cette position
      const existingPosition = positions.find(p => p.symbol === symbol);
      if (existingPosition) {
        setPositions(positions.map(p =>
          p.symbol === symbol
            ? { ...p, quantity: p.quantity + quantity }
            : p
        ));
      } else {
        setPositions([...positions, {
          symbol,
          quantity,
          entryPrice: stockPrices[symbol],
          currentPrice: stockPrices[symbol],
        }]);
      }

      setBalance(balance - cost);
      toast.success(`${quantity} ${symbol} achetés pour ${cost.toFixed(2)} DT`);
    } else {
      // Vendre
      const existingPosition = positions.find(p => p.symbol === symbol);
      if (!existingPosition || existingPosition.quantity < quantity) {
        toast.error('Vous ne possédez pas assez de parts');
        return;
      }

      if (existingPosition.quantity === quantity) {
        setPositions(positions.filter(p => p.symbol !== symbol));
      } else {
        setPositions(positions.map(p =>
          p.symbol === symbol
            ? { ...p, quantity: p.quantity - quantity }
            : p
        ));
      }

      setBalance(balance + cost);
      toast.success(`${quantity} ${symbol} vendus pour ${cost.toFixed(2)} DT`);
    }

    setFormData({
      symbol: 'TTLC',
      quantity: 1,
      type: 'buy',
    });
    setShowOrderForm(false);
  };

  const handleClosePosition = (symbol) => {
    const position = positions.find(p => p.symbol === symbol);
    if (position) {
      const proceeds = position.quantity * stockPrices[symbol];
      setBalance(balance + proceeds);
      setPositions(positions.filter(p => p.symbol !== symbol));
      toast.success(`Position ${symbol} fermée, solde recrédité`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Statistiques du compte */}
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Solde Disponible</p>
          <p className="text-2xl font-bold text-gray-900">{balance.toFixed(2)} DT</p>
          <p className="text-xs text-gray-500 mt-1">Initial: 10 000 DT</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Valeur des Positions</p>
          <p className="text-2xl font-bold text-gray-900">
            {(portfolioValue - balance).toFixed(2)} DT
          </p>
          <p className="text-xs text-gray-500 mt-1">{positions.length} position(s)</p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Valeur Totale du Portefeuille</p>
          <p className="text-2xl font-bold text-blue-600">{portfolioValue.toFixed(2)} DT</p>
          <p className={`text-sm mt-1 ${portfolioValue >= 10000 ? 'text-green-600' : 'text-red-600'}`}>
            {portfolioValue >= 10000 ? '+' : ''}{(portfolioValue - 10000).toFixed(2)} DT
          </p>
        </div>
        <div className="bg-white p-6 rounded-lg shadow">
          <p className="text-gray-600 text-sm">Rendement</p>
          <p className={`text-2xl font-bold ${portfolioValue >= 10000 ? 'text-green-600' : 'text-red-600'}`}>
            {((portfolioValue - 10000) / 10000 * 100).toFixed(2)}%
          </p>
          <p className="text-xs text-gray-500 mt-1">Depuis le début</p>
        </div>
      </div>

      {/* Bouton pour nouvelle commande */}
      <div className="flex gap-2">
        <button
          onClick={() => setShowOrderForm(!showOrderForm)}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2"
        >
          <Plus size={18} />
          Nouvelle Commande
        </button>
      </div>

      {/* Formulaire de commande */}
      {showOrderForm && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Passer une Commande</h3>
          <form onSubmit={handleOrder} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Symbole
                </label>
                <select
                  value={formData.symbol}
                  onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {Object.keys(stockPrices).map((symbol) => (
                    <option key={symbol} value={symbol}>
                      {symbol} - {stockPrices[symbol]} DT
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Quantité
                </label>
                <input
                  type="number"
                  min="1"
                  value={formData.quantity}
                  onChange={(e) => setFormData({ ...formData, quantity: parseInt(e.target.value) })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Type
                </label>
                <select
                  value={formData.type}
                  onChange={(e) => setFormData({ ...formData, type: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="buy">Acheter</option>
                  <option value="sell">Vendre</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Coût Total
                </label>
                <input
                  type="text"
                  disabled
                  value={(formData.quantity * stockPrices[formData.symbol]).toFixed(2) + ' DT'}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg bg-gray-100"
                />
              </div>
            </div>
            <div className="flex gap-2">
              <button
                type="submit"
                className={`px-4 py-2 text-white rounded-lg hover:opacity-90 transition-colors flex items-center gap-2 ${
                  formData.type === 'buy' ? 'bg-green-500' : 'bg-red-500'
                }`}
              >
                {formData.type === 'buy' ? <Plus size={18} /> : <Minus size={18} />}
                {formData.type === 'buy' ? 'Acheter' : 'Vendre'}
              </button>
              <button
                type="button"
                onClick={() => setShowOrderForm(false)}
                className="px-4 py-2 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400 transition-colors"
              >
                Annuler
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Tableau des positions */}
      {positions.length > 0 ? (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="p-6 border-b">
            <h3 className="text-lg font-semibold text-gray-900">Positions Ouvertes</h3>
          </div>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-100 border-b">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Symbole</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Quantité</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prix d'Entrée</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prix Actuel</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">P&L</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Valeur</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {positions.map((position) => {
                  const pnl = position.quantity * (stockPrices[position.symbol] - position.entryPrice);
                  const pnlPercent = (pnl / (position.quantity * position.entryPrice)) * 100;
                  const value = position.quantity * stockPrices[position.symbol];
                  return (
                    <tr key={position.symbol} className="hover:bg-gray-50 transition-colors">
                      <td className="px-6 py-4">
                        <p className="font-semibold text-gray-900">{position.symbol}</p>
                      </td>
                      <td className="px-6 py-4 text-gray-900">{position.quantity}</td>
                      <td className="px-6 py-4 text-gray-900">{position.entryPrice.toFixed(2)} DT</td>
                      <td className="px-6 py-4 text-gray-900">{stockPrices[position.symbol].toFixed(2)} DT</td>
                      <td className="px-6 py-4">
                        <div className="flex items-center gap-2">
                          {pnl >= 0 ? (
                            <>
                              <TrendingUp size={16} className="text-green-600" />
                              <span className="text-green-600 font-semibold">
                                +{pnl.toFixed(2)} ({pnlPercent.toFixed(2)}%)
                              </span>
                            </>
                          ) : (
                            <>
                              <TrendingDown size={16} className="text-red-600" />
                              <span className="text-red-600 font-semibold">
                                {pnl.toFixed(2)} ({pnlPercent.toFixed(2)}%)
                              </span>
                            </>
                          )}
                        </div>
                      </td>
                      <td className="px-6 py-4">
                        <p className="font-semibold text-gray-900">{value.toFixed(2)} DT</p>
                      </td>
                      <td className="px-6 py-4">
                        <button
                          onClick={() => handleClosePosition(position.symbol)}
                          className="px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600 transition-colors text-sm font-medium flex items-center gap-1"
                        >
                          <X size={14} />
                          Fermer
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white p-12 rounded-lg shadow text-center">
          <p className="text-gray-600 text-lg">Aucune position ouverte</p>
          <p className="text-gray-500 text-sm mt-2">Commencez par passer une commande</p>
        </div>
      )}
    </div>
  );
};

export default PaperTradingTab;
