# IoT Karbon İzleme Backend API

FastAPI tabanlı IoT karbon emisyon izleme sistemi backend'i. ESP8266 cihazlardan gelen verileri Firebase Realtime Database'de saklar ve React frontend'e API sağlar.

## 🚀 Özellikler

- **Real-time Data Collection**: ESP8266 cihazlardan HTTP POST ile veri alma
- **Firebase Integration**: Firebase Realtime Database ile veri saklama
- **RESTful API**: FastAPI ile modern REST API
- **Time-based Analytics**: Dakikalık, saatlik, günlük, haftalık, aylık, yıllık özetler
- **Anomaly Detection**: Güç tüketimi anomali tespiti
- **Health Check**: Render.com için health check endpoint

## 📋 Gereksinimler

- Python 3.8+
- Firebase Realtime Database hesabı
- Firebase Admin SDK credentials

## 🛠️ Kurulum

### Local Development

1. **Repository'yi klonlayın:**
```bash
git clone <repository-url>
cd iot-backend
```

2. **Virtual environment oluşturun:**
```bash
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

3. **Bağımlılıkları yükleyin:**
```bash
pip install -r requirements.txt
```

4. **Firebase credentials ayarlayın:**
   - `firebase_key.json` dosyasını proje kök dizinine yerleştirin
   - Veya environment variables kullanın (production için)

5. **Uygulamayı çalıştırın:**
```bash
uvicorn main:app --reload
```

API `http://localhost:8000` adresinde çalışacaktır.

## 🌐 Render.com Deployment

### 1. Render Dashboard'a Giriş

1. [Render.com](https://render.com) hesabınıza giriş yapın
2. "New +" butonuna tıklayın
3. "Web Service" seçin

### 2. Repository Bağlantısı

- GitHub repository'nizi bağlayın
- Branch: `main` (veya kullandığınız branch)

### 3. Build Ayarları

- **Environment**: Python 3
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 4. Environment Variables

Render dashboard'da aşağıdaki environment variables'ları ekleyin:

#### Zorunlu Variables:

```
FIREBASE_CREDENTIALS
```
Firebase service account JSON'unun tamamını string olarak yapıştırın. Örnek:
```json
{"type":"service_account","project_id":"...","private_key":"...","client_email":"..."}
```

```
FIREBASE_DATABASE_URL
```
Firebase Realtime Database URL'iniz. Örnek:
```
https://your-project-default-rtdb.europe-west1.firebasedatabase.app/
```

#### Opsiyonel Variables:

```
CORS_ORIGINS
```
Frontend domain'leri (virgülle ayrılmış). Varsayılan: `*`
```
https://your-frontend.vercel.app,https://your-frontend.netlify.app
```

### 5. Health Check

Render otomatik olarak `/health` endpoint'ini kullanarak servisin çalışıp çalışmadığını kontrol eder. Bu endpoint Render'ın sleep'e girmesini engeller.

### 6. Deploy

"Create Web Service" butonuna tıklayın. İlk deploy birkaç dakika sürebilir.

## 📡 API Endpoints

### Health Check
- `GET /health` - Servis durumu kontrolü

### Measurements
- `POST /api/measurements` - Yeni ölçüm kaydet (ESP8266'dan)
- `GET /api/latest` - Son ölçümü getir

### Summary
- `GET /api/summary/last24h` - Son 24 saat özeti
- `GET /api/summary/minute` - Dakikalık özet (son 1 saat)
- `GET /api/summary/hourly` - Saatlik özet
- `GET /api/summary/daily` - Günlük özet
- `GET /api/summary/weekly` - Haftalık özet
- `GET /api/summary/monthly` - Aylık özet
- `GET /api/summary/yearly` - Yıllık özet

### Analytics
- `GET /api/carbon-breakdown` - Karbon emisyon dağılımı
- `GET /api/anomaly` - Anomali kontrolü

### Configuration
- `GET /api/config` - Konfigürasyon getir
- `POST /api/config` - Konfigürasyon güncelle
- `GET /api/config/init` - İlk kurulum (test için)

## 🔧 Environment Variables

### Local Development
- `FIREBASE_KEY_PATH`: Firebase key dosyası yolu (varsayılan: `firebase_key.json`)

### Production (Render.com)
- `FIREBASE_CREDENTIALS`: Firebase service account JSON string
- `FIREBASE_DATABASE_URL`: Firebase Realtime Database URL
- `CORS_ORIGINS`: CORS izin verilen origin'ler (virgülle ayrılmış)

## 📝 ESP8266 Entegrasyonu

ESP8266 cihazınızdan veri göndermek için:

```cpp
// Örnek ESP8266 kodu
HTTPClient http;
http.begin("https://your-render-app.onrender.com/api/measurements");
http.addHeader("Content-Type", "application/json");

String json = "{\"temperature\":22.5,\"humidity\":45.0,\"power\":150.0,\"carbon\":0.05}";
int httpResponseCode = http.POST(json);
http.end();
```

## 🐛 Sorun Giderme

### Firebase Bağlantı Hatası
- `FIREBASE_CREDENTIALS` ve `FIREBASE_DATABASE_URL` environment variables'larının doğru ayarlandığından emin olun
- JSON string'in geçerli olduğunu kontrol edin
- Firebase service account'unun doğru izinlere sahip olduğunu kontrol edin

### Render Sleep Sorunu
- `/health` endpoint'inin çalıştığından emin olun
- Render dashboard'da "Health Check Path" olarak `/health` ayarlandığından emin olun

## 📄 Lisans

Bu proje eğitim amaçlıdır.

## 👤 İletişim

Sorularınız için issue açabilirsiniz.

