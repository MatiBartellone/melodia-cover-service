#!/usr/bin/env python3
"""
Script para subir los modelos de voz a Cloudflare R2.
Este script sube todos los archivos .pth, .index y metadata.json de cada modelo.
"""

import os
import sys
from pathlib import Path
import boto3
from botocore.config import Config
from dotenv import load_dotenv
from tqdm import tqdm

# Cargar variables de entorno
load_dotenv()

# Configuración de R2
R2_ACCOUNT_ID = os.getenv("R2_ACCOUNT_ID")
R2_ACCESS_KEY_ID = os.getenv("R2_ACCESS_KEY_ID")
R2_SECRET_ACCESS_KEY = os.getenv("R2_SECRET_ACCESS_KEY")
R2_BUCKET = os.getenv("R2_BUCKET", "melodia-tracks")
R2_ENDPOINT = os.getenv("R2_ENDPOINT")

# Validar configuración
if not all([R2_ACCOUNT_ID, R2_ACCESS_KEY_ID, R2_SECRET_ACCESS_KEY, R2_ENDPOINT]):
    print("❌ Error: Faltan variables de entorno de R2")
    print("Asegúrate de tener configurado en .env:")
    print("  - R2_ACCOUNT_ID")
    print("  - R2_ACCESS_KEY_ID")
    print("  - R2_SECRET_ACCESS_KEY")
    print("  - R2_ENDPOINT")
    sys.exit(1)

# Configurar cliente S3 para R2
s3_client = boto3.client(
    "s3",
    endpoint_url=R2_ENDPOINT,
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY,
    config=Config(signature_version="s3v4"),
    region_name="auto"
)

def get_file_size_mb(file_path: Path) -> float:
    """Obtiene el tamaño del archivo en MB."""
    return file_path.stat().st_size / (1024 * 1024)

def upload_file_with_progress(file_path: Path, s3_key: str):
    """Sube un archivo a R2 con barra de progreso."""
    file_size = file_path.stat().st_size
    
    # Configurar callback para progreso
    with tqdm(total=file_size, unit='B', unit_scale=True, desc=file_path.name) as pbar:
        def callback(bytes_transferred):
            pbar.update(bytes_transferred)
        
        s3_client.upload_file(
            str(file_path),
            R2_BUCKET,
            s3_key,
            Callback=callback
        )

def upload_models():
    """Sube todos los modelos de voz a R2."""
    models_dir = Path("app/models")
    
    if not models_dir.exists():
        print(f"❌ Error: No se encontró el directorio {models_dir}")
        sys.exit(1)
    
    # Obtener todos los directorios de modelos (excluir cover_model.py)
    model_dirs = [d for d in models_dir.iterdir() if d.is_dir()]
    
    if not model_dirs:
        print("❌ No se encontraron modelos para subir")
        sys.exit(1)
    
    print(f"🎤 Encontrados {len(model_dirs)} modelos de voz")
    print(f"📦 Bucket destino: {R2_BUCKET}")
    print()
    
    total_size = 0
    uploaded_files = []
    
    for model_dir in sorted(model_dirs):
        model_name = model_dir.name
        print(f"\n📁 Procesando modelo: {model_name}")
        print("-" * 60)
        
        # Buscar archivos del modelo
        model_files = list(model_dir.glob("*"))
        
        if not model_files:
            print(f"  ⚠️  No se encontraron archivos en {model_dir}")
            continue
        
        for file_path in sorted(model_files):
            if file_path.is_file():
                # Construir la key de S3: models/{model_name}/{filename}
                s3_key = f"models/{model_name}/{file_path.name}"
                file_size_mb = get_file_size_mb(file_path)
                
                print(f"  📤 Subiendo: {file_path.name} ({file_size_mb:.2f} MB)")
                
                try:
                    upload_file_with_progress(file_path, s3_key)
                    print(f"  ✅ Subido exitosamente: {s3_key}")
                    total_size += file_size_mb
                    uploaded_files.append(s3_key)
                except Exception as e:
                    print(f"  ❌ Error al subir {file_path.name}: {e}")
                    continue
    
    print("\n" + "=" * 60)
    print(f"✅ Proceso completado!")
    print(f"📊 Total de archivos subidos: {len(uploaded_files)}")
    print(f"💾 Tamaño total: {total_size:.2f} MB")
    print("\n📋 Archivos subidos:")
    for file_key in uploaded_files:
        print(f"  - {file_key}")
    print("\n🔗 Los modelos están disponibles en R2 bajo el prefijo: models/")

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 Upload de Modelos de Voz a Cloudflare R2")
    print("=" * 60)
    
    try:
        upload_models()
    except KeyboardInterrupt:
        print("\n\n⚠️  Proceso interrumpido por el usuario")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Error inesperado: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
