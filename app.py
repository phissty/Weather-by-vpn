from flask import Flask, render_template, jsonify
import requests

app = Flask(__name__)

API_KEY = "48c548ae450b4453f27eb9db9af3b11c"

def get_location_by_ip():
    try:
        r = requests.get("http://ip-api.com/json/", timeout=5)
        data = r.json()
        return {
            "city": data.get("city", "Kyiv"),
            "country": data.get("country", "Ukraine"),
            "country_code": data.get("countryCode", "UA"),
            "lat": data.get("lat", 50.27),
            "lon": data.get("lon", 30.31)
        }
    except:
        return {"city": "Kyiv", "country": "Ukraine", "country_code": "UA", "lat": 50.27, "lon": 30.31}
    

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/weather")
def weather():
    location = get_location_by_ip()
    lat = location["lat"]
    lon = location["lon"]

    current = requests.get(
        f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ru"
    ).json()

    forecast = requests.get(
        f"https://api.openweathermap.org/data/2.5/forecast?lat={lat}&lon={lon}&appid={API_KEY}&units=metric&lang=ru"
    ).json()

    days = []
    seen = set()
    
    for item in forecast.get("list", []):
        date = item["dt_txt"].split(" ")[0]
        if date not in seen and "12:00:00" in item["dt_txt"]:
            seen.add(date)
            days.append({
                "date": date,
                "temp": round(item["main"]["temp"]),
                "icon": item["weather"][0]["icon"],
                "description": item["weather"][0]["description"]
            })
        if len(days) >= 5:
            break
    
    return jsonify({
        "location": location,
        "current": {
            "temp": round(current["main"]["temp"]),
            "feels_like": round(current["main"]["feels_like"]),
            "humidity": current["main"]["humidity"],
            "pressure": current["main"]["pressure"],
            "wind": current["wind"]["speed"],
            "description": current["weather"][0]["description"],
            "icon": current["weather"][0]["icon"]
        },
        "forecast": days
    })
    

if __name__ == "__main__":
    app.run(debug=True)