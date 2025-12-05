# Bitácora del Desarrollo - Melodia Cover Service

## 📖 La Travesía de Crear un Servicio de Voice Covers con IA

---

## 🎯 Objetivo del Proyecto

Desarrollar un servicio que permita crear covers musicales utilizando modelos de voz de artistas famosos mediante RVC (Retrieval-based Voice Conversion), separación de stems con Demucs, y procesamiento de audio con librerías especializadas.

---

## 🚀 Fase 1: Los Inicios Prometedores

### Primeros Pasos (Todo iba bien... por ahora)

- **Modelos de voz**: Descargados fácilmente desde Hugging Face
  - Michael Jackson
  - Freddy Mercury
  - Gustavo Cerati
  - The Weeknd
  
- **Testing incremental y exitoso**:
  1. ✅ **Paso 1**: Publicar la canción original completa → ✅ Funcionó
  2. ✅ **Paso 2**: Extraer y publicar solo el acapella → ✅ Funcionó
  3. ✅ **Paso 3**: Separar stems (Demucs) y volver a juntar → ✅ Funcionó
  
**Estado**: Todo marchaba sobre ruedas. El pipeline básico de separación y mezcla funcionaba perfectamente.

---

## 💥 Fase 2: El Infierno de las Dependencias

### La Pesadilla de RVC

Cuando intentamos agregar los **modelos de conversión de voz (RVC)**, comenzó el caos:

#### El Efecto Cascada
```
RVC necesita:
  ├─ torch==2.3.1
  │   └─ numpy<1.25
  │       └─ fairseq necesita numpy>=1.21,<1.24
  │           └─ hydra-core
  │               └─ omegaconf
  │                   └─ CONFLICTO con dataclasses de Python 3.12
  └─ faiss-gpu
      └─ CUDA 11.8 específico
          └─ Incompatible con torch instalado
```

**Problemas encontrados**:
- 🔴 RVC requiere versiones específicas de librerías
- 🔴 Esas librerías requieren versiones específicas de OTRAS librerías
- 🔴 Efecto cascada de dependencias incompatibles
- 🔴 `hydra-core` con bugs en Python 3.11/3.12 y dataclasses
- 🔴 `numpy` con restricciones conflictivas entre librerías
- 🔴 `fairseq` casi imposible de instalar correctamente

**Resultado**: Días enteros resolviendo conflictos de dependencias, solo para encontrar nuevos conflictos.

---

## 🎮 Fase 3: La Búsqueda de GPU

### Plan Original: Google Cloud Run con GPU

**Objetivo**: Deployar en GCR aprovechando los $300 USD de créditos gratuitos.

**Problema descubierto**: 
```
❌ GCR NO permite usar GPU sin billing account verificado
❌ Restricción por seguridad anti-fraude (criptomonedas)
❌ Imposible levantar una instancia con GPU
```

**Estado**: Plan A descartado. Sin GPU local disponible para testing.

---

## 🔬 Fase 4: Google Colab - La Solución Temporal

### Intentando trabajar en Colab

**Setup**:
```python
# En Google Colab
!git clone https://github.com/Melodia-ID2/melodia-cover-service
!cd melodia-cover-service && docker-compose up
```

**Ventajas**:
- ✅ GPU gratuita (Tesla T4)
- ✅ Funciona como una VM temporal
- ✅ No requiere billing account

**Problemas encontrados**:
- 🔴 Entorno de Colab tiene conflictos masivos con dependencias de RVC
- 🔴 Bibliotecas preinstaladas incompatibles
- 🔴 No podíamos instalar las versiones exactas que necesitábamos
- 🔴 Cada reinicio requería reinstalar TODO
- 🔴 Timeout de sesión frecuentes

**Resultado**: Demasiado inestable y lento para desarrollo serio.

---

## ⚡ Fase 5: Lightning AI - El Héroe Inesperado

### Descubrimiento de Lightning AI

**Por qué fue un game-changer**:

#### 1. CPU Súper Potente (Debugging rápido)
```bash
# Contenedor levanta en ~10 segundos
# vs. 5+ minutos en local
```
- ✅ CPU AMD EPYC muy rápida
- ✅ Instalación de dependencias ultra rápida
- ✅ Ciclo de debugging: segundos en vez de minutos
- ✅ Pudimos resolver conflictos de dependencias 10x más rápido

#### 2. GPU para Testing (Producción)
- ✅ NVIDIA A10 / Tesla T4
- ✅ **Conversión de covers en ~2 minutos** (vs. 30+ min en CPU)
- ✅ Testing real del pipeline completo
- ✅ 15 horas de uso gratuito al mes

**Cómo lo usamos**:
1. **Desarrollo**: CPU rápida para arreglar bugs de dependencias
2. **Testing**: GPU para probar conversiones de voz reales
3. **Iteración**: Ciclo ultra rápido de desarrollo → test → fix

---

## 🚀 Fase 6: Script de Deploy en Lightning AI

### Automatización con ngrok

