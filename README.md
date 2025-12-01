# 🎵 Melodia Cover Service

Microservicio de IA para crear covers de canciones con diferentes voces usando RVC (Retrieval-based Voice Conversion).

## ✨ Características

- 🎤 **5 Voces Disponibles:** Freddy Mercury, Michael Jackson, Gustavo Cerati, Homero Simpson, Peppa Pig
- 🎼 **Separación de Audio:** Extrae vocals e instrumental usando Demucs
- 🔄 **Conversión de Voz:** Transforma vocals usando modelos RVC entrenados
- 🎚️ **Mezclado Automático:** Combina vocals convertidos con instrumental
- ☁️ **Almacenamiento en R2:** Modelos y audio procesado en Cloudflare R2
- 🚀 **Procesamiento Asíncrono:** Background tasks para no bloquear requests
- 📊 **Logging Detallado:** Seguimiento completo del pipeline de procesamiento

## 🎤 Modelos de Voz

| Voz | Idioma | Estilo | Tamaño |
|-----|--------|--------|--------|
| Freddy Mercury | English | Rock/Opera | 235 MB |
| Michael Jackson | English | Pop/R&B | 424 MB |
| Gustavo Cerati | Español LA | Rock Alternativo | 122 MB |
| Homero Simpson | Español LA | Cómico | 85 MB |
| Peppa Pig | Español LA | Infantil | - (usa Freddy) |

## 🚀 Quick Start

### Prerequisitos

- Docker y Docker Compose
- Credenciales de Cloudflare R2 (para modelos)
- Acceso a `melodia-catalog-service` y `melodia-auth-service`

### 1. Clonar el repositorio

```bash
git clone <repo-url>
cd melodia-cover-service
```

### 2. Configurar variables de entorno

```bash
cp .env.example .env
```

Editar `.env` con tus configuraciones:

```bash
# Database
COVER_DATABASE_USER=postgres
COVER_DATABASE_PASSWORD=postgres
COVER_DATABASE_HOST=localhost
COVER_DATABASE_PORT=5432
COVER_DATABASE_NAME=melodia_cover

# Cloudflare R2 (REQUERIDO para modelos)
R2_ACCOUNT_ID=your_account_id
R2_ACCESS_KEY_ID=your_access_key
R2_SECRET_ACCESS_KEY=your_secret_key
R2_BUCKET=melodia-tracks
R2_ENDPOINT=https://<account_id>.r2.cloudflarestorage.com
R2_PUBLIC_URL=https://<pub_domain>.r2.dev

# Otros servicios
ROUTER_URL=http://traefik:8080
AUTH_SERVICE_USERNAME=admin@melodia.com
AUTH_SERVICE_PASSWORD=admin
CATALOG_ARTIST_ID=artist_id_here
```

### 3. Iniciar el servicio

```bash
docker-compose up -d
```

**Nota:** Al iniciar por primera vez, el contenedor descargará automáticamente los modelos de voz desde R2 (~866 MB). Esto puede tardar varios minutos.

### 4. Verificar que está funcionando

```bash
# Verificar logs
docker-compose logs -f cover

# Deberías ver:
# 📦 Initializing voice models...
# 📥 Downloading model: freddie_mercury
# ✅ All models ready!
# 🚀 Starting FastAPI server...
```

```bash
# Probar endpoint de salud
curl http://localhost:8090/health

# Listar voces disponibles
curl http://localhost:8090/api/v1/covers/voices
```

## 📖 Uso

### Crear un Cover

```bash
POST /api/v1/covers
Content-Type: application/json

{
  "song_id": "67485b9e8888c47152e1ee2f",
  "voice_model": "freddy_mercury"
}
```

**Respuesta:**
```json
{
  "cover_id": "pending",
  "generated_song_id": "pending",
  "message": "El cover se está creando en segundo plano. Estará listo en unos minutos.",
  "is_new": true
}
```

### Listar Voces Disponibles

```bash
GET /api/v1/covers/voices
```

**Respuesta:**
```json
[
  {
    "id": "freddy_mercury",
    "name": "Freddy Mercury",
    "language": "english",
    "description": "Voz del legendario cantante de Queen"
  },
  ...
]
```

## 🔄 Pipeline de Procesamiento

