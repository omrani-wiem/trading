import React, { useEffect, useState, useRef } from 'react';
import { createChart } from 'lightweight-charts';
import { analysisService } from '../services/analysisService';
import { Activity, TrendingUp } from 'lucide-react';

const TradingChart = ({ symbol = 'AAPL', interval = '1d', period = '6mo' }) => {
  const chartContainerRef = useRef(null);
  const chartRef = useRef(null);
  const [indicators, setIndicators] = useState(null);
  const [signals, setSignals] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    if (!chartContainerRef.current) return;

    // Créer le graphique
    const chart = createChart(chartContainerRef.current, {
      width: chartContainerRef.current.clientWidth,
      height: 500,
      layout: {
        background: { color: '#1e293b' },
        textColor: '#d1d5db',
      },
      grid: {
        vertLines: { color: '#334155' },
        horzLines: { color: '#334155' },
      },
      crosshair: {
        mode: 1,
      },
      rightPriceScale: {
        borderColor: '#334155',
      },
      timeScale: {
        borderColor: '#334155',
        timeVisible: true,
      },
    });

    chartRef.current = chart;

    // Charger les données
    loadChartData(chart);

    // Resize handler
    const handleResize = () => {
      if (chartContainerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (chartRef.current) {
        chartRef.current.remove();
      }
    };
  }, [symbol, interval, period]);

  const loadChartData = async (chart) => {
    try {
      setIsLoading(true);
      console.log('📊 Loading chart data for', symbol, interval, period);

      // Charger les données avec indicateurs
      const data = await analysisService.getChartData(symbol, interval, period);
      console.log('✅ Chart data loaded:', data);
      
      if (!data || !data.data || data.data.length === 0) {
        console.error('❌ No data received from API');
        setIsLoading(false);
        return;
      }
      
      console.log(`📈 Processing ${data.data.length} candles`);
      
      // Convertir les données pour le graphique
      const candleData = data.data.map(d => ({
        time: new Date(d.timestamp).getTime() / 1000,
        open: d.open,
        high: d.high,
        low: d.low,
        close: d.close,
      }));
      
      console.log('🕯️ Candle data prepared:', candleData.length, 'candles');
      console.log('First candle:', candleData[0]);

      // Série de chandelles
      const candleSeries = chart.addCandlestickSeries({
        upColor: '#10b981',
        downColor: '#ef4444',
        borderVisible: false,
        wickUpColor: '#10b981',
        wickDownColor: '#ef4444',
      });
      candleSeries.setData(candleData);
      console.log('✅ Candlestick series added');

      // Ajouter les moyennes mobiles
      const sma20Data = data.data
        .filter(d => d.SMA_20 !== null)
        .map(d => ({
          time: new Date(d.timestamp).getTime() / 1000,
          value: d.SMA_20,
        }));

      const sma50Data = data.data
        .filter(d => d.SMA_50 !== null)
        .map(d => ({
          time: new Date(d.timestamp).getTime() / 1000,
          value: d.SMA_50,
        }));

      if (sma20Data.length > 0) {
        const sma20Series = chart.addLineSeries({
          color: '#3b82f6',
          lineWidth: 2,
          title: 'SMA 20',
        });
        sma20Series.setData(sma20Data);
      }

      if (sma50Data.length > 0) {
        const sma50Series = chart.addLineSeries({
          color: '#f59e0b',
          lineWidth: 2,
          title: 'SMA 50',
        });
        sma50Series.setData(sma50Data);
      }

      // Charger les indicateurs techniques
      const indicatorsData = await analysisService.getTechnicalIndicators(symbol, interval, period);
      setIndicators(indicatorsData.indicators);

      // Charger les signaux
      const signalsData = await analysisService.getTradingSignals(symbol, interval, period);
      setSignals(signalsData.signals);

      setIsLoading(false);
    } catch (error) {
      console.error('Error loading chart data:', error);
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      {/* En-tête */}
      <div className="flex items-center justify-between mb-4">
        <div>
          <h2 className="text-xl font-bold text-white">{symbol}</h2>
          <p className="text-slate-400 text-sm">Graphique en temps réel avec analyse technique</p>
        </div>
        <div className="flex items-center space-x-2">
          <Activity className="w-5 h-5 text-green-500 animate-pulse-glow" />
          <span className="text-green-400 text-sm font-medium">En direct</span>
        </div>
      </div>

      {/* Graphique */}
      <div ref={chartContainerRef} className="w-full relative">
        {isLoading && (
          <div className="absolute inset-0 flex items-center justify-center bg-slate-800/80 z-10">
            <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500"></div>
          </div>
        )}
      </div>

      {/* Indicateurs techniques */}
      {indicators && (
        <div className="mt-6 grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-slate-400 text-xs mb-1">RSI (14)</p>
            <p className={`text-lg font-bold ${
              indicators.RSI > 70 ? 'text-red-400' : 
              indicators.RSI < 30 ? 'text-green-400' : 
              'text-white'
            }`}>
              {indicators.RSI?.toFixed(2)}
            </p>
          </div>
          
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-slate-400 text-xs mb-1">MACD</p>
            <p className="text-lg font-bold text-white">
              {indicators.MACD?.toFixed(2)}
            </p>
          </div>
          
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-slate-400 text-xs mb-1">BB Upper</p>
            <p className="text-lg font-bold text-white">
              {indicators.BB_upper?.toFixed(2)}
            </p>
          </div>
          
          <div className="bg-slate-700/50 rounded-lg p-3">
            <p className="text-slate-400 text-xs mb-1">ATR</p>
            <p className="text-lg font-bold text-white">
              {indicators.ATR?.toFixed(2)}
            </p>
          </div>
        </div>
      )}

      {/* Signaux de trading */}
      {signals.length > 0 && (
        <div className="mt-6">
          <h3 className="text-white font-semibold mb-3 flex items-center">
            <TrendingUp className="w-5 h-5 mr-2" />
            Signaux de Trading
          </h3>
          <div className="space-y-2">
            {signals.map((signal, index) => (
              <div
                key={index}
                className={`flex items-center justify-between p-3 rounded-lg ${
                  signal.type === 'buy'
                    ? 'bg-green-900/30 border border-green-600'
                    : 'bg-red-900/30 border border-red-600'
                }`}
              >
                <div className="flex items-center space-x-3">
                  <span className={`px-2 py-1 rounded text-xs font-bold ${
                    signal.type === 'buy'
                      ? 'bg-green-600 text-white'
                      : 'bg-red-600 text-white'
                  }`}>
                    {signal.type.toUpperCase()}
                  </span>
                  <span className="text-white font-medium">{signal.indicator}</span>
                </div>
                <span className="text-slate-300 text-sm">{signal.reason}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default TradingChart;
