# Melodia Cover Service - Deployment Summary

## 🚀 Service Status

**Implementation**: ✅ Complete (except audio processing AI)
**API Endpoints**: ✅ 4 endpoints functional
**Database**: ✅ Models and migrations ready
**External Services**: ✅ Auth, Catalog, Playback integration
**Storage**: ✅ Cloudflare R2 configured

---

## 📋 Pre-Deployment Checklist

### 1. Environment Variables

Create `.env` file with real values:

```bash
# Database
DATABASE_URL=postgresql://user:password@host:5432/melodia_cover

# Service
PORT=8090
JWT_SECRET_KEY=<your-real-secret>
JWT_ALGORITHM=HS256

# Traefik
TRAEFIK_URL=http://traefik:8080

# Auth Service
AUTH_SERVICE_USERNAME=cover_artist@melodia.com
AUTH_SERVICE_PASSWORD=<real-password>

# Catalog
CATALOG_ARTIST_ID=<real-artist-uuid>

# Cloudflare R2
R2_ACCOUNT_ID=<your-account-id>
R2_ACCESS_KEY_ID=<your-access-key>
R2_SECRET_ACCESS_KEY=<your-secret-key>
R2_BUCKET=melodia-covers
R2_ENDPOINT=https://<account>.r2.cloudflarestorage.com
R2_PUBLIC_URL=https://covers.melodia.com

# Voice Models
VOICE_MODELS_PATH=/app/models
ENABLE_GPU=false

# Processing
MAX_CONCURRENT_JOBS=2
TEMP_AUDIO_PATH=/tmp/covers
```

### 2. Database Setup

```bash
# Create database
createdb melodia_cover

# Tables will be created automatically on first run via init_db()
```

### 3. Voice Models (Optional - for Fase 3)

Download RVC models and place in `models/` directory:
- `peppa_pig.pth`
- `freddy_mercury.pth`
- `homero_simpson.pth`
- `hubert_base.pt` (base model)

See `VOICE_MODELS_GUIDE.md` for download instructions.

---

## 🐳 Docker Deployment

### Build Image

```bash
docker build -t melodia-cover-service .
```

### Run Container

```bash
docker run -d \
  --name cover \
  --env-file .env \
  -p 8090:8090 \
  --network melodia-net \
  melodia-cover-service
```

### With Docker Compose

```bash
docker compose up -d
```

---

## 🧪 Testing the Service

### 1. Check Health

```bash
curl http://localhost:8090/api/v1/voices
```

Expected: List of 3 voices

### 2. Create a Cover

```bash
# Get auth token first
TOKEN=$(curl -X POST http://localhost:8080/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"password"}' \
  | jq -r '.token')

# Create cover
curl -X POST http://localhost:8090/api/v1/covers \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer $TOKEN" \
  -d '{
    "song_id": "507f1f77bcf86cd799439011",
    "voice_model": "peppa_pig"
  }'
```

Expected: `{"id": "...", "status": "pending", "message": "La canción se publicará en unos minutos"}`

### 3. Check Cover Status

```bash
curl http://localhost:8090/api/v1/covers/<cover-id> \
  -H "Authorization: Bearer $TOKEN"
```

### 4. List Covers

```bash
curl "http://localhost:8090/api/v1/covers?page=1&limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

---

## ☁️ Google Cloud Run Deployment

### 1. Build for Cloud Run

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/melodia-cover-service
```

### 2. Deploy

```bash
gcloud run deploy melodia-cover-service \
  --image gcr.io/PROJECT_ID/melodia-cover-service \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "$(cat .env | grep -v '^#' | xargs)" \
  --memory 2Gi \
  --cpu 2 \
  --timeout 300s \
  --concurrency 10
```

### 3. For GPU Support (Fase 3)

When implementing audio processing:

```bash
gcloud run deploy melodia-cover-service \
  --image gcr.io/PROJECT_ID/melodia-cover-service \
  --platform managed \
  --region us-central1 \
  --gpu 1 \
  --gpu-type nvidia-tesla-t4 \
  --memory 8Gi \
  --cpu 4
```

---

## 🔧 Traefik Configuration

Add to `melodia-router-service/dynamic.yml`:

```yaml
http:
  routers:
    cover:
      middlewares:
        - cloud-run-retry
        - strip-api-prefix
      rule: "PathPrefix(`/cover`)"
      service: cover-service
      entryPoints:
        - web

  services:
    cover-service:
      loadBalancer:
        servers:
          - url: "{{env `COVER_SERVICE_URL`}}"
        passHostHeader: false
```

Add to `melodia-router-service/docker-compose.yml`:

```yaml
environment:
  - COVER_SERVICE_URL=${COVER_SERVICE_URL}
```

---

## 📊 Monitoring

### Logs

```bash
# Docker
docker logs cover -f

# Cloud Run
gcloud run logs read melodia-cover-service --limit 50
```

### Metrics to Monitor

- Cover creation rate
- Processing success/failure rate
- Average processing time
- R2 upload success rate
- Catalog publication success rate

---

## ⚠️ Known Limitations

1. **Audio Processing**: Currently uses placeholder (original audio)
   - Needs Demucs for separation
   - Needs RVC for voice conversion
   - Needs audio mixing implementation

2. **No Queue System**: Uses asyncio tasks
   - Consider Celery + Redis for production
   - Better for handling failures and retries

3. **No Progress Tracking**: User can't see processing progress
   - Consider WebSockets or polling endpoint

---

## 🎯 Next Steps for Production

1. **Implement Fase 3** - Audio processing with AI
2. **Add Queue System** - Celery + Redis
3. **Add Progress Tracking** - WebSocket or polling
4. **Add Monitoring** - Prometheus metrics
5. **Add Rate Limiting** - Prevent abuse
6. **Add Caching** - Redis for frequently accessed covers
7. **Add Tests** - Unit and integration tests
8. **Add CI/CD** - GitHub Actions

---

## 📞 Support

For issues or questions, check:
- Implementation plan: `implementation_plan.md`
- Voice models guide: `VOICE_MODELS_GUIDE.md`
- Task checklist: `task.md`