Creamos `lightning_deploy.sh` que:

```bash
#!/bin/bash
# 1. Levanta el contenedor Docker rápidamente
# 2. Expone el servicio vía ngrok con dominio gratuito
# 3. Deploy listo en ~2 minutos
```

**Ventajas**:
- ✅ Deploy manual pero ultra rápido
- ✅ GPU disponible para conversiones rápidas (2 min/cover)
- ✅ Dominio público gratuito vía ngrok
- ✅ Perfecto para demos y testing

**Limitaciones**:
- ⏰ 15 horas/mes de uso (actualmente solo usamos ~1 hora)
- 🔄 Requiere levantar manualmente

---

## 🌩️ Fase 7: De Vuelta a Google Cloud Run

### El Problema del Startup Timeout

**Intento de deploy directo**:
```bash
gcloud run deploy melodia-cover-service --memory 4Gi --cpu 2
```

**Error**:
```
❌ Container failed to start within allocated timeout
❌ El contenedor tarda 10-15 minutos en inicializar modelos
❌ GCR timeout default: 4 minutos
```

### Estrategia de Deploy Gradual

**Solución implementada**: Deploy en 2 fases

#### Fase 1: Deploy "Mini" (sin modelos)
```yaml
# entrypoint.sh - versión inicial
# python3 init_models.py  ← COMENTADO
exec uvicorn app.main:app --host 0.0.0.0 --port 8080
```

**Resultado**: Servicio arranca en ~30 segundos ✅

#### Fase 2: Configurar Startup Probe
```yaml
# Desde Google Cloud Console
Startup Probe:
  Type: TCP
  Port: 8080
  Timeout: 240 seconds
  Period: 60 seconds
  Failure threshold: 20
  # Total: 20 × 60 = 1200s = 20 minutos
```

#### Fase 3: Deploy "Completo" (con modelos)
```yaml
# entrypoint.sh - versión final
python3 init_models.py  # ← HABILITADO
exec uvicorn app.main:app --host 0.0.0.0 --port 8080
```

**Resultado**: 
- ✅ Servicio deployado exitosamente
- ⏰ Primer startup: ~15 minutos (descarga modelos)
- ⚡ Startups subsecuentes: ~30 segundos (modelos ya descargados)

---

## 🧪 Fase 8: El Dilema del Testing

### Intentando Implementar Tests Automatizados

**Motivación inicial**: Como buenos desarrolladores, queríamos tests automatizados para CI/CD.

#### El Approach: Mocking de Conversión

**Idea**:
```python
# Mockear las partes pesadas que requieren GPU
@mock.patch('app.services.audio.voice_converter.VoiceConverter.convert')
@mock.patch('app.services.audio.separator.Separator.separate_stems')
def test_create_cover(mock_separate, mock_convert):
    # Test de la lógica de negocio sin GPU
    pass
```

**Problemas encontrados**:

#### 1. Las Mismas Dependencias Problemáticas
```
❌ pytest necesita importar los módulos
❌ Los módulos importan torch, fairseq, hydra-core
❌ hydra-core tiene bugs con Python 3.11 y dataclasses
❌ Mismo infierno de dependencias que en desarrollo
```

#### 2. GitHub Actions sin GPU
```yaml
# CI/CD workflow
- name: Run tests
  run: pytest
  # ❌ Falla al importar módulos que necesitan CUDA
  # ❌ No hay GPU en runners de GitHub Actions
  # ❌ Instalar todas las dependencias tarda 10+ minutos
```

#### 3. Tests Frágiles y de Bajo Valor

**Análisis de cobertura potencial**:
```
✅ Testeable con mocks:
  - Validación de requests (schemas)        ~10%
  - Lógica de negocio (base de datos)       ~15%
  - API endpoints (sin procesamiento)       ~10%

❌ NO testeable sin GPU/modelos reales:
  - Separación de stems con Demucs          ~20%
  - Conversión de voz con RVC                ~25%
  - Mezcla de audio (calidad)                ~10%
  - Pipeline completo end-to-end             ~10%
```

**Cobertura total alcanzable con mocks: ~35-40%**

#### 4. Costo vs. Beneficio

**Costos**:
- ⏰ Días de trabajo resolviendo conflictos de dependencias para tests
- 🐛 Tests frágiles que rompen con cada cambio de librería
- 🔄 Mantenimiento continuo de mocks complejos
- 💸 No valida la funcionalidad REAL (conversión de voz)

**Beneficios**:
- ✅ ~35% de cobertura de código
- ✅ Validación básica de endpoints
- ❌ NO valida que el audio suene bien
- ❌ NO valida que RVC funcione correctamente
- ❌ NO detecta problemas reales de producción

### La Decisión Final

#### Contexto Importante
```
📌 Este servicio es ADICIONAL a la consigna del proyecto
📌 No es un requisito obligatorio
📌 Ya tenemos testing manual exhaustivo en Lightning AI
📌 El valor real está en la funcionalidad, no en la cobertura de tests
```

