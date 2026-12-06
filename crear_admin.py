from app.database import SessionLocal
from app import models, auth

def recuperar_admin():
    db = SessionLocal()
    try:
        # Aquí pusimos el correo exacto que sale en tu captura
        email_admin = "admintatto@gmail.com" 
        nueva_password = "admin123" 
        
        usuario = db.query(models.Usuario).filter(models.Usuario.email == email_admin).first()
        
        if usuario:
            password_encriptada = auth.obtener_hash_password(nueva_password)
            usuario.password_hashed = password_encriptada
            db.commit()
            
            print(f"✅ ¡Contraseña actualizada con éxito!")
            print(f"📧 Email para entrar: {email_admin}")
            print(f"🔑 Nueva Password: {nueva_password}")
        else:
            print(f"❌ No se encontró el correo en la base de datos.")
            
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    recuperar_admin()