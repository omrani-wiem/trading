import React, { useState, useEffect } from 'react';
import { AlertCircle, TrendingUp, TrendingDown, AlertTriangle, Activity } from 'lucide-react';
import api from '../services/api';
import { marketService } from '../services/marketService';

const AnomalyMonitor = ({ symbol }) => {
  const [anomalies, setAnomalies] = useState(null);
  const [suspicious, setSuspicious] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('anomalies');

  // Couleurs de sévérité
  const getSeverityColor = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return 'bg-red-600';
      case 'HIGH':
        return 'bg-red-500';
      case 'MEDIUM':
        return 'bg-yellow-500';
      case 'LOW':
        return 'bg-orange-500';
      default:
        return 'bg-gray-500';
    }
  };

  const getSeverityBgColor = (severity) => {
    switch (severity?.toUpperCase()) {
      case 'CRITICAL':
        return 'bg-red-50 border-red-200';
      case 'HIGH':
        return 'bg-red-50 border-red-200';
      case 'MEDIUM':
        return 'bg-yellow-50 border-yellow-200';
      case 'LOW':
        return 'bg-orange-50 border-orange-200';
      default:
        return 'bg-gray-50 border-gray-200';
    }
  };

  // Analyser les anomalies
  const analyzeAnomalies = async () => {
    if (!symbol) return;

    setLoading(true);
    setError(null);

    try {
      // Récupérer les données historiques réelles de l'API
      const response = await marketService.getHistoricalData(symbol, '1d', '3mo');
      
      if (!response || !response.candles || response.candles.length === 0) {
        setError(`Aucune donnée historique disponible pour ${symbol}`);
        setLoading(false);
        return;
      }

      // Extraire les prix de clôture et les volumes des données historiques
      const prices = response.candles.map(candle => parseFloat(candle.close || 0)).filter(p => p > 0);
      const volumes = response.candles.map(candle => parseFloat(candle.volume || 0)).filter(v => v > 0);

      // S'assurer que nous avons au moins quelques points de données
      if (prices.length < 3 || volumes.length < 3) {
        setError('Données insuffisantes pour l\'analyse (minimum 3 points de données requis)');
        setLoading(false);
        return;
      }

      // Appeler les API de détection avec les données réelles
      const [anomaliesRes, suspiciousRes, forecastRes] = await Promise.all([
        api.post('/api/monitoring/anomalies/detect', {
          symbol,
          prices,
          volumes,
        }),
        api.post('/api/monitoring/suspicious/detect-all', {
          symbol,
          prices,
          volumes,
          market_sentiment: 0.5,
        }),
        api.post('/api/monitoring/forecast/all-methods', {
          symbol,
          prices,
          periods: 5,
        }),
      ]);

      setAnomalies(anomaliesRes.data);
      setSuspicious(suspiciousRes.data);
      setForecast(forecastRes.data);
    } catch (err) {
      setError(err.message || 'Erreur lors de l\'analyse');
      console.error('Analysis error:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    analyzeAnomalies();
  }, [symbol]);

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
      {/* Header */}
      <div className="flex items-center justify-between mb-6">
        <div className="flex items-center gap-3">
          <Activity className="w-6 h-6 text-blue-600" />
          <h3 className="text-lg font-semibold">Monitoring en Temps Réel</h3>
        </div>
        <button
          onClick={analyzeAnomalies}
          disabled={loading}
          className="px-4 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:opacity-50"
        >
          {loading ? 'Analyse...' : 'Actualiser'}
        </button>
      </div>

      {/* Tabs */}
      <div className="flex gap-4 mb-6 border-b border-gray-200">
        <button
          onClick={() => setActiveTab('anomalies')}
          className={`pb-2 px-4 font-medium ${
            activeTab === 'anomalies'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          🔴 Anomalies
        </button>
        <button
          onClick={() => setActiveTab('suspicious')}
          className={`pb-2 px-4 font-medium ${
            activeTab === 'suspicious'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          ⚠️ Comportements
        </button>
        <button
          onClick={() => setActiveTab('forecast')}
          className={`pb-2 px-4 font-medium ${
            activeTab === 'forecast'
              ? 'text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          📈 Prévisions
        </button>
      </div>

      {error && (
        <div className="mb-4 p-4 bg-red-50 border border-red-200 rounded-lg text-red-700">
          {error}
        </div>
      )}

      {loading ? (
        <div className="flex justify-center items-center h-64">
          <div className="animate-spin">⏳</div>
          <span className="ml-2">Analyse en cours...</span>
        </div>
      ) : (
        <>
          {/* ANOMALIES TAB */}
          {activeTab === 'anomalies' && anomalies && (
            <div className="space-y-4">
              {anomalies.anomalies && anomalies.anomalies.length > 0 ? (
                <>
                  <div className={`p-4 rounded-lg border ${getSeverityBgColor(
                    anomalies.overall_anomaly_level
                  )}`}>
                    <div className="flex items-center gap-3">
                      <AlertTriangle className="w-5 h-5" />
                      <div>
                        <p className="font-semibold">Niveau global d'anomalie</p>
                        <p className="text-sm">
                          <span className={`inline-block px-3 py-1 rounded text-white text-sm font-medium ${
                            getSeverityColor(anomalies.overall_anomaly_level)
                          }`}>
                            {anomalies.overall_anomaly_level}
                          </span>
                        </p>
                      </div>
                    </div>
                  </div>

                  {/* Price Anomalies */}
                  {anomalies.anomalies.map((anomaly, idx) => (
                    anomaly.price_anomalies && (
                      <div
                        key={`price-${idx}`}
                        className={`p-4 rounded-lg border ${getSeverityBgColor(
                          anomaly.price_anomalies.severity
                        )}`}
                      >
                        <div className="flex items-start gap-3">
                          <AlertCircle className="w-5 h-5 mt-1" />
                          <div className="flex-1">
                            <div className="flex justify-between items-start mb-2">
                              <h4 className="font-semibold">Anomalie de Prix</h4>
                              <span className={`px-3 py-1 rounded text-white text-xs font-medium ${
                                getSeverityColor(anomaly.price_anomalies.severity)
                              }`}>
                                {anomaly.price_anomalies.severity}
                              </span>
                            </div>
                            <dl className="space-y-2 text-sm">
                              <div className="flex justify-between">
                                <dt className="text-gray-600">Z-Score</dt>
                                <dd className="font-mono">{anomaly.price_anomalies.zscore}</dd>
                              </div>
                              <div className="flex justify-between">
                                <dt className="text-gray-600">Prix actuel</dt>
                                <dd className="font-mono">${anomaly.price_anomalies.current_price}</dd>
                              </div>
                              <div className="flex justify-between">
                                <dt className="text-gray-600">Prix moyen</dt>
                                <dd className="font-mono">${anomaly.price_anomalies.mean_price}</dd>
                              </div>
                            </dl>
                          </div>
                        </div>
                      </div>
                    )
                  ))}

                  {/* Volume Anomalies */}
                  {anomalies.anomalies.map((anomaly, idx) => (
                    anomaly.volume_anomalies && (
                      <div
                        key={`volume-${idx}`}
                        className={`p-4 rounded-lg border ${getSeverityBgColor(
                          anomaly.volume_anomalies.severity
                        )}`}
                      >
                        <div className="flex items-start gap-3">
                          <TrendingUp className="w-5 h-5 mt-1" />
                          <div className="flex-1">
                            <div className="flex justify-between items-start mb-2">
                              <h4 className="font-semibold">Anomalie de Volume</h4>
                              <span className={`px-3 py-1 rounded text-white text-xs font-medium ${
                                getSeverityColor(anomaly.volume_anomalies.severity)
                              }`}>
                                {anomaly.volume_anomalies.severity}
                              </span>
                            </div>
                            <dl className="space-y-2 text-sm">
                              <div className="flex justify-between">
                                <dt className="text-gray-600">Ratio de volume</dt>
                                <dd className="font-mono">{anomaly.volume_anomalies.volume_ratio}x</dd>
                              </div>
                              <div className="flex justify-between">
                                <dt className="text-gray-600">Volume actuel</dt>
                                <dd className="font-mono">{anomaly.volume_anomalies.current_volume}</dd>
                              </div>
                            </dl>
                          </div>
                        </div>
                      </div>
                    )
                  ))}
                </>
              ) : (
                <div className="p-4 bg-green-50 border border-green-200 rounded-lg text-green-700">
                  ✅ Aucune anomalie détectée
                </div>
              )}
            </div>
          )}

          {/* FORECAST TAB */}
          {activeTab === 'forecast' && forecast && (
            <div className="space-y-4">
              {forecast.success ? (
                <>
                  <div className={`p-4 rounded-lg border ${
                    forecast.confidence?.confidence_level === 'HIGH'
                      ? 'bg-green-50 border-green-200'
                      : forecast.confidence?.confidence_level === 'MEDIUM'
                      ? 'bg-yellow-50 border-yellow-200'
                      : 'bg-red-50 border-red-200'
                  }`}>
                    <div className="flex items-center gap-3">
                      <TrendingUp className="w-5 h-5" />
                      <div>
                        <p className="font-semibold">Niveau de confiance</p>
                        <p className="text-sm">
                          {forecast.confidence?.confidence_level} ({(
                            forecast.confidence?.confidence_score * 100
                          ).toFixed(0)}%)
                        </p>
                      </div>
                    </div>
                  </div>

                  <div className="p-4 bg-blue-50 border border-blue-200 rounded-lg">
                    <h4 className="font-semibold mb-3">Prévisions (5 périodes)</h4>
                    <div className="space-y-2">
                      {forecast.primary_forecast && forecast.primary_forecast.map((price, idx) => (
                        <div key={idx} className="flex justify-between items-center">
                          <span className="text-gray-600">Période +{idx + 1}</span>
                          <div className="flex items-center gap-2">
                            <span className="font-mono font-semibold">${price.toFixed(2)}</span>
                            <span className="text-xs text-gray-500">
                              {idx === 0
                                ? '→'
                                : price > forecast.primary_forecast[idx - 1]
                                ? '↑'
                                : '↓'}
                            </span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                </>
              ) : (
                <div className="p-4 bg-gray-50 border border-gray-200 rounded-lg text-gray-700">
                  Les prévisions ne sont pas disponibles. Données insuffisantes.
                </div>
              )}
            </div>
          )}

          {/* SUSPICIOUS BEHAVIOR TAB */}
          {activeTab === 'suspicious' && suspicious && (
            <div className="space-y-4">
              {suspicious.suspicious_behaviors && suspicious.suspicious_behaviors.length > 0 ? (
                <>
                  <div className={`p-4 rounded-lg border ${getSeverityBgColor(
                    suspicious.overall_risk_level
                  )}`}>
                    <div className="flex items-center gap-3">
                      <AlertTriangle className="w-5 h-5" />
                      <div>
                        <p className="font-semibold">Niveau de risque global</p>
                        <p className="text-sm">
                          <span className={`inline-block px-3 py-1 rounded text-white text-sm font-medium ${
                            getSeverityColor(suspicious.overall_risk_level)
                          }`}>
                            {suspicious.overall_risk_level}
                          </span>
                        </p>
                      </div>
                    </div>
                  </div>

                  {suspicious.suspicious_behaviors.map((behavior, idx) => (
                    <div
                      key={idx}
                      className={`p-4 rounded-lg border ${getSeverityBgColor(
                        behavior.confidence > 70 ? 'HIGH' : behavior.confidence > 40 ? 'MEDIUM' : 'LOW'
                      )}`}
                    >
                      <div className="flex items-start gap-3">
                        <AlertTriangle className="w-5 h-5 mt-1" />
                        <div className="flex-1">
                          <div className="flex justify-between items-start mb-2">
                            <h4 className="font-semibold">{behavior.type}</h4>
                            <span className={`px-3 py-1 rounded text-white text-xs font-medium ${
                              getSeverityColor(behavior.confidence > 70 ? 'HIGH' : behavior.confidence > 40 ? 'MEDIUM' : 'LOW')
                            }`}>
                              {(behavior.confidence).toFixed(0)}% confiance
                            </span>
                          </div>
                          <p className="text-sm text-gray-600">{behavior.description}</p>
                          {behavior.details && (
                            <dl className="space-y-2 text-sm mt-3">
                              {Object.entries(behavior.details).map(([key, value]) => (
                                <div key={key} className="flex justify-between">
                                  <dt className="text-gray-600 capitalize">{key.replace(/_/g, ' ')}</dt>
                                  <dd className="font-mono">{typeof value === 'number' ? value.toFixed(2) : value}</dd>
                                </div>
                              ))}
                            </dl>
                          )}
                        </div>
                      </div>
                    </div>
                  ))}
                </>
              ) : (
                <div className="p-4 bg-green-50 border border-green-200 rounded-lg text-green-700">
                  ✅ Aucun comportement suspect détecté
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default AnomalyMonitor;
