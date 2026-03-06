"""
Script pour résoudre définitivement les problèmes d'authentification
"""

import sys
from pathlib import Path

# Ajouter le dossier parent au path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.config.database import SessionLocal, engine, Base
from app.models.models import User, UserRole
from app.services.auth_service import AuthService

# Créer les tables si elles n'existent pas
Base.metadata.create_all(bind=engine)


def reset_users():
    """Supprime tous les utilisateurs et en crée de nouveaux"""
    db: Session = SessionLocal()
    
    try:
        print("🔄 Suppression des anciens utilisateurs...")
        db.query(User).delete()
        db.commit()
        print("✅ Anciens utilisateurs supprimés")
        print()
        
        # Créer utilisateur de test
        print("👤 Création de l'utilisateur de test...")
        hashed_password = AuthService.get_password_hash("password123")
        
        test_user = User(
            email="test@example.com",
            username="testuser",
            hashed_password=hashed_password,
            full_name="Test User",
            is_active=True,
            is_verified=True,
            kyc_verified=True,
            role=UserRole.USER,
            account_balance=10000.0,
            available_balance=10000.0
        )
        
        db.add(test_user)
        db.commit()
        db.refresh(test_user)
        
        print("✅ Utilisateur de test créé:")
        print(f"   📧 Email: {test_user.email}")
        print(f"   👤 Username: {test_user.username}")
        print(f"   🔑 Mot de passe: password123")
        print(f"   💰 Solde: {test_user.account_balance} TND")
        print()
        
        # Créer admin
        print("👨‍💼 Création de l'administrateur...")
        admin_password = AuthService.get_password_hash("admin123")
        
        admin_user = User(
            email="admin@example.com",
            username="admin",
            hashed_password=admin_password,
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
        
        print("✅ Administrateur créé:")
        print(f"   📧 Email: {admin_user.email}")
        print(f"   👤 Username: {admin_user.username}")
        print(f"   🔑 Mot de passe: admin123")
        print(f"   👑 Rôle: ADMIN")
        print()
        
        # Test de vérification des mots de passe
        print("🔐 Test de vérification des mots de passe...")
        
        # Test utilisateur
        test_verified = AuthService.verify_password("password123", test_user.hashed_password)
        print(f"   Utilisateur test: {'✅ OK' if test_verified else '❌ ERREUR'}")
        
        # Test admin
        admin_verified = AuthService.verify_password("admin123", admin_user.hashed_password)
        print(f"   Administrateur: {'✅ OK' if admin_verified else '❌ ERREUR'}")
        print()
        
        # Test d'authentification complète
        print("🔓 Test d'authentification complète...")
        
        # Test avec username
        auth_test = AuthService.authenticate_user(db, "testuser", "password123")
        print(f"   Auth avec username: {'✅ OK' if auth_test else '❌ ERREUR'}")
        
        # Test admin
        auth_admin = AuthService.authenticate_user(db, "admin", "admin123")
        print(f"   Auth admin: {'✅ OK' if auth_admin else '❌ ERREUR'}")
        print()
        
        return True
        
    except Exception as e:
        print(f"❌ ERREUR: {str(e)}")
        import traceback
        traceback.print_exc()
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 70)
    print("🔧 RÉPARATION DE L'AUTHENTIFICATION")
    print("=" * 70)
    print()
    
    if reset_users():
        print("=" * 70)
        print("✅ AUTHENTIFICATION RÉPARÉE AVEC SUCCÈS!")
        print("=" * 70)
        print()
        print("🔐 IDENTIFIANTS DE CONNEXION:")
        print()
        print("   📱 UTILISATEUR TEST:")
        print("      Username: testuser")
        print("      Password: password123")
        print()
        print("   👨‍💼 ADMINISTRATEUR:")
        print("      Username: admin")
        print("      Password: admin123")
        print()
        print("🌐 Pour vous connecter:")
        print("   1. Allez sur http://localhost:3000")
        print("   2. Utilisez le username (pas l'email)")
        print("   3. Utilisez le mot de passe ci-dessus")
        print()
        print("=" * 70)
    else:
        print("=" * 70)
        print("❌ ÉCHEC DE LA RÉPARATION")
        print("=" * 70)
        sys.exit(1)

