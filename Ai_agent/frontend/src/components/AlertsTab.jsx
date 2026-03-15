import React, { useState } from 'react';
import { Plus, Edit2, Trash2, Bell, AlertCircle, TrendingUp, TrendingDown } from 'lucide-react';
import toast from 'react-hot-toast';

const AlertsTab = () => {
  const [alerts, setAlerts] = useState([
    {
      id: 1,
      symbol: 'TTLC',
      type: 'price_above',
      targetPrice: 2.50,
      active: true,
      createdAt: '2026-03-14',
      lastTriggered: null,
    },
    {
      id: 2,
      symbol: 'SFBT',
      type: 'price_below',
      targetPrice: 12.00,
      active: true,
      createdAt: '2026-03-13',
      lastTriggered: null,
    },
    {
      id: 3,
      symbol: 'BT',
      type: 'price_above',
      targetPrice: 30.00,
      active: false,
      createdAt: '2026-03-12',
      lastTriggered: '2026-03-12 14:30:00',
    },
  ]);

  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState({
    symbol: 'TTLC',
    type: 'price_above',
    targetPrice: 0,
  });

  const stockSymbols = ['TTLC', 'SFBT', 'BT', 'ATL', 'UIB'];

  const handleAddAlert = (e) => {
    e.preventDefault();

    if (!formData.targetPrice || formData.targetPrice <= 0) {
      toast.error('Veuillez entrer un prix valide');
      return;
    }

    const newAlert = {
      id: Math.max(...alerts.map(a => a.id), 0) + 1,
      ...formData,
      targetPrice: parseFloat(formData.targetPrice),
      active: true,
      createdAt: new Date().toISOString().split('T')[0],
      lastTriggered: null,
    };

    setAlerts([...alerts, newAlert]);
    setFormData({
      symbol: 'TTLC',
      type: 'price_above',
      targetPrice: 0,
    });
    setShowForm(false);
    toast.success('Alerte créée avec succès');
  };

  const handleToggleAlert = (id) => {
    setAlerts(alerts.map(a =>
      a.id === id ? { ...a, active: !a.active } : a
    ));
    toast.success('Alerte mise à jour');
  };

  const handleDeleteAlert = (id) => {
    setAlerts(alerts.filter(a => a.id !== id));
    toast.success('Alerte supprimée');
  };

  return (
    <div className="space-y-6">
      {/* Bouton ajouter alerte */}
      <div className="flex gap-2">
        <button
          onClick={() => setShowForm(!showForm)}
          className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition-colors flex items-center gap-2"
        >
          <Plus size={18} />
          Nouvelle Alerte
        </button>
      </div>

      {/* Formulaire d'ajout d'alerte */}
      {showForm && (
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold mb-4">Créer une Nouvelle Alerte</h3>
          <form onSubmit={handleAddAlert} className="space-y-4">
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Symbole
                </label>
                <select
                  value={formData.symbol}
                  onChange={(e) => setFormData({ ...formData, symbol: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  {stockSymbols.map((symbol) => (
                    <option key={symbol} value={symbol}>
                      {symbol}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Type d'Alerte
                </label>
                <select
                  value={formData.type}
                  onChange={(e) => setFormData({ ...formData, type: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                >
                  <option value="price_above">Prix au-dessus de</option>
                  <option value="price_below">Prix au-dessous de</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Prix Cible (DT)
                </label>
                <input
                  type="number"
                  step="0.01"
                  value={formData.targetPrice}
                  onChange={(e) => setFormData({ ...formData, targetPrice: e.target.value })}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                  placeholder="Ex: 2.50"
                />
              </div>
            </div>
            <div className="flex gap-2">
              <button
                type="submit"
                className="px-4 py-2 bg-green-500 text-white rounded-lg hover:bg-green-600 transition-colors"
              >
                Créer l'Alerte
              </button>
              <button
                type="button"
                onClick={() => setShowForm(false)}
                className="px-4 py-2 bg-gray-300 text-gray-700 rounded-lg hover:bg-gray-400 transition-colors"
              >
                Annuler
              </button>
            </div>
          </form>
        </div>
      )}

      {/* Résumé des alertes */}
      {alerts.length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="bg-blue-50 p-4 rounded-lg border border-blue-200">
            <div className="flex items-center gap-2 mb-2">
              <Bell size={20} className="text-blue-600" />
              <p className="text-sm font-medium text-gray-600">Alertes Actives</p>
            </div>
            <p className="text-2xl font-bold text-blue-600">
              {alerts.filter(a => a.active).length}
            </p>
          </div>
          <div className="bg-green-50 p-4 rounded-lg border border-green-200">
            <div className="flex items-center gap-2 mb-2">
              <TrendingUp size={20} className="text-green-600" />
              <p className="text-sm font-medium text-gray-600">Prix Au-Dessus</p>
            </div>
            <p className="text-2xl font-bold text-green-600">
              {alerts.filter(a => a.type === 'price_above' && a.active).length}
            </p>
          </div>
          <div className="bg-red-50 p-4 rounded-lg border border-red-200">
            <div className="flex items-center gap-2 mb-2">
              <TrendingDown size={20} className="text-red-600" />
              <p className="text-sm font-medium text-gray-600">Prix Au-Dessous</p>
            </div>
            <p className="text-2xl font-bold text-red-600">
              {alerts.filter(a => a.type === 'price_below' && a.active).length}
            </p>
          </div>
        </div>
      )}

      {/* Liste des alertes */}
      {alerts.length > 0 ? (
        <div className="bg-white rounded-lg shadow overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead className="bg-gray-100 border-b">
                <tr>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Symbole</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Type</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Prix Cible</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Créée le</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Dernière Alerte</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Statut</th>
                  <th className="px-6 py-3 text-left text-sm font-semibold text-gray-900">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y">
                {alerts.map((alert) => (
                  <tr key={alert.id} className="hover:bg-gray-50 transition-colors">
                    <td className="px-6 py-4">
                      <p className="font-semibold text-gray-900">{alert.symbol}</p>
                    </td>
                    <td className="px-6 py-4">
                      <span className={`inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm font-medium ${
                        alert.type === 'price_above'
                          ? 'bg-green-100 text-green-800'
                          : 'bg-red-100 text-red-800'
                      }`}>
                        {alert.type === 'price_above' ? (
                          <>
                            <TrendingUp size={14} />
                            Au-dessus
                          </>
                        ) : (
                          <>
                            <TrendingDown size={14} />
                            Au-dessous
                          </>
                        )}
                      </span>
                    </td>
                    <td className="px-6 py-4 text-gray-900 font-semibold">
                      {alert.targetPrice.toFixed(2)} DT
                    </td>
                    <td className="px-6 py-4 text-gray-900 text-sm">{alert.createdAt}</td>
                    <td className="px-6 py-4 text-gray-900 text-sm">
                      {alert.lastTriggered ? (
                        <span className="flex items-center gap-1">
                          <AlertCircle size={14} className="text-orange-600" />
                          {alert.lastTriggered}
                        </span>
                      ) : (
                        <span className="text-gray-500">-</span>
                      )}
                    </td>
                    <td className="px-6 py-4">
                      <button
                        onClick={() => handleToggleAlert(alert.id)}
                        className={`px-3 py-1 rounded-full text-sm font-medium transition-colors ${
                          alert.active
                            ? 'bg-green-100 text-green-800 hover:bg-green-200'
                            : 'bg-gray-100 text-gray-800 hover:bg-gray-200'
                        }`}
                      >
                        {alert.active ? '✓ Active' : '✕ Inactive'}
                      </button>
                    </td>
                    <td className="px-6 py-4">
                      <div className="flex gap-2">
                        <button
                          onClick={() => toast.info('Fonction non disponible')}
                          className="p-2 text-blue-600 hover:bg-blue-50 rounded transition-colors"
                          title="Modifier"
                        >
                          <Edit2 size={16} />
                        </button>
                        <button
                          onClick={() => handleDeleteAlert(alert.id)}
                          className="p-2 text-red-600 hover:bg-red-50 rounded transition-colors"
                          title="Supprimer"
                        >
                          <Trash2 size={16} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      ) : (
        <div className="bg-white p-12 rounded-lg shadow text-center">
          <Bell size={48} className="mx-auto text-gray-400 mb-4" />
          <p className="text-gray-600 text-lg">Aucune alerte configurée</p>
          <p className="text-gray-500 text-sm mt-2">Créez votre première alerte pour être notifié des changements de prix</p>
        </div>
      )}
    </div>
  );
};

export default AlertsTab;
