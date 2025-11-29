# Ön Muhasebe Sistemi - Docker Kurulumu

## Gereksinimler

**Sadece Docker gerekli!** Başka hiçbir şey kurmanıza gerek yok:
- Docker (ve Docker Compose)
- X11 server (Linux'ta genellikle zaten var, GUI için gerekli)

## Hızlı Başlangıç

### 1. Docker'ı kurun (eğer yoksa)

**Linux:**
```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
sudo usermod -aG docker $USER
# Çıkış yapıp tekrar giriş yapın
```

**Windows/Mac:**
[Docker Desktop](https://www.docker.com/products/docker-desktop) indirin ve kurun.

### 2. Programı çalıştırın

**Linux:**
```bash
./docker-run-with-db.sh
```
Direkt GUI açılır (X11 ile).

**Windows:**
```cmd
calistir.bat
```
(Çift tıklayın)

**Windows'ta iki seçenek:**
1. **WSL2 kullanıyorsanız:** Direkt GUI açılır (Linux'taki gibi)
2. **WSL2 yoksa:** Browser'da açılır (http://localhost:6080)

**Hepsi bu kadar!** Program otomatik olarak:
- PostgreSQL container'ını başlatır
- Uygulama container'ını başlatır
- Veritabanını kurar
- GUI'yi açar (Linux'ta direkt, Windows'ta WSL2 varsa direkt, yoksa browser'da)
- Program kapandığında container'ları durdurur

## Ne Oluyor?

1. **PostgreSQL container'ı** otomatik başlar
2. **Uygulama container'ı** otomatik başlar
3. Veritabanı otomatik kurulur
4. Program açılır

**Her şey Docker içinde!** Host'ta hiçbir şey kurulu olmasına gerek yok.

## Komutlar

```bash
# Başlat
docker-compose up

# Arka planda başlat
docker-compose up -d

# Durdur
docker-compose down

# Tüm verileri sil (dikkatli!)
docker-compose down -v

# Logları görüntüle
docker-compose logs -f
```

## Sorun Giderme

### X11 Hatası

```bash
xhost +local:docker
```

### Port Çakışması

Eğer host'ta PostgreSQL çalışıyorsa, Docker PostgreSQL farklı bir network'te çalışır, sorun olmaz.

### Veritabanı Bağlantı Hatası

PostgreSQL'in hazır olmasını bekleyin:
```bash
docker-compose logs postgres
```


## Platform Bağımsız

Bu Docker kurulumu şu platformlarda çalışır:
- ✅ **Linux:** `./docker-run-with-db.sh` (direkt GUI)
- ✅ **Windows:** `calistir.bat` (browser'da açılır - http://localhost:6080)
- ✅ **Mac:** `./docker-run-with-db.sh` (browser'da açılır - http://localhost:6080)

**Tek bir tık, her platformda çalışır!**

