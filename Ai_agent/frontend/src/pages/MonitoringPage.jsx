import React, { useState } from 'react';
import { Activity, AlertCircle } from 'lucide-react';
import AnomalyMonitor from '../components/AnomalyMonitor';

const MonitoringPage = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('TTLC');
  
  const popularSymbols = ['TTLC', 'BT', 'SFBT', 'BVMT', 'BH', 'ABT'];

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-blue-800 rounded-lg p-6 text-white">
        <div className="flex items-center gap-3 mb-2">
          <Activity className="w-8 h-8" />
          <h1 className="text-3xl font-bold">🔬 Monitoring & Intelligence IA</h1>
        </div>
        <p className="text-blue-100">
          Analyse en temps réel : Anomalies • Comportements Suspects • Prévisions IA
        </p>
      </div>

      {/* Symbol Selector */}
      <div className="bg-slate-800 border border-slate-700 rounded-lg p-4">
        <label className="block text-white font-semibold mb-3">Sélectionner un titre à analyser</label>
        <div className="flex gap-2 flex-wrap">
          {popularSymbols.map((symbol) => (
            <button
              key={symbol}
              onClick={() => setSelectedSymbol(symbol)}
              className={`px-4 py-2 rounded-lg font-medium transition-all ${
                selectedSymbol === symbol
                  ? 'bg-blue-600 text-white shadow-lg'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              {symbol}
            </button>
          ))}
        </div>
      </div>

      {/* Alert Box */}
      <div className="bg-yellow-900 border border-yellow-700 rounded-lg p-4 flex items-start gap-3">
        <AlertCircle className="w-5 h-5 text-yellow-300 flex-shrink-0 mt-0.5" />
        <div className="text-yellow-100">
          <p className="font-semibold">💡 Info</p>
          <p className="text-sm mt-1">
            Les données affichées sont basées sur l'historique récent. La confiance des prévisions augmente avec plus de données historiques.
          </p>
        </div>
      </div>

      {/* Main Monitoring Component */}
      <AnomalyMonitor symbol={selectedSymbol} />

      {/* Footer Info */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-4">
          <p className="text-slate-400 text-sm font-semibold mb-2">🎯 ANOMALIES</p>
          <p className="text-white text-sm">
            Détecte les pics de prix, volumes anormaux, volatilité élevée et patterns suspects
          </p>
        </div>
        
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-4">
          <p className="text-slate-400 text-sm font-semibold mb-2">⚠️ COMPORTEMENTS</p>
          <p className="text-white text-sm">
            Identifie pump &amp; dump, wash trading, spoofing et autres manipulations
          </p>
        </div>
        
        <div className="bg-slate-800 border border-slate-700 rounded-lg p-4">
          <p className="text-slate-400 text-sm font-semibold mb-2">📊 PRÉVISIONS</p>
          <p className="text-white text-sm">
            Utilise ARIMA, LSTM et Exponential Smoothing pour prédire les 5 prochaines périodes
          </p>
        </div>
      </div>
    </div>
  );
};

export default MonitoringPage;
