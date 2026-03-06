"""
Script pour tester et réinitialiser le mot de passe de l'utilisateur test
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.config.database import SessionLocal
from app.models.models import User
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def reset_test_user_password():
    """Réinitialise le mot de passe de l'utilisateur test"""
    db: Session = SessionLocal()
    
    try:
        # Trouver l'utilisateur test
        user = db.query(User).filter(User.email == "test@example.com").first()
        
        if not user:
            print("❌ Utilisateur test@example.com non trouvé")
            return
        
        # Nouveau mot de passe simple
        new_password = "test123"
        
        # Hasher le nouveau mot de passe
        try:
            hashed = pwd_context.hash(new_password)
            user.hashed_password = hashed
            db.commit()
            
            print("✅ Mot de passe réinitialisé avec succès!")
            print(f"   Email: {user.email}")
            print(f"   Username: {user.username}")
            print(f"   Nouveau mot de passe: {new_password}")
            
            # Test de vérification
            if pwd_context.verify(new_password, user.hashed_password):
                print("✅ Vérification du mot de passe: OK")
            else:
                print("❌ Vérification du mot de passe: ECHEC")
                
        except Exception as e:
            print(f"❌ Erreur lors du hashage: {e}")
            # Fallback: utiliser un hash simple pour les tests
            print("⚠️  Tentative avec un mot de passe plus court...")
            simple_password = "test"
            hashed = pwd_context.hash(simple_password)
            user.hashed_password = hashed
            db.commit()
            print(f"✅ Mot de passe défini sur: {simple_password}")
            
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()


def check_user_info():
    """Affiche les informations de l'utilisateur"""
    db: Session = SessionLocal()
    
    try:
        user = db.query(User).filter(User.email == "test@example.com").first()
        
        if user:
            print("\n" + "=" * 60)
            print("📋 Informations utilisateur:")
            print("=" * 60)
            print(f"ID: {user.id}")
            print(f"Email: {user.email}")
            print(f"Username: {user.username}")
            print(f"Full Name: {user.full_name}")
            print(f"Active: {user.is_active}")
            print(f"Verified: {user.is_verified}")
            print(f"KYC Verified: {user.kyc_verified}")
            print(f"Account Balance: {user.account_balance} TND")
            print(f"Hash (premiers 30 car): {user.hashed_password[:30]}...")
            print("=" * 60)
        else:
            print("❌ Utilisateur non trouvé")
            
    finally:
        db.close()


if __name__ == "__main__":
    print("🔧 Réinitialisation du mot de passe utilisateur test\n")
    check_user_info()
    print()
    reset_test_user_password()
    print()
    check_user_info()
