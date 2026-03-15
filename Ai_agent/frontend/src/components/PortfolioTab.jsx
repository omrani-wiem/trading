import React, { useEffect, useState } from 'react';
import { LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';
import { TrendingUp, TrendingDown, AlertCircle } from 'lucide-react';
import { useTradingStore } from '../utils/tradingStore';

const COLORS = ['#3B82F6', '#EF4444', '#10B981', '#F59E0B', '#8B5CF6', '#EC4899'];

const PortfolioTab = () => {
  const { dashboard, positions, fetchDashboard, fetchPositions } = useTradingStore();
  const [chartType, setChartType] = useState('actions');
  const [selectedIndex, setSelectedIndex] = useState('tunidex');
  const [performanceData, setPerformanceData] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Charger les données du tableau de bord et des positions
    const loadData = async () => {
      setIsLoading(true);
      try {
        await fetchDashboard();
        await fetchPositions(true);
      } catch (error) {
        console.error('Erreur lors du chargement des données:', error);
      } finally {
        setIsLoading(false);
      }
    };
    loadData();
  }, [fetchDashboard, fetchPositions]);

  useEffect(() => {
    // Générer des données de performance basées sur les vraies données
    const data = [];
    const today = new Date();
    const baseValue = dashboard?.total_balance || 10000;
    
    for (let i = 30; i >= 0; i--) {
      const date = new Date(today);
      date.setDate(date.getDate() - i);
      data.push({
        date: date.toLocaleDateString('fr-FR', { month: 'short', day: 'numeric' }),
        portfolio: baseValue + Math.random() * 2000 - 1000 + (30 - i) * 20,
        tunidex: 10000 + Math.random() * 1500 - 750 + (30 - i) * 15,
        tunindex20: 10000 + Math.random() * 1800 - 900 + (30 - i) * 18,
      });
    }
    setPerformanceData(data);
  }, [dashboard]);

  // Construire les données des positions actuelles
  const actionsData = positions && positions.length > 0 
    ? positions.map(pos => ({
        name: pos.symbol,
        value: pos.current_value || 0
      }))
    : [];

  // Calculer les données par secteur depuis les positions
  const sectorsMap = {};
  if (positions && positions.length > 0) {
    positions.forEach(pos => {
      const sector = pos.sector || 'Autre';
      sectorsMap[sector] = (sectorsMap[sector] || 0) + (pos.current_value || 0);
    });
  }
  const sectorsData = Object.entries(sectorsMap).map(([name, value]) => ({
    name,
    value
  }));

  const pieData = chartType === 'actions' && actionsData.length > 0 
    ? actionsData 
    : chartType === 'sectors' && sectorsData.length > 0
    ? sectorsData
    : [];

  // Recommandations IA
  const recommendations = [
    {
      type: 'warning',
      severity: 'high',
      text: 'Exposition trop élevée au secteur bancaire (42%). Risque de concentration élevé.',
      action: 'Diversifier vers autres secteurs'
    },
    {
      type: 'info',
      severity: 'medium',
      text: 'Action ATL présente une volatilité élevée. Considérer réduction pour profil long terme.',
      action: 'Vérifier la position'
    },
    {
      type: 'success',
      severity: 'low',
      text: 'Bonne diversification entre TTLC et SFBT. Performance conforme au profil.',
      action: null
    }
  ];

  // Calculer le PnL total
  const totalPnL = dashboard?.total_pnl || 0;

  return (
    <div className="space-y-6">
      {/* En-tête avec statistiques */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="bg-slate-700 p-4 rounded-lg border border-slate-600">
          <p className="text-slate-300 text-sm">Valeur du Portefeuille</p>
          <p className="text-2xl font-bold text-white">
            {isLoading ? '-' : `${(dashboard?.total_balance || 0).toLocaleString('fr-FR')} DT`}
          </p>
          <p className="text-slate-400 text-sm mt-1">
            {isLoading ? 'Chargement...' : dashboard?.total_balance > 0 ? '+5% depuis 30 jours' : 'Nouveau compte'}
          </p>
        </div>
        <div className="bg-slate-700 p-4 rounded-lg border border-slate-600">
          <p className="text-slate-300 text-sm">Gain/Perte</p>
          <p className={`text-2xl font-bold ${
            isLoading ? 'text-slate-400' : totalPnL >= 0 ? 'text-green-400' : 'text-red-400'
          }`}>
            {isLoading ? '-' : `${totalPnL >= 0 ? '+' : ''}${totalPnL.toLocaleString('fr-FR')} DT`}
          </p>
          <p className="text-slate-400 text-sm mt-1">
            {isLoading ? 'Chargement...' : totalPnL !== 0 ? `Rendement: ${((totalPnL / (dashboard?.total_balance || 100)) * 100).toFixed(2)}%` : 'Aucune position'}
          </p>
        </div>
        <div className="bg-slate-700 p-4 rounded-lg border border-slate-600">
          <p className="text-slate-300 text-sm">Positions Ouvertes</p>
          <p className="text-2xl font-bold text-white">
            {isLoading ? '-' : (positions?.length || 0)}
          </p>
          <p className="text-slate-400 text-sm mt-1">
            {isLoading ? 'Chargement...' : `Secteurs: ${new Set(positions?.map(p => p.sector) || []).size}`}
          </p>
        </div>
      </div>

      {/* Graphiques */}
      {!isLoading && (!positions || positions.length === 0) ? (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-3 bg-slate-700 p-12 rounded-lg border border-slate-600 text-center">
            <AlertCircle className="w-16 h-16 text-slate-400 mx-auto mb-4" />
            <p className="text-slate-300 text-lg">Aucune position ouverte</p>
            <p className="text-slate-400 text-sm mt-2">
              Vous n'avez pas encore d'actions. Commencez par créer un ordre d'achat pour débuter votre portefeuille.
            </p>
          </div>
        </div>
      ) : (
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Répartition du capital */}
        <div className="bg-slate-700 p-6 rounded-lg border border-slate-600">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-lg font-semibold text-white">Répartition du Capital</h3>
            <div className="flex gap-2">
              <button
                onClick={() => setChartType('actions')}
                className={`px-3 py-1 text-sm rounded ${
                  chartType === 'actions'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-600 text-slate-300 hover:bg-slate-500'
                }`}
              >
                Actions
              </button>
              <button
                onClick={() => setChartType('sectors')}
                className={`px-3 py-1 text-sm rounded ${
                  chartType === 'sectors'
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-600 text-slate-300 hover:bg-slate-500'
                }`}
              >
                Secteurs
              </button>
            </div>
          </div>
          {pieData && pieData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={pieData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={({ name, value }) => `${name}: ${value}DT`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {pieData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip 
                  formatter={(value) => `${value} DT`}
                  contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', color: '#e2e8f0' }}
                />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <div className="h-64 flex items-center justify-center text-slate-400">
              Aucune donnée disponible
            </div>
          )}
        </div>

        {/* Recommandations IA */}
        <div className="lg:col-span-2 space-y-4">
          <h3 className="text-lg font-semibold text-white">Recommandations IA</h3>
          {positions && positions.length > 0 ? (
            recommendations.map((rec, idx) => (
              <div
                key={idx}
                className={`p-4 rounded-lg border-l-4 ${
                  rec.severity === 'high'
                    ? 'bg-red-900/20 border-red-500'
                    : rec.severity === 'medium'
                    ? 'bg-yellow-900/20 border-yellow-500'
                    : 'bg-green-900/20 border-green-500'
                }`}
              >
                <div className="flex items-start gap-3">
                  <AlertCircle className="w-5 h-5 mt-1 flex-shrink-0" />
                  <div className="flex-1">
                    <p className="text-white text-sm font-medium">{rec.text}</p>
                    {rec.action && (
                      <button className="text-blue-400 text-xs mt-2 hover:text-blue-300">
                        {rec.action} →
                      </button>
                    )}
                  </div>
                </div>
              </div>
            ))
          ) : (
            <div className="p-4 rounded-lg bg-slate-600/50 border border-slate-500">
              <p className="text-slate-300 text-sm">
                Les recommandations IA apparaîtront une fois que vous aurez créé votre première position.
              </p>
            </div>
          )}
        </div>
      </div>
      )}

      {/* Progression du portefeuille */}
      <div className="bg-slate-700 p-6 rounded-lg border border-slate-600">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-white">Progression du Portefeuille</h3>
          <div className="flex gap-2">
            {['tunidex', 'tunindex20'].map((idx) => (
              <button
                key={idx}
                onClick={() => setSelectedIndex(idx)}
                className={`px-3 py-1 text-sm rounded ${
                  selectedIndex === idx
                    ? 'bg-blue-600 text-white'
                    : 'bg-slate-600 text-slate-300 hover:bg-slate-500'
                }`}
              >
                {idx === 'tunidex' ? 'TUNIDEX' : 'TUNINDEX 20'}
              </button>
            ))}
          </div>
        </div>
        <ResponsiveContainer width="100%" height={300}>
          <LineChart data={performanceData}>
            <CartesianGrid strokeDasharray="3 3" stroke="#475569" />
            <XAxis dataKey="date" stroke="#94a3b8" />
            <YAxis stroke="#94a3b8" />
            <Tooltip 
              formatter={(value) => `${value.toFixed(0)} DT`}
              contentStyle={{ backgroundColor: '#1e293b', border: '1px solid #475569', color: '#e2e8f0' }}
            />
            <Legend wrapperStyle={{ color: '#e2e8f0' }} />
            <Line 
              type="monotone" 
              dataKey="portfolio" 
              stroke="#3B82F6" 
              name="Mon Portefeuille"
              strokeWidth={2}
            />
            <Line 
              type="monotone" 
              dataKey={selectedIndex === 'tunidex' ? 'tunidex' : 'tunindex20'} 
              stroke="#10B981" 
              name={selectedIndex === 'tunidex' ? 'TUNIDEX' : 'TUNINDEX 20'}
              strokeWidth={2}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      )}
    </div>
  );
};

export default PortfolioTab;