#### Decisión Tomada: No Implementar Tests Automatizados

**Razones**:

1. **Relación costo-beneficio negativa**
   - Demasiado esfuerzo para cobertura < 50%
   - Los tests no validan la funcionalidad crítica (audio)

2. **Dependencias inmanejables**
   - Mismo problema que nos consumió semanas
   - Alto riesgo de romper CI/CD frecuentemente

3. **Testing manual es más efectivo**
   - Testing real en Lightning AI con GPU
   - Validación auditiva de calidad de covers
   - Detección de problemas reales

4. **Servicio adicional a la consigna**
   - No es core del proyecto principal
   - Recursos limitados mejor invertidos en funcionalidad

#### Estrategia de Testing Alternativa

**Lo que SÍ hacemos**:

```bash
# 1. Testing manual exhaustivo en Lightning AI
./lightning_deploy.sh
# → Crear covers con cada modelo
# → Validar calidad auditiva
# → Verificar todos los endpoints

# 2. Monitoring en producción
# → New Relic APM
# → Logs detallados
# → Métricas de requests/errores

# 3. Deployment incremental
# → Deploy en GCR primero (CPU)
# → Validar que arranque
# → Deploy con modelos
# → Testing en Lightning AI antes de liberar
```

**Resultado**: 
- ✅ Mayor confianza en funcionalidad real
- ✅ Menos tiempo perdido en mocks complejos
- ✅ Testing enfocado en lo que importa: ¿suena bien el cover?

---

## 🏗️ Arquitectura Final: Deployment Dual

### Estrategia de Dos Frentes

#### 🌐 Google Cloud Run (Disponibilidad 24/7)
```
Características:
├─ Disponibilidad: 24/7
├─ CPU: 2 vCPUs
├─ RAM: 4 GB
├─ Procesamiento: CPU (lento)
├─ Tiempo de conversión: ~15 minutos por cover
└─ Costo: Cubierto por créditos gratuitos
```

**Uso recomendado**: 
- Consultas de modelos disponibles
- Covers no urgentes
- Acceso siempre disponible

#### ⚡ Lightning AI (Performance Máximo)
```
Características:
├─ Disponibilidad: Manual (on-demand)
├─ GPU: NVIDIA A10 / Tesla T4  
├─ RAM: 16 GB
├─ Procesamiento: GPU (RÁPIDO)
├─ Tiempo de conversión: ~2 minutos por cover
├─ Límite: 15 horas/mes (1 hora usada hasta ahora)
└─ Deploy: Script + ngrok
```

**Uso recomendado**:
- Demos en vivo
- Testing de nuevos modelos
- Procesamiento batch rápido
- Cuando el tiempo importa

---

## 📊 Lecciones Aprendidas

### 1. Dependencias en ML/Audio son un Infierno
- Las librerías de ML (torch, fairseq, RVC) tienen dependencias frágiles
- Efecto cascada: cambiar una versión rompe 5 librerías más
- Documentar versiones exactas es CRÍTICO

### 2. GPU as a Service > GPU Local
- No tener GPU local no es bloqueante
- Servicios cloud (Lightning AI) son más flexibles
- Ciclos de desarrollo más rápidos en la nube

### 3. Deploy Gradual Salva Vidas
- No intentar deploy "todo de una"
- Primero: versión mínima funcionando
- Después: agregar features pesadas incrementalmente

### 4. Múltiples Opciones de Deploy = Flexibilidad
- GCR: Confiabilidad y disponibilidad
- Lightning AI: Performance cuando se necesita
- Mejor de ambos mundos

### 5. Documentar la Travesía
- Los problemas que enfrentamos ayudarán al siguiente desarrollador
- Los workarounds son valiosos
- La bitácora es tan importante como el código

---

## 🎯 Estado Actual del Proyecto

### ✅ Funcionalidades Completadas

- [x] Separación de stems con Demucs
- [x] Conversión de voz con RVC (4 modelos)
- [x] Mezcla de audio automatizada
- [x] API REST con FastAPI
- [x] Integración con Supabase (covers DB)
- [x] Integración con Cloudflare R2 (storage)
- [x] Deploy en GCR (CPU 24/7)
- [x] Deploy en Lightning AI (GPU on-demand)
- [x] Monitoring con New Relic
- [x] CI/CD con GitHub Actions

### 📈 Métricas de Rendimiento

| Métrica | GCR (CPU) | Lightning AI (GPU) |
|---------|-----------|-------------------|
| Tiempo de conversión | ~15 min | ~2 min |
| Costo por cover | Gratis* | Gratis** |
| Disponibilidad | 24/7 | Manual |
| Concurrencia | 1 | 1 |
| Startup time | ~30s | ~10s |

\* Cubierto por créditos gratuitos de GCP  
\** Dentro del límite de 15h/mes



## 📝 Conclusión

Lo que empezó como un proyecto "simple" de covers con IA se convirtió en una odisea de 
dependencias, GPUs esquivas, y soluciones creativas. 