```
1. 📥 Descarga audio original desde catalog-service
2. 🎼 Separa audio en vocals + instrumental (Demucs)
3. 🎤 Convierte vocals usando modelo RVC
4. 🎚️ Mezcla vocals convertidos con instrumental
5. 📦 Convierte a MP3 (192kbps)
6. ☁️ Sube a Cloudflare R2
7. 📝 Publica en catalog-service
8. ✅ Guarda registro en base de datos
```

**Tiempo estimado:** 60-120 segundos (CPU) / 30 segundos (GPU)

## 🛠️ Desarrollo Local

### Sin Docker

```bash
# Crear entorno virtual
python -m venv venv
source venv/bin/activate  # Linux/Mac
# o
venv\Scripts\activate  # Windows

# Instalar dependencias
pip install -r requirements.txt

# Descargar modelos manualmente
python init_models.py

# Iniciar servidor
uvicorn app.main:app --reload --port 8090
```

### Tests

```bash
pytest
pytest --cov=app tests/
```

## 📁 Estructura del Proyecto

```
melodia-cover-service/
├── app/
│   ├── api/v1/          # Routers de API
│   ├── controllers/     # Controladores
│   ├── core/            # Configuración de voces
│   ├── errors/          # Excepciones personalizadas
│   ├── models/          # Modelos de base de datos
│   ├── repositories/    # Acceso a datos
│   ├── schemas/         # Schemas Pydantic
│   ├── services/        # Lógica de negocio
│   │   └── audio/       # Servicios de audio
│   │       ├── separator.py      # Separación con Demucs
│   │       ├── voice_converter.py # Conversión RVC
│   │       └── mixer.py          # Mezclado
│   ├── utils/           # Utilidades
│   └── main.py          # Aplicación FastAPI
├── tests/               # Tests
├── init_models.py       # Script de descarga de modelos
├── entrypoint.sh        # Script de inicio
├── Dockerfile           # Imagen Docker
├── compose.yml          # Docker Compose
└── requirements.txt     # Dependencias Python
```

## 🔧 Configuración Avanzada

### Parámetros de Conversión por Voz

Cada modelo tiene parámetros RVC personalizados en `app/core/voices.py`:

```python
"freddy_mercury": {
    "conversion_params": {
        "pitch_shift": 0,        # Cambio de tono
        "index_rate": 0.8,       # Fidelidad al modelo
        "filter_radius": 3,      # Suavizado de pitch
        "rms_mix_rate": 0.3,     # Mezcla de volumen
        "protect": 0.35          # Protección de consonantes
    }
}
```

Ver documentación completa de parámetros en el código.

### Variables de Entorno Opcionales

```bash
# Procesamiento
TEMP_AUDIO_PATH=/tmp/covers

# Logging
LOG_LEVEL=INFO

# Puerto
PORT=8090
```

## 🐛 Troubleshooting

### Los modelos no se descargan

**Problema:** El contenedor inicia pero no descarga modelos.

**Solución:**
1. Verificar credenciales de R2 en `.env`
2. Verificar logs: `docker-compose logs cover`
3. Descargar manualmente: `docker-compose exec cover python init_models.py`

### Error: "Model not found"

**Problema:** El modelo no existe localmente.

**Solución:**
```bash
# Verificar modelos descargados
docker-compose exec cover ls -la /app/models/

# Descargar modelos faltantes
docker-compose exec cover python init_models.py
```

### Audio de mala calidad

**Problema:** El cover suena mal o con artefactos.

**Solución:**
1. Ajustar parámetros de conversión en `app/core/voices.py`
2. Verificar calidad del audio original
3. Ver logs para identificar errores en el procesamiento

### Procesamiento muy lento

**Problema:** Los covers tardan mucho en procesarse.

**Solución:**
1. Usar GPU: Configurar Docker con soporte NVIDIA
2. Reducir calidad de audio (bitrate más bajo)
3. Optimizar parámetros de Demucs

## 📚 Documentación Adicional

- **Arquitectura:** Ver `app/services/cover_service.py`
- **Modelos RVC:** Ver `app/core/voices.py`
- **API Docs:** http://localhost:8090/docs (Swagger)

## 🤝 Contribuir

1. Fork el proyecto
2. Crear branch de feature (`git checkout -b feature/nueva-voz`)
3. Commit cambios (`git commit -am 'Agregar nueva voz'`)
4. Push al branch (`git push origin feature/nueva-voz`)
5. Crear Pull Request

## 📄 Licencia

Este proyecto es parte del sistema Melodia.
