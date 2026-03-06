import React, { useEffect, useState } from 'react';
import { Newspaper, ExternalLink } from 'lucide-react';
import { marketService } from '../services/marketService';
import { format } from 'date-fns';

const NewsFeed = ({ symbol = null }) => {
  const [news, setNews] = useState([]);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    loadNews();
  }, [symbol]);

  const loadNews = async () => {
    try {
      const data = await marketService.getNews(symbol, 10);
      setNews(data);
    } catch (error) {
      console.error('Failed to load news:', error);
    } finally {
      setIsLoading(false);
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
        <Newspaper className="w-6 h-6 text-primary-500" />
        <h2 className="text-xl font-bold text-white">
          Actualités Financières {symbol && `- ${symbol}`}
        </h2>
      </div>

      <div className="space-y-4">
        {news.map((article) => (
          <a
            key={article.id}
            href={article.url}
            target="_blank"
            rel="noopener noreferrer"
            className="block bg-slate-700/50 rounded-lg p-4 hover:bg-slate-700 transition-colors group"
          >
            <div className="flex items-start justify-between mb-2">
              <h3 className="text-white font-semibold group-hover:text-primary-400 transition-colors flex-1 pr-4">
                {article.title}
              </h3>
              <ExternalLink className="w-4 h-4 text-slate-400 group-hover:text-primary-400 flex-shrink-0" />
            </div>
            
            <p className="text-slate-300 text-sm mb-3 line-clamp-2">
              {article.summary}
            </p>
            
            <div className="flex items-center justify-between text-sm">
              <span className="text-slate-400">{article.source}</span>
              <span className="text-slate-400">
                {format(new Date(article.published_at), 'dd/MM/yyyy HH:mm')}
              </span>
            </div>
          </a>
        ))}
      </div>
    </div>
  );
};

export default NewsFeed;
