import React, { useState, useEffect } from 'react';
import predictionService from '../services/predictionService';

function PredictionCard({ symbol }) {
  const [forecast, setForecast] = useState(null);
  const [liquidity, setLiquidity] = useState(null);
  const [signals, setSignals] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadForecast();
  }, [symbol]);

  const loadForecast = async () => {
    try {
      setLoading(true);
      setError(null);
      const [forecastData, liquidityData, signalsData] = await Promise.all([
        predictionService.forecast(symbol),
        predictionService.getLiquidity(symbol),
        predictionService.getSignals(symbol)
      ]);
      
      setForecast(forecastData);
      setLiquidity(liquidityData);
      setSignals(signalsData);
    } catch (err) {
      setError(err.message);
      console.error('Erreur:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="bg-gradient-to-br from-blue-50 to-blue-100 border border-blue-200 rounded-lg p-6 shadow-lg">
        <div className="flex items-center justify-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
          <span className="ml-4 text-blue-700 font-semibold">Chargement des prédictions...</span>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-gradient-to-br from-red-50 to-red-100 border border-red-200 rounded-lg p-6 shadow-lg">
        <div className="text-red-700">
          <h3 className="font-semibold text-lg">❌ Erreur</h3>
          <p>{error}</p>
          <button
            onClick={loadForecast}
            className="mt-3 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
          >
            Réessayer
          </button>
        </div>
      </div>
    );
  }

  if (!forecast) {
    return (
      <div className="bg-gradient-to-br from-gray-50 to-gray-100 border border-gray-200 rounded-lg p-6 shadow-lg">
        <p className="text-gray-600">Aucune donnée disponible</p>
      </div>
    );
  }

  const trendColor = forecast.trend === 'HAUSSE' ? 'text-green-600' : forecast.trend === 'BAISSE' ? 'text-red-600' : 'text-gray-600';
  const trendIcon = forecast.trend === 'HAUSSE' ? '📈' : forecast.trend === 'BAISSE' ? '📉' : '➡️';
  const confidenceColor =
    forecast.confidence_level === 'TRÈS ÉLEVÉE'
      ? 'bg-green-100 text-green-800'
      : forecast.confidence_level === 'ÉLEVÉE'
      ? 'bg-blue-100 text-blue-800'
      : forecast.confidence_level === 'MOYENNE'
      ? 'bg-yellow-100 text-yellow-800'
      : 'bg-orange-100 text-orange-800';

  const signalColor = signals?.recommendation === 'BUY' ? 'text-green-600' : signals?.recommendation === 'SELL' ? 'text-red-600' : 'text-gray-600';
  const signalIcon = signals?.recommendation === 'BUY' ? '✅' : signals?.recommendation === 'SELL' ? '❌' : '⏸️';

  return (
    <div className="bg-white border border-gray-200 rounded-lg shadow-lg overflow-hidden hover:shadow-xl transition-shadow">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 px-6 py-4">
        <div className="flex justify-between items-start">
          <div>
            <h2 className="text-2xl font-bold text-white">{symbol}</h2>
            <p className="text-blue-100 text-sm">Timeseries: {forecast.data_points_used} points</p>
          </div>
          <div className="text-right">
            <p className="text-blue-100 text-sm">Prix Actuel</p>
            <p className="text-3xl font-bold text-white">{forecast.current_price?.toFixed(2)} TND</p>
          </div>
        </div>
      </div>

      {/* Trend & Confiance */}
      <div className="grid grid-cols-2 gap-4 p-6 bg-gray-50 border-b border-gray-200">
        <div className="text-center">
          <p className="text-gray-600 text-sm font-semibold">TREND</p>
          <p className={`text-2xl font-bold ${trendColor}`}>
            {trendIcon} {forecast.trend}
          </p>
        </div>
        <div className="text-center">
          <p className="text-gray-600 text-sm font-semibold">CONFIANCE</p>
          <span className={`inline-block px-3 py-1 rounded-full font-semibold text-sm ${confidenceColor}`}>
            {forecast.confidence_level}
          </span>
        </div>
      </div>

      {/* Prédictions Tableau */}
      <div className="p-6">
        <h3 className="text-lg font-semibold text-gray-800 mb-4">📊 Prédictions (5 jours ouvrables)</h3>
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead className="bg-gray-100 border-b border-gray-300">
              <tr>
                <th className="px-4 py-2 text-left font-semibold text-gray-700">Date</th>
                <th className="px-4 py-2 text-left font-semibold text-gray-700">Jour</th>
                <th className="px-4 py-2 text-right font-semibold text-gray-700">Prix</th>
                <th className="px-4 py-2 text-right font-semibold text-gray-700">Changement</th>
                <th className="px-4 py-2 text-center font-semibold text-gray-700">Confiance</th>
              </tr>
            </thead>
            <tbody>
              {forecast.predictions &&
                forecast.predictions.map((pred, idx) => (
                  <tr key={idx} className={idx % 2 === 0 ? 'bg-white' : 'bg-gray-50'}>
                    <td className="px-4 py-3 font-medium text-gray-800">{pred.date}</td>
                    <td className="px-4 py-3 text-gray-600">{pred.day}</td>
                    <td className="px-4 py-3 text-right font-bold text-gray-900">{pred.price?.toFixed(2)} TND</td>
                    <td className={`px-4 py-3 text-right font-bold ${pred.change_percent > 0 ? 'text-green-600' : 'text-red-600'}`}>
                      {pred.change_percent > 0 ? '📈' : '📉'} {pred.change_percent?.toFixed(2)}%
                    </td>
                    <td className="px-4 py-3 text-center">
                      <span className="inline-block bg-blue-100 text-blue-800 px-2 py-1 rounded font-semibold">
                        {pred.confidence}%
                      </span>
                    </td>
                  </tr>
                ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Métriques */}
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4 p-6 bg-gray-50 border-t border-gray-200">
        <div className="text-center">
          <p className="text-gray-600 text-xs font-semibold">RMSE</p>
          <p className="text-xl font-bold text-blue-600">{forecast.metrics?.rmse?.toFixed(6)}</p>
        </div>
        <div className="text-center">
          <p className="text-gray-600 text-xs font-semibold">MAE</p>
          <p className="text-xl font-bold text-blue-600">{forecast.metrics?.mae?.toFixed(6)}</p>
        </div>
        <div className="text-center">
          <p className="text-gray-600 text-xs font-semibold">MAPE</p>
          <p className="text-xl font-bold text-blue-600">{forecast.metrics?.mape?.toFixed(2)}%</p>
        </div>
        <div className="text-center">
          <p className="text-gray-600 text-xs font-semibold">Direction</p>
          <p className="text-xl font-bold text-blue-600">{forecast.metrics?.directional_accuracy?.toFixed(1)}%</p>
        </div>
      </div>

      {/* Liquidité */}
      {liquidity && (
        <div className="grid grid-cols-3 gap-4 p-6 bg-gray-50 border-t border-gray-200">
          <div className="text-center">
            <p className="text-gray-600 text-xs font-semibold">Vol. Moyen</p>
            <p className="text-lg font-bold text-purple-600">{liquidity.avg_volume?.toLocaleString()}</p>
          </div>
          <div className="text-center">
            <p className="text-gray-600 text-xs font-semibold">Liq. Élevée</p>
            <p className="text-lg font-bold text-green-600">{(liquidity.high_liquidity_prob * 100)?.toFixed(1)}%</p>
          </div>
          <div className="text-center">
            <p className="text-gray-600 text-xs font-semibold">Liq. Faible</p>
            <p className="text-lg font-bold text-red-600">{(liquidity.low_liquidity_prob * 100)?.toFixed(1)}%</p>
          </div>
        </div>
      )}

      {/* Signal Trading */}
      {signals && (
        <div className="p-6 bg-gradient-to-r from-green-50 to-blue-50 border-t-2 border-green-200">
          <h3 className="text-lg font-semibold text-gray-800 mb-3">🎯 Signal Trading</h3>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-gray-600 text-sm">Recommandation</p>
              <p className={`text-2xl font-bold ${signalColor}`}>
                {signalIcon} {signals.recommendation}
              </p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">Raison</p>
              <p className="text-sm font-semibold text-gray-800">{signals.rationale}</p>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4 mt-4">
            <div>
              <p className="text-gray-600 text-sm">📍 Entrée</p>
              <p className="text-sm font-bold text-green-600">{signals.best_entry_date}</p>
            </div>
            <div>
              <p className="text-gray-600 text-sm">📍 Sortie</p>
              <p className="text-sm font-bold text-red-600">{signals.best_exit_date}</p>
            </div>
          </div>
        </div>
      )}

      {/* Modèle */}
      <div className="p-4 bg-gray-100 border-t border-gray-200">
        <p className="text-xs text-gray-600">
          <strong>Modèle:</strong> {forecast.model} | <strong>Données:</strong> {forecast.data_points_used} points | <strong>Mise à jour:</strong> {new Date().toLocaleString()}
        </p>
      </div>
    </div>
  );
}

export default PredictionCard;
