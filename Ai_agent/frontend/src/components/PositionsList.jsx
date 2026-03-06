import React, { useEffect } from 'react';
import { X, TrendingUp, TrendingDown } from 'lucide-react';
import { useTradingStore } from '../utils/tradingStore';
import toast from 'react-hot-toast';
import { format } from 'date-fns';

const PositionsList = () => {
  const { positions, fetchPositions, closePosition } = useTradingStore();

  useEffect(() => {
    fetchPositions();
    
    const interval = setInterval(() => {
      fetchPositions();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const handleClosePosition = async (positionId) => {
    if (!confirm('Êtes-vous sûr de vouloir fermer cette position ?')) return;

    try {
      await closePosition(positionId);
      toast.success('Position fermée avec succès!');
    } catch (error) {
      toast.error('Erreur lors de la fermeture de la position');
    }
  };

  if (!positions) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto"></div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-xl font-bold text-white mb-4">Positions Ouvertes</h2>
      
      {positions.length === 0 ? (
        <div className="text-center py-8">
          <p className="text-slate-400">Aucune position ouverte</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Symbole</th>
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Côté</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">Quantité</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">Prix d'entrée</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">Prix actuel</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">P&L</th>
                <th className="text-center text-slate-400 text-sm font-medium py-3 px-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {positions.map((position) => {
                const pnlPercent = ((position.current_price - position.entry_price) / position.entry_price) * 100;
                const isProfit = position.unrealized_pnl >= 0;

                return (
                  <tr key={position.id} className="border-b border-slate-700 hover:bg-slate-700/50">
                    <td className="py-3 px-2">
                      <span className="text-white font-semibold">{position.symbol}</span>
                    </td>
                    <td className="py-3 px-2">
                      <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-bold ${
                        position.side === 'BUY'
                          ? 'bg-green-900/50 text-green-400 border border-green-600'
                          : 'bg-red-900/50 text-red-400 border border-red-600'
                      }`}>
                        {position.side === 'BUY' ? <TrendingUp className="w-3 h-3 mr-1" /> : <TrendingDown className="w-3 h-3 mr-1" />}
                        {position.side}
                      </span>
                    </td>
                    <td className="text-right text-white py-3 px-2">{position.quantity}</td>
                    <td className="text-right text-white py-3 px-2">${position.entry_price.toFixed(2)}</td>
                    <td className="text-right text-white py-3 px-2">${position.current_price.toFixed(2)}</td>
                    <td className="text-right py-3 px-2">
                      <div className={`font-bold ${isProfit ? 'text-green-400' : 'text-red-400'}`}>
                        {isProfit ? '+' : ''}${position.unrealized_pnl.toFixed(2)}
                      </div>
                      <div className={`text-sm ${isProfit ? 'text-green-400' : 'text-red-400'}`}>
                        {pnlPercent >= 0 ? '+' : ''}{pnlPercent.toFixed(2)}%
                      </div>
                    </td>
                    <td className="text-center py-3 px-2">
                      <button
                        onClick={() => handleClosePosition(position.id)}
                        className="px-3 py-1 bg-red-600 hover:bg-red-700 text-white rounded text-sm font-medium transition-colors"
                      >
                        Fermer
                      </button>
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default PositionsList;
