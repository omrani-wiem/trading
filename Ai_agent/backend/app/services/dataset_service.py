"""
Service pour charger, nettoyer et analyser les datasets BVMT
Supporte fichiers TXT et CSV
"""

import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class DatasetService:
    """Service pour gérer les datasets historiques BVMT"""
    
    DATASET_PATH = Path(__file__).parent.parent.parent / "dataset"
    
    @staticmethod
    def load_all_datasets() -> pd.DataFrame:
        """
        Charge tous les fichiers du dataset (TXT et CSV)
        Retourne un DataFrame consolidé
        """
        dfs = []
        
        # Charger fichiers TXT (2016-2021)
        for year in range(2016, 2022):
            txt_file = DatasetService.DATASET_PATH / f"histo_cotation_{year}.txt"
            if txt_file.exists():
                try:
                    # Utiliser engine python pour plus de flexibilité, ignorer les erreurs
                    df = pd.read_csv(
                        txt_file, 
                        sep=r'\s+',
                        engine='python',
                        on_bad_lines='skip',
                        dtype={'CODE': str}
                    )
                    df['ANNEE'] = year
                    dfs.append(df)
                    logger.info(f"✅ TXT {year}: {len(df)} lignes")
                except Exception as e:
                    logger.error(f"❌ Erreur TXT {year}: {e}")
        
        # Charger fichiers CSV (2022-2025)
        for year in range(2022, 2026):
            csv_file = DatasetService.DATASET_PATH / f"histo_cotation_{year}.csv"
            if csv_file.exists():
                try:
                    df = pd.read_csv(
                        csv_file, 
                        sep=';',
                        on_bad_lines='skip',
                        dtype={'CODE': str}
                    )
                    df['ANNEE'] = year
                    dfs.append(df)
                    logger.info(f"✅ CSV {year}: {len(df)} lignes")
                except Exception as e:
                    logger.error(f"❌ Erreur CSV {year}: {e}")
        
        # Charger fichiers web_histo
        for year in range(2022, 2024):
            web_file = DatasetService.DATASET_PATH / f"web_histo_cotation_{year}.csv"
            if web_file.exists():
                try:
                    df = pd.read_csv(
                        web_file, 
                        sep=';',
                        on_bad_lines='skip',
                        dtype={'CODE': str}
                    )
                    df['ANNEE'] = year
                    df['SOURCE'] = 'web'
                    dfs.append(df)
                    logger.info(f"✅ Web CSV {year}: {len(df)} lignes")
                except Exception as e:
                    logger.error(f"❌ Erreur Web CSV {year}: {e}")
        
        if not dfs:
            raise ValueError("Aucun dataset trouvé")
        
        # Consolider tous les DataFrames
        df_combined = pd.concat(dfs, ignore_index=True)
        logger.info(f"✅ Dataset total consolidé: {len(df_combined)} lignes")
        return df_combined
    
    @staticmethod
    def clean_dataset(df: pd.DataFrame) -> pd.DataFrame:
        """
        Nettoie le dataset:
        - Convertit les types de données
        - Supprime les doublons
        - Traite les valeurs manquantes
        - Standardise les noms de colonnes
        """
        try:
            df = df.copy()
            logger.info(f"Starting clean_dataset with {len(df)} rows")
            logger.info(f"Columns before cleanup: {len(df.columns)} total")
            
            # Standardiser et nettoyer les noms de colonnes - STRIP ET UPPERCASEV
            # Remplacer les espaces multiples par rien, puis uppercaseV
            df.columns = df.columns.str.strip().str.upper()
            
            # TRÈS IMPORTANT: Remove duplicate columns (keep first occurrence)
            df = df.loc[:, ~df.columns.duplicated(keep='first')]
            
            logger.info(f"Columns after cleanup: {list(df.columns)}")
            
            # Convertir SEANCE en datetime - tenter plusieurs formats
            if 'SEANCE' in df.columns:
                logger.info(f"Found SEANCE column, converting to datetime")
                try:
                    # Essayer format DD/MM/YYYY d'abord
                    df['SEANCE'] = pd.to_datetime(df['SEANCE'], format='%d/%m/%Y', errors='coerce')
                except Exception as e:
                    logger.warning(f"DD/MM/YYYY format failed: {e}")
                
                # Gérer les dates non converties (format alternatif)
                na_count = df['SEANCE'].isna().sum()
                logger.info(f"After first format attempt, NaN count: {na_count}")
                
                if na_count > 0:
                    try:
                        # Chercher les NaN et essayer le deuxième format
                        mask = df['SEANCE'].isna()
                        df.loc[mask, 'SEANCE'] = pd.to_datetime(df.loc[mask, 'SEANCE'], format='%Y-%m-%d', errors='coerce')
                    except Exception as e:
                        logger.warning(f"YYYY-MM-DD format failed: {e}")
                
                # Supprimer les lignes avec dates invalides
                original_len = len(df)
                valid_seance = df['SEANCE'].notna()
                df = df[valid_seance].copy()
                if len(df) < original_len:
                    logger.info(f"⚠️ Supprimé {original_len - len(df)} lignes avec dates invalides")
            
            logger.info(f"After handling SEANCE column: {len(df)} rows")
            
            # Colonnes numériques à convertir
            numeric_cols = ['OUVERTURE', 'CLOTURE', 'PLUS_BAS', 'PLUS_HAUT', 
                           'QUANTITE_NEGOCIEE', 'NB_TRANSACTION', 'CAPITAUX']
            
            for col in numeric_cols:
                if col in df.columns:
                    try:
                        df[col] = pd.to_numeric(df[col], errors='coerce')
                    except Exception as e:
                        logger.warning(f"Failed to convert {col} to numeric: {e}")
            
            logger.info(f"After numeric conversions: {len(df)} rows")
            
            # Supprimer les doublons
            if 'CODE' in df.columns and 'SEANCE' in df.columns:
                try:
                    df = df.drop_duplicates(subset=['SEANCE', 'CODE'], keep='last')
                except Exception as e:
                    logger.warning(f"Failed to drop duplicates: {e}")
            
            logger.info(f"After dropping duplicates: {len(df)} rows")
            
            # Supprimer les lignes où CLOTURE est 0 ou NaN - using .loc for safety
            orig_len = len(df)
            if 'CLOTURE' in df.columns:
                try:
                    # Use .isin() or comparison separately to avoid Series ambiguity
                    valid_rows = df['CLOTURE'].notna()  # All non-NaN
                    nonzero_rows = df['CLOTURE'] != 0   # All non-zero
                    
                    # Combine with & operator
                    clean_mask = valid_rows & nonzero_rows
                    
                    # Apply mask with .loc
                    df = df.loc[clean_mask].copy()
                    logger.info(f"✅ Dataset nettoyé: {len(df)} lignes (supprimé {orig_len - len(df)} invalides)")
                except Exception as e:
                    logger.error(f"Error filtering CLOTURE: {e}")
                    raise
            else:
                logger.warning("CLOTURE column not found, skipping filter")
            
            # Trier par date et code
            if 'SEANCE' in df.columns and 'CODE' in df.columns:
                try:
                    df = df.sort_values(['CODE', 'SEANCE'])
                except Exception as e:
                    logger.warning(f"Failed to sort: {e}")
            
            logger.info(f"Final dataset: {len(df)} rows")
            return df
            
        except Exception as e:
            logger.error(f"Critical error in clean_dataset: {e}")
            import traceback
            logger.error(traceback.format_exc())
            raise
        
        # Trier par date et code
        if 'SEANCE' in df.columns:
            df = df.sort_values(['CODE', 'SEANCE'])
        
        return df
    
    @staticmethod
    def get_symbol_timeseries(df: pd.DataFrame, symbol: str, 
                             lookback_days: int = 365) -> pd.DataFrame:
        """
        Extrait la série temporelle pour un symbole spécifique
        
        Args:
            df: DataFrame consolidé
            symbol: Code du symbole (ex: SFBT, BT, BIAT)
            lookback_days: Nombre de jours d'historique
        
        Returns:
            DataFrame avec colonne date et prix de clôture
        """
        # Trouver la colonne symbole
        symbol_col = None
        for col in ['VALEUR', 'CODE', 'SYMBOL']:
            if col in df.columns:
                symbol_col = col
                break
        
        if symbol_col is None:
            raise ValueError(f"Aucune colonne symbole trouvée")
        
        # Chercher par symbole (case-insensitive)
        mask = df[symbol_col].astype(str).str.upper() == symbol.upper()
        symbol_df = df[mask].copy()
        
        if symbol_df.empty:
            raise ValueError(f"Symbole {symbol} non trouvé")
        
        # Récupérer les derniers N jours
        if 'SEANCE' in symbol_df.columns:
            symbol_df = symbol_df.sort_values('SEANCE').tail(lookback_days)
        else:
            symbol_df = symbol_df.tail(lookback_days)
        
        # Détecter les colonnes nécessaires
        date_col = 'SEANCE' if 'SEANCE' in symbol_df.columns else None
        close_col = 'CLOTURE' if 'CLOTURE' in symbol_df.columns else None
        volume_col = 'QUANTITE_NEGOCIEE' if 'QUANTITE_NEGOCIEE' in symbol_df.columns else 'VOLUME'
        
        if not date_col or not close_col:
            raise ValueError(f"Colonnes date/close manquantes")
        
        # Convertir en format simple
        ts_df = symbol_df[[date_col, close_col, volume_col]].copy()
        ts_df.columns = ['date', 'close', 'volume']
        
        return ts_df.reset_index(drop=True)
    
    @staticmethod
    def get_available_symbols(df: pd.DataFrame) -> List[str]:
        """Récupère la liste des symboles disponibles"""
        # Chercher la colonne de symbole (peut s'appeler CODE, VALEUR, etc.)
        symbol_col = None
        for col in ['VALEUR', 'CODE', 'SYMBOL']:
            if col in df.columns:
                symbol_col = col
                break
        
        if symbol_col is None:
            logger.warning("Aucune colonne symbole trouvée")
            return []
        
        # Récupérer les symboles uniques et nettoyer
        symbols = df[symbol_col].unique().tolist()
        # Enlever NaN et vides
        symbols = [s for s in symbols if s and pd.notna(s) and str(s).strip()]
        return sorted(symbols)
    
    @staticmethod
    def calculate_liquidity_metrics(ts_df: pd.DataFrame) -> Dict:
        """
        Calcule les métriques de liquidité
        """
        if ts_df.empty:
            return {}
        
        avg_volume = ts_df['volume'].mean()
        std_volume = ts_df['volume'].std()
        
        # Probabilité de liquidité élevée/faible
        high_liquidity_prob = (ts_df['volume'] > avg_volume + std_volume).sum() / len(ts_df)
        low_liquidity_prob = (ts_df['volume'] < avg_volume - std_volume).sum() / len(ts_df)
        
        return {
            'avg_volume': float(avg_volume),
            'std_volume': float(std_volume),
            'high_liquidity_prob': float(high_liquidity_prob),
            'low_liquidity_prob': float(low_liquidity_prob),
            'total_volume': float(ts_df['volume'].sum())
        }
    
    @staticmethod
    def get_business_days_ahead(start_date: datetime, days: int = 5) -> List[datetime]:
        """
        Calcule les N prochains jours ouvrables (lundi-vendredi)
        """
        dates = []
        current = start_date + timedelta(days=1)
        
        while len(dates) < days:
            if current.weekday() < 5:  # 0-4 = lundi-vendredi
                dates.append(current)
            current += timedelta(days=1)
        
        return dates


# Instance globale
dataset_service = DatasetService()
