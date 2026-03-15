"""
Service de visualisation pour les prédictions
Génère des graphiques PNG base64
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta
from io import BytesIO
import base64
import logging
from typing import Dict, List, Tuple

logger = logging.getLogger(__name__)


class VisualizationService:
    """Service pour générer les visualisations"""
    
    @staticmethod
    def setup_style():
        """Configure le style des graphiques"""
        plt.style.use('seaborn-v0_8-darkgrid')
        plt.rcParams['figure.figsize'] = (14, 8)
        plt.rcParams['font.size'] = 10
        plt.rcParams['axes.labelsize'] = 11
        plt.rcParams['axes.titlesize'] = 13
    
    @staticmethod
    def plot_forecast_vs_historical(ts_df: pd.DataFrame,
                                   predictions: List[Dict],
                                   symbol: str,
                                   metrics: Dict) -> str:
        """
        Crée un graphique: Prédictions vs Historique avec intervalle de confiance
        Retourne l'image en base64
        """
        try:
            VisualizationService.setup_style()
            
            fig, ax = plt.subplots(figsize=(14, 7))
            
            # Historique (derniers 60 jours)
            historical_days = 60
            hist_subset = ts_df.tail(historical_days).copy()
            hist_subset['date'] = pd.to_datetime(hist_subset['date'])
            
            ax.plot(hist_subset['date'], hist_subset['close'], 
                   'b-', linewidth=2, label='Prix historique', marker='o', markersize=4)
            
            # Prédictions
            if predictions:
                pred_dates = [datetime.strptime(p['date'], '%Y-%m-%d') for p in predictions]
                pred_prices = [p['price'] for p in predictions]
                
                ax.plot(pred_dates, pred_prices, 'r--', linewidth=2.5, 
                       label='Prédictions (ARIMA)', marker='s', markersize=6)
                
                # Zone de confiance (±10% autour des prédictions)
                confidence_upper = [p * 1.1 for p in pred_prices]
                confidence_lower = [p * 0.9 for p in pred_prices]
                
                ax.fill_between(pred_dates, confidence_lower, confidence_upper,
                               alpha=0.2, color='red', label='Intervalle de confiance ±10%')
            
            # Mise en forme
            ax.set_xlabel('Date', fontsize=12, fontweight='bold')
            ax.set_ylabel('Prix (TND)', fontsize=12, fontweight='bold')
            ax.set_title(f'Prédictions de Prix - {symbol}\n{metrics["directional_accuracy"]:.1f}% de précision directionnelle',
                        fontsize=14, fontweight='bold', pad=20)
            
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%d/%m'))
            ax.xaxis.set_major_locator(mdates.AutoDateLocator())
            plt.xticks(rotation=45, ha='right')
            
            ax.legend(loc='upper left', fontsize=10, framealpha=0.95)
            ax.grid(True, alpha=0.3)
            
            # Statistiques en encadré
            stats_text = f"RMSE: {metrics['rmse']:.4f}\nMAE: {metrics['mae']:.4f}\nMAPE: {metrics['mape']:.2f}%"
            ax.text(0.02, 0.98, stats_text, transform=ax.transAxes,
                   fontsize=10, verticalalignment='top',
                   bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))
            
            plt.tight_layout()
            
            # Convertir en base64
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode()
            plt.close()
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Erreur visualisation: {e}")
            return None
    
    @staticmethod
    def plot_liquidity_analysis(ts_df: pd.DataFrame,
                               symbol: str,
                               liquidity_metrics: Dict) -> str:
        """
        Crée un graphique d'analyse de liquidité
        """
        try:
            VisualizationService.setup_style()
            
            fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 8))
            
            # Graphique 1: Volume dans le temps
            ts_df['date'] = pd.to_datetime(ts_df['date'])
            ax1.bar(ts_df['date'].tail(60), ts_df['volume'].tail(60), 
                   color='steelblue', alpha=0.7, label='Volume')
            ax1.axhline(liquidity_metrics['avg_volume'], color='red', linestyle='--',
                       linewidth=2, label=f"Moyenne: {liquidity_metrics['avg_volume']:.0f}")
            ax1.set_ylabel('Volume', fontsize=11, fontweight='bold')
            ax1.set_title(f'Analyse de Liquidité - {symbol}', fontsize=13, fontweight='bold')
            ax1.legend()
            ax1.grid(True, alpha=0.3)
            
            # Graphique 2: Distribution de liquidité
            high_prob = liquidity_metrics['high_liquidity_prob'] * 100
            low_prob = liquidity_metrics['low_liquidity_prob'] * 100
            normal_prob = 100 - high_prob - low_prob
            
            colors = ['green', 'orange', 'red']
            sizes = [high_prob, normal_prob, low_prob]
            labels = [f'Élevée\n{high_prob:.1f}%', 
                     f'Normale\n{normal_prob:.1f}%',
                     f'Faible\n{low_prob:.1f}%']
            
            ax2.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%',
                   startangle=90, textprops={'fontsize': 11, 'fontweight': 'bold'})
            ax2.set_title('Distribution de Liquidité Attendue', fontsize=12, fontweight='bold')
            
            plt.tight_layout()
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode()
            plt.close()
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Erreur graphique liquidité: {e}")
            return None
    
    @staticmethod
    def plot_future_prices_bar(predictions: List[Dict], symbol: str) -> str:
        """
        Crée un graphique en barre des prédictions futures
        """
        try:
            VisualizationService.setup_style()
            
            fig, ax = plt.subplots(figsize=(12, 6))
            
            dates = [p['date'] for p in predictions]
            prices = [p['price'] for p in predictions]
            changes = [p['change_percent'] for p in predictions]
            colors = ['green' if c > 0 else 'red' for c in changes]
            
            bars = ax.bar(range(len(dates)), prices, color=colors, alpha=0.7, edgecolor='black', linewidth=1.5)
            
            # Ajouter les étiquettes de changement
            for i, (bar, change, price, date) in enumerate(zip(bars, changes, prices, dates)):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{price:.2f}\n({change:+.1f}%)',
                       ha='center', va='bottom', fontsize=9, fontweight='bold')
            
            ax.set_xlabel('Date', fontsize=11, fontweight='bold')
            ax.set_ylabel('Prix Prédit (TND)', fontsize=11, fontweight='bold')
            ax.set_title(f'Prédictions de Prix - Prochains jours - {symbol}',
                        fontsize=13, fontweight='bold', pad=20)
            ax.set_xticks(range(len(dates)))
            ax.set_xticklabels([d[:5] for d in dates], rotation=45)
            ax.grid(True, alpha=0.3, axis='y')
            
            plt.tight_layout()
            
            buffer = BytesIO()
            plt.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
            buffer.seek(0)
            image_base64 = base64.b64encode(buffer.read()).decode()
            plt.close()
            
            return image_base64
            
        except Exception as e:
            logger.error(f"Erreur graphique prédictions: {e}")
            return None
    
    @staticmethod
    def create_summary_report(symbol: str,
                            current_price: float,
                            predictions: List[Dict],
                            metrics: Dict,
                            liquidity: Dict,
                            trend: str,
                            confidence_level: str) -> Dict[str, str]:
        """
        Crée un rapport complet avec tous les graphiques
        """
        report = {
            'symbol': symbol,
            'current_price': current_price,
            'trend': trend,
            'confidence': confidence_level,
            'predictions': predictions,
            'metrics': metrics,
            'liquidity': liquidity
        }
        
        return report


visualization_service = VisualizationService()
