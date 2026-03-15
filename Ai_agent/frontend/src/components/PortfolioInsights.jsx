import React, { useEffect, useState } from 'react';
import { AlertTriangle, BadgeDollarSign, ShieldAlert, Wallet } from 'lucide-react';
import { tradingService } from '../services/tradingService';

const riskColors = {
  LOW: 'text-green-300 bg-green-900/30 border-green-700',
  MEDIUM: 'text-amber-300 bg-amber-900/30 border-amber-700',
  HIGH: 'text-red-300 bg-red-900/30 border-red-700'
};

const priorityColors = {
  LOW: 'text-sky-300 bg-sky-900/30 border-sky-700',
  MEDIUM: 'text-amber-300 bg-amber-900/30 border-amber-700',
  HIGH: 'text-red-300 bg-red-900/30 border-red-700'
};

const PortfolioInsights = () => {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [profile, setProfile] = useState('equilibre');

  const fetchInsights = async (nextProfile = profile) => {
    setLoading(true);
    setError(null);

    try {
      const insights = await tradingService.getPortfolioInsights(nextProfile);
      setData(insights);
    } catch (err) {
      setError('Impossible de charger la gestion de portefeuille.');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchInsights();
    const interval = setInterval(fetchInsights, 15000);
    return () => clearInterval(interval);
  }, [profile]);

  if (loading) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-primary-500 mx-auto"></div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <p className="text-red-300 text-center">{error}</p>
      </div>
    );
  }

  const hasHoldings = data?.holdings?.length > 0;

  return (
    <section className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <div className="flex items-center justify-between mb-5">
        <h2 className="text-xl font-bold text-white flex items-center gap-2">
          <Wallet className="w-5 h-5 text-primary-400" />
          Gestion de Portefeuille (Rub GPT)
        </h2>
        <div className="flex items-center gap-2">
          <select
            value={profile}
            onChange={(e) => setProfile(e.target.value)}
            className="px-3 py-2 bg-slate-900 border border-slate-700 text-slate-200 rounded-md text-sm"
          >
            <option value="prudent">Profil prudent</option>
            <option value="equilibre">Profil equilibre</option>
            <option value="agressif">Profil agressif</option>
          </select>
          <button
            onClick={() => fetchInsights(profile)}
            className="px-3 py-2 bg-primary-600 hover:bg-primary-700 text-white rounded-md text-sm transition-colors"
          >
            Actualiser
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 mb-5">
        <div className="bg-slate-900 rounded-md p-3 border border-slate-700">
          <p className="text-xs text-slate-400">Valeur totale</p>
          <p className="text-lg text-white font-semibold">${data.total_portfolio_value?.toFixed(2)}</p>
        </div>
        <div className="bg-slate-900 rounded-md p-3 border border-slate-700">
          <p className="text-xs text-slate-400">Investi en actions</p>
          <p className="text-lg text-white font-semibold">${data.invested_value?.toFixed(2)}</p>
        </div>
        <div className="bg-slate-900 rounded-md p-3 border border-slate-700">
          <p className="text-xs text-slate-400">Cash disponible</p>
          <p className="text-lg text-white font-semibold">${data.cash_value?.toFixed(2)}</p>
          <p className="text-xs text-slate-500">{data.cash_ratio_percent?.toFixed(1)}% du portefeuille</p>
        </div>
        <div className="bg-slate-900 rounded-md p-3 border border-slate-700">
          <p className="text-xs text-slate-400">Profil actif</p>
          <p className="text-sm text-white font-semibold capitalize">{data.profile_used}</p>
        </div>
        <div className="bg-slate-900 rounded-md p-3 border border-slate-700">
          <p className="text-xs text-slate-400">Risque global</p>
          <span className={`inline-flex mt-1 px-2 py-1 border rounded text-xs font-semibold ${riskColors[data.risk_level] || riskColors.MEDIUM}`}>
            {data.risk_level}
          </span>
          <p className="text-xs text-slate-500 mt-1">Concentration: {data.concentration_score?.toFixed(1)}%</p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-5">
        <div className="bg-slate-900 rounded-md border border-slate-700 p-4">
          <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
            <BadgeDollarSign className="w-4 h-4 text-primary-400" />
            Ou sont placees tes actions ?
          </h3>

          {!hasHoldings && <p className="text-slate-400 text-sm">Aucune position ouverte pour le moment.</p>}

          {hasHoldings && (
            <div className="space-y-3">
              {data.holdings.map((holding) => (
                <div key={`${holding.symbol}-${holding.side}`}>
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-white font-medium">{holding.symbol}</span>
                    <span className="text-slate-300">{holding.allocation_percent.toFixed(1)}%</span>
                  </div>
                  <div className="w-full h-2 bg-slate-700 rounded overflow-hidden">
                    <div
                      className="h-2 bg-primary-500"
                      style={{ width: `${Math.min(holding.allocation_percent, 100)}%` }}
                    />
                  </div>
                  <div className="flex justify-between text-xs mt-1">
                    <span className="text-slate-400">${holding.market_value.toFixed(2)}</span>
                    <span className={holding.unrealized_pnl >= 0 ? 'text-green-400' : 'text-red-400'}>
                      PnL {holding.unrealized_pnl >= 0 ? '+' : ''}{holding.unrealized_pnl.toFixed(2)}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-slate-900 rounded-md border border-slate-700 p-4">
          <h3 className="text-white font-semibold mb-3 flex items-center gap-2">
            <ShieldAlert className="w-4 h-4 text-primary-400" />
            Recommandations portefeuille
          </h3>

          <div className="space-y-3">
            {data.recommendations?.map((rec, index) => (
              <div key={`${rec.title}-${index}`} className="border border-slate-700 rounded-md p-3">
                <div className="flex items-start justify-between gap-2 mb-1">
                  <p className="text-sm font-semibold text-white">{rec.title}</p>
                  <span className={`inline-flex px-2 py-0.5 border rounded text-[11px] ${priorityColors[rec.priority] || priorityColors.MEDIUM}`}>
                    {rec.priority}
                  </span>
                </div>
                <p className="text-sm text-slate-300 mb-2">{rec.detail}</p>
                <div className="text-xs text-primary-300 flex items-center gap-1">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  {rec.action}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </section>
  );
};

export default PortfolioInsights;
