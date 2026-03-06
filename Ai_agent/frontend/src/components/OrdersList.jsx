import React, { useEffect } from 'react';
import { Clock, CheckCircle, XCircle, AlertCircle } from 'lucide-react';
import { useTradingStore } from '../utils/tradingStore';
import { format } from 'date-fns';
import toast from 'react-hot-toast';

const OrdersList = () => {
  const { orders, fetchOrders, cancelOrder } = useTradingStore();

  useEffect(() => {
    fetchOrders();
    
    const interval = setInterval(() => {
      fetchOrders();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const handleCancelOrder = async (orderId) => {
    if (!confirm('Êtes-vous sûr de vouloir annuler cet ordre ?')) return;

    try {
      await cancelOrder(orderId);
      toast.success('Ordre annulé avec succès!');
    } catch (error) {
      toast.error('Erreur lors de l\'annulation de l\'ordre');
    }
  };

  const getStatusIcon = (status) => {
    const statusLower = status.toLowerCase();
    switch (statusLower) {
      case 'filled':
        return <CheckCircle className="w-5 h-5 text-green-400" />;
      case 'cancelled':
        return <XCircle className="w-5 h-5 text-red-400" />;
      case 'pending':
      case 'open':
        return <Clock className="w-5 h-5 text-yellow-400" />;
      default:
        return <AlertCircle className="w-5 h-5 text-slate-400" />;
    }
  };

  const getStatusBadge = (status) => {
    const statusLower = status.toLowerCase();
    const styles = {
      filled: 'bg-green-900/50 text-green-400 border-green-600',
      cancelled: 'bg-red-900/50 text-red-400 border-red-600',
      pending: 'bg-yellow-900/50 text-yellow-400 border-yellow-600',
      open: 'bg-blue-900/50 text-blue-400 border-blue-600',
      rejected: 'bg-red-900/50 text-red-400 border-red-600'
    };

    return (
      <span className={`inline-flex items-center px-2 py-1 rounded text-xs font-bold border ${styles[statusLower] || 'bg-slate-700 text-slate-400'}`}>
        {getStatusIcon(status)}
        <span className="ml-1">{status.replace('_', ' ')}</span>
      </span>
    );
  };

  if (!orders) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto"></div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-xl font-bold text-white mb-4">Historique des Ordres</h2>
      
      {orders.length === 0 ? (
        <div className="text-center py-8">
          <p className="text-slate-400">Aucun ordre trouvé</p>
        </div>
      ) : (
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-slate-700">
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Date</th>
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Symbole</th>
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Type</th>
                <th className="text-left text-slate-400 text-sm font-medium py-3 px-2">Côté</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">Quantité</th>
                <th className="text-right text-slate-400 text-sm font-medium py-3 px-2">Prix</th>
                <th className="text-center text-slate-400 text-sm font-medium py-3 px-2">Statut</th>
                <th className="text-center text-slate-400 text-sm font-medium py-3 px-2">Actions</th>
              </tr>
            </thead>
            <tbody>
              {orders.map((order) => (
                <tr key={order.id} className="border-b border-slate-700 hover:bg-slate-700/50">
                  <td className="py-3 px-2 text-slate-300 text-sm">
                    {format(new Date(order.created_at), 'dd/MM/yyyy HH:mm')}
                  </td>
                  <td className="py-3 px-2">
                    <span className="text-white font-semibold">{order.symbol}</span>
                  </td>
                  <td className="py-3 px-2">
                    <span className="text-slate-300 text-sm">
                      {order.order_type.replace(/_/g, ' ').toLowerCase().replace(/\b\w/g, l => l.toUpperCase())}
                    </span>
                  </td>
                  <td className="py-3 px-2">
                    <span className={`px-2 py-1 rounded text-xs font-bold ${
                      order.side === 'BUY'
                        ? 'bg-green-900/50 text-green-400'
                        : 'bg-red-900/50 text-red-400'
                    }`}>
                      {order.side}
                    </span>
                  </td>
                  <td className="text-right text-white py-3 px-2">
                    {order.filled_quantity}/{order.quantity}
                  </td>
                  <td className="text-right text-white py-3 px-2">
                    ${order.price ? order.price.toFixed(2) : 'Market'}
                  </td>
                  <td className="text-center py-3 px-2">
                    {getStatusBadge(order.status)}
                  </td>
                  <td className="text-center py-3 px-2">
                    {(order.status === 'PENDING' || order.status === 'OPEN') && (
                      <button
                        onClick={() => handleCancelOrder(order.id)}
                        className="px-3 py-1 bg-red-600 hover:bg-red-700 text-white rounded text-sm font-medium transition-colors"
                      >
                        Annuler
                      </button>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
};

export default OrdersList;
