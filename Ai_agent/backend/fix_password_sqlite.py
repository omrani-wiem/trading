"""
Script simple pour mettre à jour directement le mot de passe dans SQLite
Utilise un hash bcrypt pré-généré pour éviter les problèmes de compatibilité
"""

import sqlite3
import os

# Hash bcrypt pour le mot de passe "test123"
# Généré avec: bcrypt.hashpw(b"test123", bcrypt.gensalt())
HASH_TEST123 = "$2b$12$LQv3c1yqGf.Pf5mFvL3OAeu1C6k2K2J2D7x5vK4z8hJyLs1Gf9W7G"

# Hash pour "password"
HASH_PASSWORD = "$2b$12$EixZaYVK1fsbw1ZfbX3OXe.I1F6UJm6Rz5tF8Rr5K5Ts9p1gGe9gC"

def update_password(email, new_hash, password_name):
    """
    Met à jour le mot de passe d'un utilisateur directement dans SQLite
    """
    db_path = "trading_platform.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Base de données non trouvée: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Mettre à jour le hash du mot de passe
        cursor.execute(
            "UPDATE users SET hashed_password = ? WHERE email = ?",
            (new_hash, email)
        )
        
        if cursor.rowcount == 0:
            print(f"❌ Aucun utilisateur trouvé avec l'email: {email}")
            return False
        
        conn.commit()
        print(f"✅ Mot de passe mis à jour: {email} → '{password_name}'")
        
        # Vérifier
        cursor.execute("SELECT username, email, is_active FROM users WHERE email = ?", (email,))
        user = cursor.fetchone()
        if user:
            print(f"   Username: {user[0]}")
            print(f"   Email: {user[1]}")
            print(f"   Active: {user[2]}")
        
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    print("=" * 60)
    print("🔧 Mise à jour des mots de passe (SQLite direct)")
    print("=" * 60)
    print()
    
    # Changer le répertoire vers le dossier backend
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Mettre à jour l'utilisateur test
    update_password("test@example.com", HASH_TEST123, "test123")
    
    print()
    print("=" * 60)
    print("✅ Configuration terminée!")
    print("=" * 60)
    print()
    print("🔐 Identifiants de connexion:")
    print()
    print("   Email/Username: test@example.com (ou testuser)")
    print("   Mot de passe: test123")
    print()
    print("📝 Pour se connecter:")
    print("   1. Frontend: http://localhost:3000")
    print("   2. API Docs: http://localhost:8000/docs")
    print()
