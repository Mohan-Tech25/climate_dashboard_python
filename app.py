from flask import Flask, render_template, jsonify
import requests
from datetime import datetime

app = Flask(__name__)

# Cities for analysis
LOCATIONS = [
    {"name": "New York", "lat": 40.7128, "lon": -74.0060},
    {"name": "London", "lat": 51.5074, "lon": -0.1278},
    {"name": "Tokyo", "lat": 35.6762, "lon": 139.6503},
    {"name": "Sydney", "lat": -33.8688, "lon": 151.2093},
    {"name": "Dubai", "lat": 25.2048, "lon": 55.2708}
]


def get_live_climate_data():
    """Fetch live data from Open-Meteo API for each city."""
    weather_data = []

    for loc in LOCATIONS:
        url = (
            f"https://api.open-meteo.com/v1/forecast?"
            f"latitude={loc['lat']}&longitude={loc['lon']}"
            "&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
            "precipitation,wind_speed_10m"
        )
        try:
            res = requests.get(url, timeout=10)
            res.raise_for_status()
            data = res.json()
            current = data.get("current", {})
            weather_data.append({
                "location": loc["name"],
                "temperature": current.get("temperature_2m", 0),
                "feelsLike": current.get("apparent_temperature", 0),
                "humidity": current.get("relative_humidity_2m", 0),
                "windSpeed": current.get("wind_speed_10m", 0),
                "precipitation": current.get("precipitation", 0),
                "timestamp": current.get("time", "")
            })
        except Exception as e:
            print(f"Error fetching {loc['name']}: {e}")

    # Calculate global averages
    if weather_data:
        temps = [x["temperature"] for x in weather_data]
        avg_temp = round(sum(temps) / len(temps), 2)
        co2_ppm = 421.5  # Simulated constant
        return {
            "timestamp": datetime.utcnow().isoformat(),
            "locations": weather_data,
            "globalAverages": {
                "temperature": avg_temp,
                "maxTemperature": max(temps),
                "minTemperature": min(temps)
            },
            "co2": {"current": co2_ppm, "trend": "+2.5 ppm/year"}
        }
    else:
        return {"error": "No data fetched"}


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/api/live')
def live_data():
    data = get_live_climate_data()
    return jsonify(data)


if __name__ == '__main__':
    app.run(debug=True)
