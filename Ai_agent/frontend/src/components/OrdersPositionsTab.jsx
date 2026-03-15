import React, { useState, useEffect } from 'react';
import { X, Check } from 'lucide-react';

const OrdersPositionsTab = () => {
  const [orders, setOrders] = useState([]);
  const [activeTab, setActiveTab] = useState('open');

  useEffect(() => {
    // Données fictives des ordres
    const mockOrders = [
      {
        id: 1,
        symbol: 'TTLC',
        type: 'buy',
        quantity: 100,
        price: 2.15,
        totalValue: 215,
        status: 'open',
        createdAt: '2026-03-14 09:30:00',
        filledQuantity: 0,
      },
      {
        id: 2,
        symbol: 'SFBT',
        type: 'sell',
        quantity: 50,
        price: 12.50,
        totalValue: 625,
        status: 'filled',
        createdAt: '2026-03-13 14:45:00',
        filledQuantity: 50,
      },
      {
        id: 3,
        symbol: 'BT',
        type: 'buy',
        quantity: 30,
        price: 28.50,
        totalValue: 855,
        status: 'partial',
        createdAt: '2026-03-12 11:20:00',
        filledQuantity: 15,
      },
      {
        id: 4,
        symbol: 'ATL',
        type: 'buy',
        quantity: 75,
        price: 18.75,
        totalValue: 1406.25,
        status: 'cancelled',
        createdAt: '2026-03-11 16:00:00',
        filledQuantity: 0,
      },
    ];
    setOrders(mockOrders);
  }, []);

  const filteredOrders = orders.filter(order => {
    if (activeTab === 'open') return ['open', 'partial'].includes(order.status);
    if (activeTab === 'filled') return order.status === 'filled';
    if (activeTab === 'cancelled') return order.status === 'cancelled';
    return true;
  });

  const getStatusColor = (status) => {
    switch (status) {
      case 'open':
        return 'bg-blue-100 text-blue-800';
      case 'partial':
        return 'bg-yellow-100 text-yellow-800';
      case 'filled':
        return 'bg-green-100 text-green-800';
      case 'cancelled':
        return 'bg-red-100 text-red-800';
      default:
        return 'bg-gray-100 text-gray-800';
    }
  };

  const getStatusLabel = (status) => {
    const labels = {
      'open': '⏳ En attente',
      'partial': '⚡ Exécution Partielle',
      'filled': '✓ Exécutée',
      'cancelled': '✕ Annulée',
    };
    return labels[status] || status;
  };

  const handleCancelOrder = (orderId) => {
    setOrders(orders.map(o =>
      o.id === orderId && ['open', 'partial'].includes(o.status)
        ? { ...o, status: 'cancelled' }
        : o
    ));
  };

  return (
    <div className="space-y-6">
      {/* Onglets */}
      <div className="bg-white rounded-t-lg shadow">
        <div className="flex border-b">
          {['open', 'filled', 'cancelled'].map((tab) => (
            <button
              key={tab}
              onClick={() => setActiveTab(tab)}
              className={`px-6 py-3 font-medium transition-colors ${
                activeTab === tab
                  ? 'border-b-2 border-blue-500 text-blue-600'
                  : 'text-gray-600 hover:text-gray-900'
              }`}
            >
              {tab === 'open' && 'Ordres Ouverts'}
              {tab === 'filled' && 'Ordres Exécutés'}
              {tab === 'cancelled' && 'Ordres Annulés'}
            </button>
          ))}
        </div>
      </div>

      {/* Tableau des ordres */}
      {filteredOrders.length > 0 ? (
        <div className="bg-white rounded-b-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-100 border-b">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Symbole</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Type</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Quantité</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prix Unitaire</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Valeur Totale</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Exécutée</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Statut</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Date</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {filteredOrders.map((order) => (
                  <tr key={order.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">
                      <p className="font-semibold text-gray-900">{order.symbol}</p>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-3 py-1 rounded text-sm font-medium ${
                        order.type === 'buy'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {order.type === 'buy' ? '↓ Achat' : '↑ Vente'}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-900 font-medium">{order.quantity}</td>
                    <td className="px-6 py-4 text-gray-900">{order.price.toFixed(2)} DT</td>
                    <td className="px-6 py-4 text-gray-900 font-semibold">{order.totalValue.toFixed(2)} DT</td>
                    <td className="px-6 py-4">
                      <div className="w-full bg-gray-200 rounded-full h-2">
                        <div
                          className="bg-blue-500 h-2 rounded-full transition-all"
                          style={{
                            width: `${(order.filledQuantity / order.quantity) * 100}%`,
                          }}
                        ></div>
                      </div>
                      <p className="text-xs text-gray-600 mt-1">
                        {order.filledQuantity}/{order.quantity}
                      </p>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-block px-3 py-1 rounded-full text-sm font-medium ${getStatusColor(order.status)}`}>
                        {getStatusLabel(order.status)}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-900 text-sm">{order.createdAt}</td>
                    <td className="px-6 py-4">
                      {['open', 'partial'].includes(order.status) && (
                        <button
                          onClick={() => handleCancelOrder(order.id)}
                          className="px-3 py-1 bg-red-500 text-white rounded hover:bg-red-600 transition-colors text-sm font-medium flex items-center gap-1"
                        >
                          <X size={14} />
                          Annuler
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white p-12 rounded-lg shadow text-center">
          <p className="text-gray-600 text-lg">Aucun ordre {activeTab}</p>
          <p className="text-gray-500 text-sm mt-2">Vous n'avez aucun ordre {activeTab}</p>
        </div>
      )}
    </div>
  );
};

export default OrdersPositionsTab;
