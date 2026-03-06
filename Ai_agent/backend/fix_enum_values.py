"""
Script pour corriger les valeurs enum dans la base de données
"""
import sys
from pathlib import Path

# Ajouter le répertoire parent au path
sys.path.append(str(Path(__file__).parent))

from app.config.database import SessionLocal, engine
from sqlalchemy import text

def fix_enum_values():
    """Convertit toutes les valeurs enum en majuscules dans la base de données"""
    db = SessionLocal()
    
    try:
        print("🔧 Correction des valeurs enum dans la base de données...")
        
        # Corriger les types d'ordres (order_type)
        print("\n📊 Correction des order_type...")
        db.execute(text("""
            UPDATE orders 
            SET order_type = UPPER(order_type)
            WHERE order_type != UPPER(order_type)
        """))
        
        # Corriger les côtés d'ordre (side)
        print("📊 Correction des order_side...")
        db.execute(text("""
            UPDATE orders 
            SET side = UPPER(side)
            WHERE side != UPPER(side)
        """))
        
        # Corriger les statuts d'ordre (status)
        print("📊 Correction des order_status...")
        db.execute(text("""
            UPDATE orders 
            SET status = UPPER(status)
            WHERE status != UPPER(status)
        """))
        
        # Corriger les sides de position (si la table existe)
        print("📊 Correction des position sides...")
        try:
            db.execute(text("""
                UPDATE positions 
                SET side = UPPER(side)
                WHERE side != UPPER(side)
            """))
        except Exception as e:
            print(f"   ⚠️  Positions table may not exist yet: {e}")
        
        # Corriger les types de transaction
        print("📊 Correction des transaction_type...")
        try:
            db.execute(text("""
                UPDATE transactions 
                SET transaction_type = UPPER(transaction_type)
                WHERE transaction_type != UPPER(transaction_type)
            """))
        except Exception as e:
            print(f"   ⚠️  Transactions table may not exist yet: {e}")
        
        # Corriger les rôles utilisateur
        print("📊 Correction des user roles...")
        try:
            db.execute(text("""
                UPDATE users 
                SET role = UPPER(role)
                WHERE role != UPPER(role)
            """))
        except Exception as e:
            print(f"   ⚠️  Users role column may not exist: {e}")
        
        db.commit()
        print("\n✅ Toutes les valeurs enum ont été corrigées avec succès!")
        
        # Afficher un résumé
        print("\n📈 Résumé:")
        result = db.execute(text("SELECT COUNT(*) as count FROM orders")).first()
        print(f"   - Ordres dans la base: {result[0]}")
        
        result = db.execute(text("SELECT COUNT(*) as count FROM positions")).first()
        print(f"   - Positions dans la base: {result[0]}")
        
        result = db.execute(text("SELECT COUNT(*) as count FROM transactions")).first()
        print(f"   - Transactions dans la base: {result[0]}")
        
    except Exception as e:
        db.rollback()
        print(f"\n❌ Erreur lors de la correction: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    fix_enum_values()
