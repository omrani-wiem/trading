import React, { useEffect, useState } from 'react';
import { Calendar as CalendarIcon, TrendingUp } from 'lucide-react';
import { marketService } from '../services/marketService';
import { format } from 'date-fns';

const EconomicCalendar = () => {
  const [events, setEvents] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadEvents();
  }, []);

  const loadEvents = async () => {
    try {
      const data = await marketService.getEconomicCalendar();
      setEvents(data);
    } catch (error) {
      console.error('Failed to load economic calendar:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getImpactColor = (impact) => {
    switch (impact) {
      case 'high':
        return 'bg-red-500';
      case 'medium':
        return 'bg-orange-500';
      case 'low':
        return 'bg-yellow-500';
      default:
        return 'bg-gray-500';
    }
  };

  if (isLoading) {
    return (
      <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-500 mx-auto"></div>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-lg p-6 border border-slate-700">
      <div className="flex items-center space-x-2 mb-4">
        <CalendarIcon className="w-6 h-6 text-primary-500" />
        <h2 className="text-xl font-bold text-white">Calendrier Économique</h2>
      </div>

      <div className="space-y-3">
        {events.map((event) => (
          <div key={event.id} className="bg-slate-700/50 rounded-lg p-4 hover:bg-slate-700 transition-colors">
            <div className="flex items-start justify-between">
              <div className="flex-1">
                <div className="flex items-center space-x-3 mb-2">
                  <span className={`w-2 h-2 rounded-full ${getImpactColor(event.impact)}`}></span>
                  <span className="text-slate-400 text-sm">
                    {format(new Date(event.date), 'dd/MM/yyyy HH:mm')}
                  </span>
                  <span className="px-2 py-1 bg-slate-600 rounded text-xs font-semibold text-white">
                    {event.country}
                  </span>
                </div>
                <h3 className="text-white font-semibold mb-2">{event.event}</h3>
                <div className="flex items-center space-x-4 text-sm">
                  {event.forecast && (
                    <div>
                      <span className="text-slate-400">Prévision: </span>
                      <span className="text-white font-medium">{event.forecast}</span>
                    </div>
                  )}
                  {event.previous && (
                    <div>
                      <span className="text-slate-400">Précédent: </span>
                      <span className="text-white font-medium">{event.previous}</span>
                    </div>
                  )}
                  {event.actual && (
                    <div>
                      <span className="text-slate-400">Actuel: </span>
                      <span className="text-green-400 font-medium">{event.actual}</span>
                    </div>
                  )}
                </div>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-bold text-white ${
                event.impact === 'high'
                  ? 'bg-red-600'
                  : event.impact === 'medium'
                  ? 'bg-orange-600'
                  : 'bg-yellow-600'
              }`}>
                {event.impact.toUpperCase()}
              </span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default EconomicCalendar;
