"""
Script pour générer et mettre à jour un mot de passe avec bcrypt correctement
"""

import sqlite3
import bcrypt
import os

def update_user_password(email, plain_password):
    """
    Génère un hash bcrypt et met à jour la base de données
    """
    # Générer le hash
    password_bytes = plain_password.encode('utf-8')
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password_bytes, salt)
    hashed_str = hashed.decode('utf-8')
    
    print(f"🔐 Hash généré pour '{plain_password}':")
    print(f"   {hashed_str[:60]}...")
    
    # Mettre à jour la base de données
    db_path = "trading_platform.db"
    
    if not os.path.exists(db_path):
        print(f"❌ Base de données non trouvée: {db_path}")
        return False
    
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET hashed_password = ? WHERE email = ?",
            (hashed_str, email)
        )
        
        if cursor.rowcount == 0:
            print(f"❌ Utilisateur non trouvé: {email}")
            conn.close()
            return False
        
        conn.commit()
        
        # Vérifier
        cursor.execute(
            "SELECT username, email, account_balance, is_active FROM users WHERE email = ?",
            (email,)
        )
        user = cursor.fetchone()
        
        conn.close()
        
        if user:
            print(f"\n✅ Mot de passe mis à jour avec succès!")
            print(f"   Username: {user[0]}")
            print(f"   Email: {user[1]}")
            print(f"   Solde: {user[2]} TND")
            print(f"   Actif: {'Oui' if user[3] else 'Non'}")
            return True
        
        return False
        
    except Exception as e:
        print(f"❌ Erreur: {e}")
        return False


if __name__ == "__main__":
    print("=" * 70)
    print("🔧 Mise à jour du mot de passe avec bcrypt")
    print("=" * 70)
    print()
    
    # Changer vers le répertoire backend
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    
    # Mettre à jour le mot de passe
    success = update_user_password("test@example.com", "test123")
    
    if success:
        print()
        print("=" * 70)
        print("✅ Configuration terminée!")
        print("=" * 70)
        print()
        print("🔐 Identifiants de connexion:")
        print()
        print("   📧 Email/Username: test@example.com (ou testuser)")
        print("   🔑 Mot de passe: test123")
        print()
        print("📝 URLs:")
        print("   🌐 Frontend: http://localhost:3000")
        print("   📊 API Docs: http://localhost:8000/docs")
        print()
