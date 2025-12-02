#!/bin/bash
# iniciar_demo.sh - Script "Todo en Uno" para despertar la Demo

# --- CONFIGURACIÓN ---
# Tu token de Ngrok (Lo incluimos aquí para que el script sea autosuficiente)
NGROK_TOKEN="36E6jbchQXxkoCpqB4sHViEWv3t_qP1wMYwSnMpDhhTtsr5a"
NGROK_DOMAIN="unrotary-intergilt-barbar.ngrok-free.dev"
PORT=8090

echo "=================================================="
echo "🚀 INICIANDO PROTOCOLO DE DEMO"
echo "=================================================="

# 0. VERIFICACIÓN E INSTALACIÓN DE NGROK (NUEVO BLOQUE)
# Si el comando 'ngrok' no existe (porque el Studio se reseteó), lo instalamos.
if ! command -v ngrok &> /dev/null; then
    echo "⚠️  Ngrok no encontrado. Instalando automáticamente..."
    # Descargar llave GPG y agregar repo
    curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
    echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
    # Actualizar e instalar
    sudo apt update && sudo apt install -y ngrok
    echo "✅ Ngrok instalado correctamente."
else
    echo "✅ Ngrok ya está instalado."
fi

# 1. CONFIGURACIÓN DE NGROK
# Esto asegura que el token esté puesto, incluso si es un Studio nuevo o se borró la config.
echo "🔑 Verificando credenciales de Ngrok..."
ngrok config add-authtoken $NGROK_TOKEN

# 2. LIMPIEZA
# Matamos procesos viejos para evitar errores de "Address already in use"
echo "🧹 Limpiando túneles y procesos anteriores..."
pkill -f ngrok || true

# 3. ARRANCAR DOCKER
echo "🐳 Levantando contenedores (con rebuild)..."
# Usamos -d para que no bloquee la terminal y --build para asegurar que tome cambios recientes
docker compose up -d --build

echo "⏳ Esperando a que la API esté 100% operativa..."
echo "   (Esto puede tardar unos segundos mientras carga los modelos de IA...)"

# 4. ESPERA INTELIGENTE (HEALTH CHECK)
# Intentamos conectar al endpoint /docs cada 5 segundos.
# No avanzamos hasta que responda con éxito (HTTP 200).
count=0
until curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/docs | grep -q "200"; do
  # Barra de progreso visual simple
  echo -ne "   ... Cargando [$count s]\r"
  sleep 5
  count=$((count+5))
  
  # Timeout de seguridad (si tarda más de 3 minutos, avisa)
  if [ $count -gt 180 ]; then
      echo ""
      echo "⚠️  ALERTA: La API está tardando demasiado. Revisa los logs con: docker compose logs -f"
      exit 1
  fi
done

echo ""
echo "✅ ¡API detectada EN LÍNEA!"
echo "=================================================="

# 5. LEVANTAR TÚNEL FINAL
echo "🔗 Abriendo túnel fijo al mundo..."
echo "👉 TU LINK: https://$NGROK_DOMAIN/docs"
echo "=================================================="

# Ejecutamos ngrok en primer plano para mantener el script corriendo
ngrok http $PORT --domain=$NGROK_DOMAIN