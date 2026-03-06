import React, { useState, useEffect } from 'react';
import { ArrowUp, ArrowDown, Minus } from 'lucide-react';

const Recommendations = () => {
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [filter, setFilter] = useState('all'); // 'all', 'buy', 'sell', 'hold'

  useEffect(() => {
    loadRecommendations();
  }, []);

  const loadRecommendations = async () => {
    setLoading(true);
    setError(null);
    
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/recommendations/market', {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });

      const data = await response.json();
      
      if (data.success) {
        setRecommendations(data.data);
      } else {
        setError(data.error || 'Erreur lors du chargement des recommandations');
      }
    } catch (err) {
      console.error('Error loading recommendations:', err);
      setError('Impossible de charger les recommandations');
    } finally {
      setLoading(false);
    }
  };

  const getActionIcon = (action) => {
    if (action === 'BUY') {
      return <ArrowUp className="w-5 h-5 text-green-500" />;
    } else if (action === 'SELL') {
      return <ArrowDown className="w-5 h-5 text-red-500" />;
    } else {
      return <Minus className="w-5 h-5 text-gray-500" />;
    }
  };

  const getActionColor = (action) => {
    if (action === 'BUY') return 'text-green-600 bg-green-100';
    if (action === 'SELL') return 'text-red-600 bg-red-100';
    return 'text-gray-600 bg-gray-100';
  };

  const getScoreColor = (score) => {
    if (score >= 40) return 'text-green-700 font-bold';
    if (score >= 20) return 'text-green-600';
    if (score >= 10) return 'text-green-500';
    if (score <= -40) return 'text-red-700 font-bold';
    if (score <= -20) return 'text-red-600';
    if (score <= -10) return 'text-red-500';
    return 'text-gray-600';
  };

  const getSignalIcon = (signal) => {
    if (signal === 'BUY') return '📈';
    if (signal === 'SELL') return '📉';
    return 'ℹ️';
  };

  const filteredRecommendations = recommendations.filter(rec => {
    if (filter === 'all') return true;
    if (filter === 'buy') return rec.action === 'BUY';
    if (filter === 'sell') return rec.action === 'SELL';
    if (filter === 'hold') return rec.action === 'HOLD';
    return true;
  });

  if (loading) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500"></div>
          <span className="ml-3 text-gray-600">Analyse en cours...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-white rounded-lg shadow p-6">
        <div className="text-red-600 text-center">
          <p>{error}</p>
          <button
            onClick={loadRecommendations}
            className="mt-4 px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow">
      {/* Header */}
      <div className="p-6 border-b border-gray-200">
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-2xl font-bold text-gray-900">
            🎯 Recommandations de Trading
          </h2>
          <button
            onClick={loadRecommendations}
            className="px-4 py-2 bg-blue-500 text-white rounded hover:bg-blue-600 transition"
          >
            🔄 Actualiser
          </button>
        </div>

        {/* Filtres */}
        <div className="flex space-x-2">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded transition ${
              filter === 'all'
                ? 'bg-blue-500 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Toutes ({recommendations.length})
          </button>
          <button
            onClick={() => setFilter('buy')}
            className={`px-4 py-2 rounded transition ${
              filter === 'buy'
                ? 'bg-green-500 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Acheter ({recommendations.filter(r => r.action === 'BUY').length})
          </button>
          <button
            onClick={() => setFilter('sell')}
            className={`px-4 py-2 rounded transition ${
              filter === 'sell'
                ? 'bg-red-500 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Vendre ({recommendations.filter(r => r.action === 'SELL').length})
          </button>
          <button
            onClick={() => setFilter('hold')}
            className={`px-4 py-2 rounded transition ${
              filter === 'hold'
                ? 'bg-gray-500 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            Neutre ({recommendations.filter(r => r.action === 'HOLD').length})
          </button>
        </div>
      </div>

      {/* Liste des recommandations */}
      <div className="p-6 space-y-4">
        {filteredRecommendations.length === 0 ? (
          <div className="text-center text-gray-500 py-8">
            Aucune recommandation pour ce filtre
          </div>
        ) : (
          filteredRecommendations.map((rec, index) => (
            <div
              key={index}
              className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition"
            >
              {/* En-tête */}
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center space-x-3">
                  <div className="flex items-center justify-center w-10 h-10 rounded-full bg-blue-100">
                    {getActionIcon(rec.action)}
                  </div>
                  <div>
                    <h3 className="text-lg font-bold text-gray-900">
                      {rec.symbol}
                    </h3>
                    <p className="text-sm text-gray-600">{rec.name}</p>
                  </div>
                </div>
                <div className="text-right">
                  <div className="text-2xl font-bold text-gray-900">
                    ${rec.current_price.toFixed(2)}
                  </div>
                  <div className={`text-sm ${getScoreColor(rec.score)}`}>
                    Score: {rec.score}
                  </div>
                </div>
              </div>

              {/* Recommandation */}
              <div className="mb-3">
                <span
                  className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${getActionColor(
                    rec.action
                  )}`}
                >
                  {rec.recommendation}
                </span>
              </div>

              {/* Prix cible et stop loss */}
              {rec.target_price && (
                <div className="grid grid-cols-2 gap-4 mb-3">
                  <div className="bg-green-50 rounded p-2">
                    <div className="text-xs text-gray-600">Prix cible</div>
                    <div className="text-lg font-bold text-green-700">
                      ${rec.target_price.toFixed(2)}
                    </div>
                    <div className="text-xs text-gray-600">
                      +{((rec.target_price / rec.current_price - 1) * 100).toFixed(1)}%
                    </div>
                  </div>
                  <div className="bg-red-50 rounded p-2">
                    <div className="text-xs text-gray-600">Stop Loss</div>
                    <div className="text-lg font-bold text-red-700">
                      ${rec.stop_loss.toFixed(2)}
                    </div>
                    <div className="text-xs text-gray-600">
                      {((rec.stop_loss / rec.current_price - 1) * 100).toFixed(1)}%
                    </div>
                  </div>
                </div>
              )}

              {/* Signaux techniques */}
              <div className="space-y-2">
                <div className="text-sm font-semibold text-gray-700 mb-1">
                  Signaux techniques:
                </div>
                {rec.signals.slice(0, 4).map((signal, idx) => (
                  <div
                    key={idx}
                    className="flex items-center text-sm bg-gray-50 rounded p-2"
                  >
                    <span className="mr-2">{getSignalIcon(signal.signal)}</span>
                    <span className="font-medium text-gray-700 mr-2">
                      {signal.indicator}:
                    </span>
                    <span className="text-gray-600">{signal.reason}</span>
                    {signal.strength && signal.strength !== 'INFO' && (
                      <span
                        className={`ml-auto text-xs px-2 py-1 rounded ${
                          signal.strength === 'STRONG'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-blue-100 text-blue-800'
                        }`}
                      >
                        {signal.strength === 'STRONG' ? 'Fort' : 'Modéré'}
                      </span>
                    )}
                  </div>
                ))}
                {rec.signals.length > 4 && (
                  <div className="text-xs text-gray-500 text-center">
                    +{rec.signals.length - 4} autres signaux
                  </div>
                )}
              </div>

              {/* Informations supplémentaires */}
              <div className="mt-3 pt-3 border-t border-gray-200 text-xs text-gray-600">
                {rec.sector && (
                  <span className="mr-3">
                    Secteur: <span className="font-medium">{rec.sector}</span>
                  </span>
                )}
                {rec.pe_ratio && (
                  <span className="mr-3">
                    P/E: <span className="font-medium">{rec.pe_ratio.toFixed(2)}</span>
                  </span>
                )}
                {rec.market_cap && (
                  <span>
                    Cap: <span className="font-medium">${(rec.market_cap / 1e9).toFixed(1)}B</span>
                  </span>
                )}
              </div>
            </div>
          ))
        )}
      </div>
    </div>
  );
};

export default Recommendations;
