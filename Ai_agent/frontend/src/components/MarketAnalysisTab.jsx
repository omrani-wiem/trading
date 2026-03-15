import React, { useState, useEffect } from 'react';
import { TrendingUp, TrendingDown, Search, MessageCircle, Zap } from 'lucide-react';

const MarketAnalysisTab = () => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedStock, setSelectedStock] = useState(null);
  const [stocks, setStocks] = useState([]);

  useEffect(() => {
    // Données fictives des actions
    const mockStocks = [
      {
        id: 1,
        symbol: 'TTLC',
        name: 'Tunisie Telecom',
        price: 2.15,
        change: 1.5,
        changePercent: 0.70,
        sentiment: 'positive',
        sentiment_score: 0.72,
        prediction: 2.35,
        news_count: 5,
        volume: 1250000,
        sector: 'Télécommunications'
      },
      {
        id: 2,
        symbol: 'SFBT',
        name: 'Société Française de Banque',
        price: 12.50,
        change: -0.25,
        changePercent: -1.96,
        sentiment: 'neutral',
        sentiment_score: 0.50,
        prediction: 12.80,
        news_count: 3,
        volume: 850000,
        sector: 'Banque'
      },
      {
        id: 3,
        symbol: 'BT',
        name: 'Banque de Tunisie',
        price: 28.50,
        change: 2.10,
        changePercent: 7.94,
        sentiment: 'positive',
        sentiment_score: 0.85,
        prediction: 31.20,
        news_count: 7,
        volume: 2100000,
        sector: 'Banque'
      },
      {
        id: 4,
        symbol: 'ATL',
        name: 'Amen Bank',
        price: 18.75,
        change: -1.05,
        changePercent: -5.30,
        sentiment: 'negative',
        sentiment_score: 0.25,
        prediction: 17.50,
        news_count: 4,
        volume: 950000,
        sector: 'Banque'
      },
      {
        id: 5,
        symbol: 'UIB',
        name: 'Union Internationale de Banques',
        price: 6.30,
        change: 0.15,
        changePercent: 2.44,
        sentiment: 'positive',
        sentiment_score: 0.68,
        prediction: 6.85,
        news_count: 2,
        volume: 620000,
        sector: 'Banque'
      },
    ];
    setStocks(mockStocks);
  }, []);

  const filteredStocks = stocks.filter(stock =>
    stock.symbol.toLowerCase().includes(searchTerm.toLowerCase()) ||
    stock.name.toLowerCase().includes(searchTerm.toLowerCase())
  );

  const getSentimentColor = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return 'bg-green-100 text-green-800';
      case 'negative':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getSentimentLabel = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return '😊 Positif';
      case 'negative':
        return '😟 Négatif';
      default:
        return '😐 Neutre';
    }
  };

  return (
    <div className="space-y-6">
      {/* Recherche */}
      <div className="bg-white p-6 rounded-lg shadow">
        <div className="relative">
          <Search className="absolute left-3 top-3 text-gray-400" />
          <input
            type="text"
            placeholder="Rechercher une action (symbole ou nom)..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      {/* Tableau des actions */}
      <div className="bg-white rounded-lg shadow overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-100 border-b">
              <tr>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Symbole</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prix</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Variation</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Sentiment</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prédiction</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Actualités</th>
                <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Action</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {filteredStocks.map((stock) => (
                <tr key={stock.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-6 py-4">
                    <div>
                      <p className="font-semibold text-gray-900">{stock.symbol}</p>
                      <p className="text-sm text-gray-600">{stock.name}</p>
                      <p className="text-xs text-gray-500">{stock.sector}</p>
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <p className="font-semibold text-gray-900">{stock.price} DT</p>
                    <p className="text-xs text-gray-500">Vol: {(stock.volume / 1000000).toFixed(1)}M</p>
                  </td>
                  <td className="px-6 py-4">
                    <div className="flex items-center gap-2">
                      {stock.change >= 0 ? (
                        <>
                          <TrendingUp size={16} className="text-green-600" />
                          <span className="text-green-600 font-semibold">
                            +{stock.change} ({stock.changePercent}%)
                          </span>
                        </>
                      ) : (
                        <>
                          <TrendingDown size={16} className="text-red-600" />
                          <span className="text-red-600 font-semibold">
                            {stock.change} ({stock.changePercent}%)
                          </span>
                        </>
                      )}
                    </div>
                  </td>
                  <td className="px-6 py-4">
                    <div className={`px-3 py-1 rounded-full text-sm font-medium inline-block ${getSentimentColor(stock.sentiment)}`}>
                      {getSentimentLabel(stock.sentiment)}
                    </div>
                    <p className="text-xs text-gray-600 mt-1">{(stock.sentiment_score * 100).toFixed(0)}%</p>
                  </td>
                  <td className="px-6 py-4">
                    <p className="font-semibold text-gray-900">{stock.prediction} DT</p>
                    <p className={`text-sm ${stock.prediction > stock.price ? 'text-green-600' : 'text-red-600'}`}>
                      {stock.prediction > stock.price ? '+' : ''}{((stock.prediction - stock.price) / stock.price * 100).toFixed(1)}%
                    </p>
                  </td>
                  <td className="px-6 py-4">
                    <span className="inline-flex items-center gap-1 bg-blue-100 text-blue-800 px-3 py-1 rounded-full text-sm font-medium">
                      <MessageCircle size={14} />
                      {stock.news_count}
                    </span>
                  </td>
                  <td className="px-6 py-4">
                    <button
                      onClick={() => setSelectedStock(stock)}
                      className="px-3 py-1 bg-blue-500 text-white rounded hover:bg-blue-600 transition-colors text-sm font-medium"
                    >
                      Détails
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>

      {/* Détails d'une action sélectionnée */}
      {selectedStock && (
        <div className="bg-white p-6 rounded-lg shadow">
          <div className="flex justify-between items-start mb-4">
            <div>
              <h3 className="text-2xl font-bold text-gray-900">{selectedStock.symbol}</h3>
              <p className="text-gray-600">{selectedStock.name}</p>
            </div>
            <button
              onClick={() => setSelectedStock(null)}
              className="text-gray-500 hover:text-gray-700"
            >
              ✕
            </button>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
            <div className="p-4 bg-blue-50 rounded-lg">
              <p className="text-gray-600 text-sm">Prix Actuel</p>
              <p className="text-2xl font-bold text-gray-900">{selectedStock.price}</p>
            </div>
            <div className="p-4 bg-green-50 rounded-lg">
              <p className="text-gray-600 text-sm">Prédiction IA</p>
              <p className="text-2xl font-bold text-green-600">{selectedStock.prediction}</p>
            </div>
            <div className="p-4 bg-yellow-50 rounded-lg">
              <p className="text-gray-600 text-sm">Sentiment</p>
              <p className="text-2xl font-bold text-yellow-600">{(selectedStock.sentiment_score * 100).toFixed(0)}%</p>
            </div>
            <div className="p-4 bg-purple-50 rounded-lg">
              <p className="text-gray-600 text-sm">Actualités</p>
              <p className="text-2xl font-bold text-purple-600">{selectedStock.news_count}</p>
            </div>
          </div>

          {/* Actualités */}
          <div>
            <h4 className="font-semibold text-gray-900 mb-3">Actualités récentes</h4>
            <div className="space-y-2">
              {[1, 2, 3].map((i) => (
                <div key={i} className="p-3 bg-gray-50 rounded-lg border border-gray-200">
                  <p className="text-sm font-medium text-gray-900">
                    Actualité {i}: {selectedStock.symbol} annonce les résultats T{i}
                  </p>
                  <p className="text-xs text-gray-600 mt-1">Il y a {i} jour(s)</p>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MarketAnalysisTab;
