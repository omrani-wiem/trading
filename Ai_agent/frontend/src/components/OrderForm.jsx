import React, { useState } from 'react';
import { TrendingUp, TrendingDown, ArrowUpRight, ArrowDownRight } from 'lucide-react';
import { useTradingStore } from '../utils/tradingStore';
import toast from 'react-hot-toast';

const OrderForm = ({ symbol = 'AAPL' }) => {
  const { createOrder } = useTradingStore();
  const [orderType, setOrderType] = useState('MARKET');
  const [side, setSide] = useState('BUY');
  const [quantity, setQuantity] = useState('');
  const [price, setPrice] = useState('');
  const [stopPrice, setStopPrice] = useState('');
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsLoading(true);

    try {
      const orderData = {
        symbol,
        order_type: orderType,
        side,
        quantity: parseFloat(quantity),
        price: price ? parseFloat(price) : null,
        stop_price: stopPrice ? parseFloat(stopPrice) : null
      };

      await createOrder(orderData);
      toast.success(`Ordre ${side === 'BUY' ? 'achat' : 'vente'} créé avec succès!`);
      
      // Réinitialiser le formulaire
      setQuantity('');
      setPrice('');
      setStopPrice('');
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Erreur lors de la création de l\'ordre');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <h2 className="text-xl font-bold text-white mb-4">Passage d'Ordre Rapide</h2>
      
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* Symbole */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-2">
            Symbole
          </label>
          <input
            type="text"
            value={symbol}
            disabled
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
          />
        </div>

        {/* Côté (Buy/Sell) */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-2">
            Type d'ordre
          </label>
          <div className="grid grid-cols-2 gap-2">
            <button
              type="button"
              onClick={() => setSide('BUY')}
              className={`flex items-center justify-center space-x-2 py-3 rounded-lg font-semibold transition-colors ${
                side === 'BUY'
                  ? 'bg-green-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              <ArrowUpRight className="w-5 h-5" />
              <span>ACHETER</span>
            </button>
            <button
              type="button"
              onClick={() => setSide('SELL')}
              className={`flex items-center justify-center space-x-2 py-3 rounded-lg font-semibold transition-colors ${
                side === 'SELL'
                  ? 'bg-red-600 text-white'
                  : 'bg-slate-700 text-slate-300 hover:bg-slate-600'
              }`}
            >
              <ArrowDownRight className="w-5 h-5" />
              <span>VENDRE</span>
            </button>
          </div>
        </div>

        {/* Type d'ordre */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-2">
            Type d'ordre
          </label>
          <select
            value={orderType}
            onChange={(e) => setOrderType(e.target.value)}
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
          >
            <option value="MARKET">Marché</option>
            <option value="LIMIT">Limite</option>
            <option value="STOP_LOSS">Stop Loss</option>
            <option value="TAKE_PROFIT">Take Profit</option>
          </select>
        </div>

        {/* Quantité */}
        <div>
          <label className="block text-slate-300 text-sm font-medium mb-2">
            Quantité
          </label>
          <input
            type="number"
            step="0.01"
            value={quantity}
            onChange={(e) => setQuantity(e.target.value)}
            placeholder="0.00"
            required
            className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
          />
        </div>

        {/* Prix (si limit) */}
        {(orderType === 'limit' || orderType === 'take_profit') && (
          <div>
            <label className="block text-slate-300 text-sm font-medium mb-2">
              Prix Limite
            </label>
            <input
              type="number"
              step="0.01"
              value={price}
              onChange={(e) => setPrice(e.target.value)}
              placeholder="0.00"
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
            />
          </div>
        )}

        {/* Stop Price */}
        {orderType === 'stop_loss' && (
          <div>
            <label className="block text-slate-300 text-sm font-medium mb-2">
              Prix Stop
            </label>
            <input
              type="number"
              step="0.01"
              value={stopPrice}
              onChange={(e) => setStopPrice(e.target.value)}
              placeholder="0.00"
              className="w-full bg-slate-700 border border-slate-600 rounded-lg px-4 py-2 text-white"
            />
          </div>
        )}

        {/* Bouton Submit */}
        <button
          type="submit"
          disabled={isLoading || !quantity}
          className={`w-full py-3 rounded-lg font-semibold transition-colors ${
            side === 'BUY'
              ? 'bg-green-600 hover:bg-green-700 text-white'
              : 'bg-red-600 hover:bg-red-700 text-white'
          } disabled:opacity-50 disabled:cursor-not-allowed`}
        >
          {isLoading ? (
            <span className="flex items-center justify-center">
              <div className="animate-spin rounded-full h-5 w-5 border-b-2 border-white mr-2"></div>
              Traitement...
            </span>
          ) : (
            `Passer l'ordre ${side === 'BUY' ? 'Achat' : 'Vente'}`
          )}
        </button>
      </form>

      {/* Info sur les commissions */}
      <div className="mt-4 p-3 bg-slate-700/50 rounded-lg">
        <p className="text-slate-400 text-sm">
          <span className="font-semibold">Commission:</span> 0.1% par transaction
        </p>
      </div>
    </div>
  );
};

export default OrderForm;
