import React, { useState } from 'react';
import AnomalyMonitor from './AnomalyMonitor';
import { AlertCircle } from 'lucide-react';

const MonitoringTab = () => {
  const [selectedSymbol, setSelectedSymbol] = useState('TTLC');
  const popularSymbols = ['TTLC', 'BT', 'SFBT', 'BVMT', 'BH', 'ABT'];

  return (
    <div className="space-y-6">
      {/* Symbol Selector */}
      <div className="bg-slate-700 rounded-lg p-4 border border-slate-600">
        <label className="block text-white font-semibold mb-3 text-sm">📊 Titre à analyser</label>
        <div className="flex gap-2 flex-wrap">
          {popularSymbols.map((symbol) => (
            <button
              key={symbol}
              onClick={() => setSelectedSymbol(symbol)}
              className={`px-3 py-2 rounded font-medium text-sm transition-all ${
                selectedSymbol === symbol
                  ? 'bg-blue-600 text-white shadow-lg'
                  : 'bg-slate-600 text-slate-300 hover:bg-slate-500'
              }`}
            >
              {symbol}
            </button>
          ))}
        </div>
      </div>

      {/* Info Alert */}
      <div className="bg-yellow-900/20 border border-yellow-700 rounded-lg p-3 flex items-start gap-3">
        <AlertCircle className="w-5 h-5 text-yellow-400 flex-shrink-0 mt-0.5" />
        <div className="text-yellow-100 text-sm">
          <p className="font-semibold">💡 Données en temps réel</p>
          <p className="text-xs mt-1">Analyse automatique des anomalies, comportements suspects et prévisions IA</p>
        </div>
      </div>

      {/* Monitoring Component */}
      <AnomalyMonitor symbol={selectedSymbol} />
    </div>
  );
};

export default MonitoringTab;
