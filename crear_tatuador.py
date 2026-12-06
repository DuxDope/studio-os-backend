import uuid
from app import auth, models
from app.database import SessionLocal


def crear_tatuador():
  db = SessionLocal()
  try:
    email_tatuador = "tattoszoldyck@studio.local"
    existente = (
        db.query(models.Usuario)
        .filter(models.Usuario.email == email_tatuador)
        .first()
    )

    if existente:
      existente.nombre = "TattosZoldyck"
      existente.activo = True
      # Si tu modelo tiene campo de rol, ajústalo aquí también:
      # existente.rol = "tatuador"
      db.commit()
      print(f"ℹ️ Ya existía el usuario; actualizado a: {existente.nombre}")
      return

    tatuador = models.Usuario(
        id=str(uuid.uuid4()),
        email=email_tatuador,
        nombre="TattosZoldyck",
        password_hashed=auth.obtener_hash_password("tatuador123"),
        activo=True,
        # Descomenta y ajusta según tu modelo si usa rol/tipo:
        # rol="tatuador",
    )
    db.add(tatuador)
    db.commit()
    print(f"✅ Tatuador creado: {tatuador.nombre} ({tatuador.email})")
  except Exception as e:
    print(f"❌ Error al crear tatuador: {e}")
  finally:
    db.close()


if __name__ == "__main__":
  crear_tatuador()