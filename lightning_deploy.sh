#!/bin/bash
# lightning_deploy.sh - Script de despliegue automático con GPU + Ngrok + Logs

# --- TUS CREDENCIALES ---
NGROK_TOKEN="36E6jbchQXxkoCpqB4sHViEWv3t_qP1wMYwSnMpDhhTtsr5a"
NGROK_DOMAIN="unrotary-intergilt-barbar.ngrok-free.dev"
PORT=8090

# Función para limpiar procesos al salir (Ctrl+C)
cleanup() {
    echo ""
    echo "🛑 Deteniendo demo..."
    pkill -f ngrok
    exit
}
trap cleanup SIGINT

echo "=================================================="
echo "⚡ INICIANDO DESPLIEGUE EN LIGHTNING AI"
echo "=================================================="

# 1. VERIFICACIÓN DE NGROK
if ! command -v ngrok &> /dev/null; then
    echo "⚠️  Ngrok no encontrado. Instalando..."
    curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
    echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
    sudo apt update && sudo apt install -y ngrok
fi

# 2. CONFIGURACIÓN
echo "🔑 Configurando Ngrok..."
ngrok config add-authtoken $NGROK_TOKEN
pkill -f ngrok || true

# 3. LEVANTAR DOCKER (Recreando contenedores para asegurar GPU)
echo "🐳 Reconstruyendo contenedores (para asegurar drivers NVIDIA)..."
# Bajamos cualquier contenedor previo para evitar conflictos
docker compose down 2>/dev/null
# Levantamos forzando recreación
docker compose up -d --build --force-recreate

echo "⏳ Esperando a que la API responda (Health Check)..."

# 4. ESPERA INTELIGENTE
count=0
until curl -s -o /dev/null -w "%{http_code}" http://localhost:$PORT/docs | grep -q "200"; do
  echo -ne "   ... Cargando [$count s]\r"
  sleep 5
  count=$((count+5))
  if [ $count -gt 300 ]; then # 5 minutos de timeout por si carga modelos pesados
      echo "⚠️  Timeout: La API tarda demasiado. Revisa los logs."
      exit 1
  fi
done

echo ""
echo "✅ ¡API EN LÍNEA!"

# 5. LEVANTAR TÚNEL FINAL (En background)
echo "🔗 Conectando al mundo..."
# El '&' al final manda a ngrok al fondo para que no bloquee la terminal
nohup ngrok http $PORT --domain=$NGROK_DOMAIN > /dev/null 2>&1 &
sleep 2

echo "=================================================="
echo "👉 TU LINK PÚBLICO: https://$NGROK_DOMAIN/docs"
echo "=================================================="
echo "📺 MOSTRANDO LOGS EN VIVO (Busca 'device: cuda')"
echo "   (Presiona Ctrl+C para salir y detener todo)"
echo "=================================================="

# 6. MOSTRAR LOGS (Esto se queda en pantalla)
docker compose logs -f