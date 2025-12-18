from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from datetime import datetime, timedelta
from collections import defaultdict
import time
import firebase_admin

from firebase import get_db

# ================= APP =================
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],   # geliştirme için serbest
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

db = get_db()

# ================= MODELS =================
class Measurement(BaseModel):
    temperature: float
    humidity: float
    power: float
    carbon: float


class ConfigUpdate(BaseModel):
    latitude: float
    longitude: float
    grid_voltage: float


# ================= CONFIG =================
# ⚠️ Kolay test için GET yaptık
@app.get("/api/config/init")
def init_config():
    """İlk kurulum – 1 kere çağrılır"""
    db.child("config").set({
        "latitude": 40.7420,
        "longitude": 30.3320,
        "grid_voltage": 220
    })
    return {"status": "config initialized"}


@app.get("/api/config")
def get_config():
    try:
        cfg = db.child("config").get()
        return cfg if cfg else {}
    except (firebase_admin.exceptions.UnavailableError, Exception) as e:
        return {}


@app.post("/api/config")
def update_config(cfg: ConfigUpdate):
    try:
        db.child("config").update(cfg.dict())
        return {"status": "updated"}
    except (firebase_admin.exceptions.UnavailableError, Exception) as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Firebase bağlantı hatası. Lütfen daha sonra tekrar deneyin."
        )


# ================= MEASUREMENTS =================
@app.post("/api/measurements")
def receive_data(data: Measurement):
    timestamp = int(time.time())
    db.child("measurements").child(str(timestamp)).set(data.dict())
    return {"status": "ok"}


@app.get("/api/latest")
def latest_measurement():
    data = db.child("measurements").get()
    if not data:
        return {}

    latest_key = max(data.keys(), key=int)
    return data[latest_key]


# ================= SUMMARY =================
@app.get("/api/summary/last24h")
def last_24_hours():
    now = int(time.time())
    last_24h = now - 24 * 3600

    data = db.child("measurements").get()
    if not data:
        return {}

    filtered = [v for k, v in data.items() if int(k) >= last_24h]
    if not filtered:
        return {}

    return {
        "avg_temperature": round(sum(v["temperature"] for v in filtered) / len(filtered), 2),
        "avg_humidity": round(sum(v["humidity"] for v in filtered) / len(filtered), 2),
        "avg_power": round(sum(v["power"] for v in filtered) / len(filtered), 2),
        "total_carbon": round(sum(v["carbon"] for v in filtered), 6)
    }


@app.get("/api/summary/minute")
def minute_summary():
    """Son 1 saat içindeki dakikalık özet"""
    data = db.child("measurements").get()
    if not data:
        return []

    now = int(time.time())
    last_hour = now - 3600

    minute_data = defaultdict(list)

    for ts, values in data.items():
        ts_int = int(ts)
        if ts_int >= last_hour:
            minute_key = datetime.fromtimestamp(ts_int).strftime("%Y-%m-%d %H:%M")
            minute_data[minute_key].append(values)

    result = []
    for minute, entries in minute_data.items():
        result.append({
            "time": minute,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


@app.get("/api/summary/hourly")
def hourly_summary():
    data = db.child("measurements").get()
    if not data:
        return []

    hourly = defaultdict(list)

    for ts, values in data.items():
        hour_key = datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d %H:00")
        hourly[hour_key].append(values)

    result = []
    for hour, entries in hourly.items():
        result.append({
            "time": hour,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


@app.get("/api/summary/daily")
def daily_summary():
    data = db.child("measurements").get()
    if not data:
        return []

    daily = defaultdict(list)

    for ts, values in data.items():
        day_key = datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d")
        daily[day_key].append(values)

    result = []
    for day, entries in daily.items():
        result.append({
            "time": day,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


@app.get("/api/summary/weekly")
def weekly_summary():
    data = db.child("measurements").get()
    if not data:
        return []

    weekly = defaultdict(list)

    for ts, values in data.items():
        dt = datetime.fromtimestamp(int(ts))
        # Haftanın başlangıcı (Pazartesi)
        week_start = dt - timedelta(days=dt.weekday())
        week_key = week_start.strftime("%Y-%m-%d")
        weekly[week_key].append(values)

    result = []
    for week, entries in weekly.items():
        result.append({
            "time": week,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


@app.get("/api/summary/monthly")
def monthly_summary():
    data = db.child("measurements").get()
    if not data:
        return []

    monthly = defaultdict(list)

    for ts, values in data.items():
        month_key = datetime.fromtimestamp(int(ts)).strftime("%Y-%m")
        monthly[month_key].append(values)

    result = []
    for month, entries in monthly.items():
        result.append({
            "time": month,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


@app.get("/api/summary/yearly")
def yearly_summary():
    data = db.child("measurements").get()
    if not data:
        return []

    yearly = defaultdict(list)

    for ts, values in data.items():
        year_key = datetime.fromtimestamp(int(ts)).strftime("%Y")
        yearly[year_key].append(values)

    result = []
    for year, entries in yearly.items():
        result.append({
            "time": year,
            "avg_temperature": round(sum(e["temperature"] for e in entries) / len(entries), 2),
            "avg_humidity": round(sum(e["humidity"] for e in entries) / len(entries), 2),
            "avg_power": round(sum(e["power"] for e in entries) / len(entries), 2),
            "total_carbon": round(sum(e["carbon"] for e in entries), 6)
        })

    return sorted(result, key=lambda x: x["time"])


# ================= ANALYTICS =================
@app.get("/api/carbon-breakdown")
def carbon_breakdown():
    data = db.child("measurements").get()
    if not data:
        return {"electricity_pct": 0, "temperature_pct": 0}

    values = list(data.values())[-10:]

    base = sum(v["power"] for v in values)
    temp_effect = sum(abs(v["temperature"] - 20) for v in values)
    total = base + temp_effect

    if total == 0:
        return {"electricity_pct": 0, "temperature_pct": 0}

    return {
        "electricity_pct": round((base / total) * 100, 1),
        "temperature_pct": round((temp_effect / total) * 100, 1)
    }


@app.get("/api/anomaly")
def anomaly_check():
    data = db.child("measurements").get()
    if not data or len(data) < 5:
        return {"anomaly": False}

    values = list(data.values())
    current = values[-1]["power"]
    avg = sum(v["power"] for v in values[:-1]) / (len(values) - 1)

    if current > avg * 1.5:
        return {
            "anomaly": True,
            "reason": "Power spike detected",
            "current": current,
            "baseline": round(avg, 2)
        }

    return {"anomaly": False}
