import React, { useState, useEffect } from 'react';
import PredictionCard from './PredictionCard';
import predictionService from '../services/predictionService';

function PredictionTab() {
  const [symbols, setSymbols] = useState([]);
  const [selectedSymbol, setSelectedSymbol] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadSymbols();
  }, []);

  const loadSymbols = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await predictionService.getSymbols();
      setSymbols(data);
      if (data && data.length > 0) {
        setSelectedSymbol(data[0]);
      }
    } catch (err) {
      setError(err.message || 'Erreur lors du chargement des symboles');
      console.error('Erreur:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-full">
        <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
        <h3 className="text-red-700 font-semibold text-lg">❌ {error}</h3>
        <button
          onClick={loadSymbols}
          className="mt-4 px-6 py-2 bg-red-600 text-white rounded-lg hover:bg-red-700 font-semibold"
        >
          Réessayer
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {/* Sélecteur de symbole */}
      {symbols.length > 0 && (
        <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-md">
          <h3 className="text-lg font-semibold text-gray-800 mb-4">📍 Sélectionner un symbole</h3>
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-3">
            {symbols.map((symbol) => (
              <button
                key={symbol}
                onClick={() => setSelectedSymbol(symbol)}
                className={`px-4 py-2 rounded-lg font-semibold transition-all ${
                  selectedSymbol === symbol
                    ? 'bg-blue-600 text-white shadow-lg'
                    : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                }`}
              >
                {symbol}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Carte de prédiction */}
      {selectedSymbol && (
        <PredictionCard key={selectedSymbol} symbol={selectedSymbol} />
      )}

      {/* Info */}
      <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm text-blue-700">
        <p>
          💡 <strong>Prédictions Intelligentes:</strong> Nos modèles ARIMA analysent {symbols.length} symboles BVMT avec une précision jusqu'à 92.5% de directional accuracy.
        </p>
      </div>
    </div>
  );
}

export default PredictionTab;
