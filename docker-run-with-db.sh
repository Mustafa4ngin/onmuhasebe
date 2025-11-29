#!/bin/bash
# Docker Compose ile PostgreSQL + Uygulama çalıştırma scripti

# X11 izinlerini ayarla
xhost +local:docker 2>/dev/null || true

# Eski container'ları temizle
echo "Eski container'lar temizleniyor..."
docker-compose down >/dev/null 2>&1 || true

# Docker Compose ile başlat
echo "PostgreSQL ve uygulama başlatılıyor..."
echo "Program kapandığında container'lar otomatik olarak durdurulacak."
echo "Çıkmak için Ctrl+C tuşlarına basın."
echo ""

# Ctrl+C yakalandığında container'ları temizle
cleanup() {
    echo ""
    echo "Container'lar durduruluyor..."
    docker-compose down 2>/dev/null
    exit 0
}
trap cleanup INT TERM

# Docker Compose ile başlat (arka planda)
docker-compose up --build -d

# App container'ının başlamasını bekle
echo "Container'lar başlatılıyor..."
sleep 3

# Logları göster (arka planda, non-blocking)
docker-compose logs -f --tail=50 &
LOGS_PID=$!

# App container'ını izle, durduğunda tüm compose'u durdur
while true; do
    # App container'ının durumunu kontrol et
    CONTAINER_STATUS=$(docker inspect -f '{{.State.Status}}' onmuhasebe_app 2>/dev/null || echo "notfound")
    
    if [ "$CONTAINER_STATUS" = "exited" ] || [ "$CONTAINER_STATUS" = "notfound" ]; then
        # Container durdu, logları durdur ve tüm compose'u durdur
        kill $LOGS_PID 2>/dev/null
        pkill -f "docker-compose logs" 2>/dev/null
        sleep 1
        echo ""
        echo "Program kapandı. Container'lar durduruluyor..."
        docker-compose down 2>/dev/null
        exit 0
    fi
    
    # Her 1 saniyede bir kontrol et
    sleep 1
done

