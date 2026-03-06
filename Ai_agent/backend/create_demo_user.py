"""
Script pour créer un utilisateur de démonstration
"""
import sys
sys.path.insert(0, '.')

from app.config.database import SessionLocal
from app.services.auth_service import AuthService
from app.models.schemas import UserCreate
from app.models.models import User

def create_demo_user():
    db = SessionLocal()
    
    try:
        # Vérifier si l'utilisateur existe déjà
        existing_user = db.query(User).filter(User.username == "demo").first()
        
        if existing_user:
            print("⚠️  L'utilisateur 'demo' existe déjà")
            print(f"   Email: {existing_user.email}")
            print(f"   Nom: {existing_user.full_name}")
            
            # Mettre à jour le mot de passe
            existing_user.hashed_password = AuthService.get_password_hash("demo123")
            db.commit()
            print("✅ Mot de passe mis à jour!")
        else:
            # Créer un nouvel utilisateur
            user_data = UserCreate(
                username="demo",
                email="demo@trading.com",
                password="demo123",
                full_name="Utilisateur Demo"
            )
            
            user = AuthService.create_user(db, user_data)
            print("✅ Utilisateur de démonstration créé avec succès!")
            print(f"   Username: {user.username}")
            print(f"   Email: {user.email}")
            print(f"   Nom: {user.full_name}")
        
        print("\n📝 Informations de connexion:")
        print("   Username: demo")
        print("   Password: demo123")
        print("\n🚀 Vous pouvez maintenant vous connecter avec ces identifiants!")
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    create_demo_user()
