"""
Script pour créer un utilisateur de test
Usage: python create_test_user.py
"""

import sys
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.config.database import SessionLocal, engine, Base
from app.models.models import User
from app.services.auth_service import AuthService

# Créer les tables si elles n'existent pas
Base.metadata.create_all(bind=engine)


def create_test_user():
    """Crée un utilisateur de test"""
    db: Session = SessionLocal()
    
    try:
        # Vérifier si l'utilisateur existe déjà
        existing_user = db.query(User).filter(User.email == "test@example.com").first()
        
        if existing_user:
            print("✅ Utilisateur de test existe déjà:")
            print(f"   Email: {existing_user.email}")
            print(f"   Username: {existing_user.username}")
            print(f"   Solde: {existing_user.account_balance} TND")
            print(f"   Actif: {existing_user.is_active}")
            return existing_user
        
        # Créer un nouvel utilisateur
        hashed_password = AuthService.get_password_hash("password123")
        
        new_user = User(
            email="test@example.com",
            username="testuser",
            hashed_password=hashed_password,
            full_name="Test User",
            is_active=True,
            is_verified=True,
            kyc_verified=True,
            account_balance=10000.0,
            available_balance=10000.0
        )
        
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        
        print("✅ Utilisateur de test créé avec succès!")
        print(f"   Email: {new_user.email}")
        print(f"   Username: {new_user.username}")
        print(f"   Mot de passe: password123")
        print(f"   Solde initial: {new_user.account_balance} TND")
        
        return new_user
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'utilisateur: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


def create_admin_user():
    """Crée un utilisateur admin"""
    db: Session = SessionLocal()
    
    try:
        # Vérifier si l'admin existe déjà
        existing_admin = db.query(User).filter(User.email == "admin@example.com").first()
        
        if existing_admin:
            print("✅ Utilisateur admin existe déjà:")
            print(f"   Email: {existing_admin.email}")
            print(f"   Username: {existing_admin.username}")
            return existing_admin
        
        # Créer un admin
        hashed_password = AuthService.get_password_hash("admin123")
        
        from app.models.models import UserRole
        
        admin_user = User(
            email="admin@example.com",
            username="admin",
            hashed_password=hashed_password,
            full_name="Admin User",
            is_active=True,
            is_verified=True,
            kyc_verified=True,
            role=UserRole.ADMIN,
            account_balance=100000.0,
            available_balance=100000.0
        )
        
        db.add(admin_user)
        db.commit()
        db.refresh(admin_user)
        
        print("✅ Utilisateur admin créé avec succès!")
        print(f"   Email: {admin_user.email}")
        print(f"   Username: {admin_user.username}")
        print(f"   Mot de passe: admin123")
        print(f"   Rôle: ADMIN")
        
        return admin_user
        
    except Exception as e:
        print(f"❌ Erreur lors de la création de l'admin: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("🔧 Création des utilisateurs de test")
    print("=" * 60)
    print()
    
    # Créer utilisateur de test
    create_test_user()
    print()
    
    # Créer admin
    create_admin_user()
    print()
    
    print("=" * 60)
    print("✅ Configuration terminée!")
    print("=" * 60)
    print()
    print("🔐 Identifiants de connexion:")
    print()
    print("   UTILISATEUR TEST:")
    print("   - Email: test@example.com")
    print("   - Mot de passe: password123")
    print()
    print("   ADMINISTRATEUR:")
    print("   - Email: admin@example.com")
    print("   - Mot de passe: admin123")
    print()
    print("📝 Pour vous connecter:")
    print("   1. Allez sur http://localhost:3000")
    print("   2. Utilisez les identifiants ci-dessus")
    print()
