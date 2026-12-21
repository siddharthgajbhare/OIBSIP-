"""Task 4 - Weather App (Advanced tier: tkinter + requests + Pillow).

Setup:
  1. pip install requests pillow
  2. Get a free key at https://openweathermap.org/api and set it:
        export OPENWEATHER_API_KEY=your_key        (Windows: set OPENWEATHER_API_KEY=your_key)
Run:  python weather_app.py          (GUI)
      python weather_app.py --cli    (Beginner command-line version)
Note: new OpenWeatherMap keys can take up to ~2 hours to activate.
"""
import io
import os
import sys
from collections import defaultdict
from datetime import datetime

import requests

API_KEY = os.environ.get("OPENWEATHER_API_KEY", "")
BASE = "https://api.openweathermap.org/data/2.5"
ICON_URL = "https://openweathermap.org/img/wn/{}@2x.png"
TIMEOUT = 8


class WeatherError(Exception):
    """Human-readable error for display to the user."""


def _query(city):
    city = (city or "").strip()
    if not city:
        raise WeatherError("Please enter a city name or ZIP code.")
    # ZIP codes: "94040" or "94040,US"; otherwise treat as a city name
    if city.replace(",", "").replace(" ", "").isdigit() or (
            "," in city and city.split(",")[0].strip().isdigit()):
        return {"zip": city.replace(" ", "")}
    return {"q": city}


def _get(endpoint, city, units="metric"):
    if not API_KEY:
        raise WeatherError("No API key. Set the OPENWEATHER_API_KEY environment variable.")
    params = {**_query(city), "appid": API_KEY, "units": units}
    try:
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=TIMEOUT)
    except requests.Timeout:
        raise WeatherError("The request timed out. Check your connection and try again.")
    except requests.ConnectionError:
        raise WeatherError("Network error. Please check your internet connection.")
    except requests.RequestException as e:
        raise WeatherError(f"Request failed: {e}")
    if r.status_code == 401:
        raise WeatherError("Invalid API key (new keys can take ~2 hours to activate).")
    if r.status_code == 404:
        raise WeatherError(f"City '{city}' was not found.")
    if r.status_code == 429:
        raise WeatherError("Too many requests - wait a minute and retry.")
    if r.status_code != 200:
        raise WeatherError(f"Weather service error (HTTP {r.status_code}).")
    try:
        return r.json()
    except ValueError:
        raise WeatherError("Received an unreadable response from the weather service.")


def c_to_f(c):
    return c * 9 / 5 + 32


def parse_current(data):
    """Pure function: raw OWM 'weather' JSON -> dict (testable without network)."""
    return {
        "city": f"{data['name']}, {data['sys'].get('country', '')}".strip(", "),
        "temp_c": data["main"]["temp"],
        "feels_c": data["main"]["feels_like"],
        "humidity": data["main"]["humidity"],
        "desc": data["weather"][0]["description"].title(),
        "icon": data["weather"][0]["icon"],
        "wind": data["wind"]["speed"],
    }


def parse_hourly(data, count=2):
    """3-hour steps from the free forecast API: 2 steps cover the next 6 hours."""
    return [{"time": datetime.fromtimestamp(i["dt"]).strftime("%H:%M"),
             "temp_c": i["main"]["temp"], "icon": i["weather"][0]["icon"],
             "desc": i["weather"][0]["main"]} for i in data["list"][:count]]


def parse_daily(data, days=5):
    by_day = defaultdict(list)
    for i in data["list"]:
        by_day[datetime.fromtimestamp(i["dt"]).strftime("%Y-%m-%d")].append(i)
    today = datetime.now().strftime("%Y-%m-%d")
    out = []
    for day in sorted(by_day):
        items = by_day[day]
        if day == today and len(by_day) > days:
            continue
        mid = items[len(items) // 2]
        out.append({"day": datetime.strptime(day, "%Y-%m-%d").strftime("%a %d"),
                    "min_c": min(i["main"]["temp_min"] for i in items),
                    "max_c": max(i["main"]["temp_max"] for i in items),
                    "icon": mid["weather"][0]["icon"], "desc": mid["weather"][0]["main"]})
    return out[:days]


def fetch_all(city):
    return (parse_current(_get("weather", city)),
            _get("forecast", city))


def detect_city_by_ip():
    try:
        r = requests.get("https://ipinfo.io/json", timeout=TIMEOUT)
        return r.json().get("city", "")
    except (requests.RequestException, ValueError):
        return ""


# ----------------------------- CLI (beginner) ------------------------------
def run_cli():
    while True:
        city = input("Enter city name or ZIP code: ")
        try:
            cur = parse_current(_get("weather", city))
            break
        except WeatherError as e:
            print("Error:", e)
            if "key" in str(e).lower():
                return
    print(f"\nWeather in {cur['city']}")
    print(f"Temperature : {cur['temp_c']:.1f} C / {c_to_f(cur['temp_c']):.1f} F")
    print(f"Humidity    : {cur['humidity']}%")
    print(f"Condition   : {cur['desc']}")
    print(f"Wind speed  : {cur['wind']} m/s")


# ----------------------------- GUI (advanced) ------------------------------
def run_gui():
    import tkinter as tk
    from tkinter import ttk
    from PIL import Image, ImageTk

    root = tk.Tk()
    root.title("Weather App")
    root.geometry("560x560")
    unit_c = tk.BooleanVar(value=True)
    state = {"cur": None, "fc": None}
    icon_cache, images = {}, []

    top = ttk.Frame(root, padding=8)
    top.pack(fill="x")
    city_var = tk.StringVar()
    entry = ttk.Entry(top, textvariable=city_var, width=26)
    entry.pack(side="left")
    error_lbl = tk.Label(root, text="", fg="#b71c1c", wraplength=520)
    error_lbl.pack()
    result = ttk.Frame(root, padding=8)
    result.pack(fill="both", expand=True)

    def temp(c):
        return f"{c:.0f}\u00b0C" if unit_c.get() else f"{c_to_f(c):.0f}\u00b0F"

    def icon(code, size=None):
        key = (code, size)
        if key not in icon_cache:
            try:
                raw = requests.get(ICON_URL.format(code), timeout=TIMEOUT).content
                img = Image.open(io.BytesIO(raw))
                if size:
                    img = img.resize((size, size))
                icon_cache[key] = ImageTk.PhotoImage(img)
            except Exception:
                icon_cache[key] = None
        return icon_cache[key]

    def render():
        for w in result.winfo_children():
            w.destroy()
        cur, fc = state["cur"], state["fc"]
        if not cur:
            return
        head = ttk.Frame(result)
        head.pack(anchor="w")
        ic = icon(cur["icon"])
        if ic:
            tk.Label(head, image=ic).pack(side="left")
        tk.Label(head, text=f"{cur['city']}\n{temp(cur['temp_c'])}  {cur['desc']}",
                 font=("Arial", 14, "bold"), justify="left").pack(side="left")
        tk.Label(result, text=f"Humidity {cur['humidity']}%   Wind {cur['wind']} m/s   "
                              f"Feels like {temp(cur['feels_c'])}").pack(anchor="w")
        ttk.Label(result, text="Next 6 hours", font=("Arial", 11, "bold")).pack(anchor="w", pady=(10, 0))
        row = ttk.Frame(result)
        row.pack(anchor="w")
        for h in parse_hourly(fc):
            cell = ttk.Frame(row, padding=6)
            cell.pack(side="left")
            tk.Label(cell, text=h["time"]).pack()
            ic = icon(h["icon"], 48)
            if ic:
                tk.Label(cell, image=ic).pack()
            tk.Label(cell, text=temp(h["temp_c"])).pack()
        ttk.Label(result, text="Next 5 days", font=("Arial", 11, "bold")).pack(anchor="w", pady=(10, 0))
        row = ttk.Frame(result)
        row.pack(anchor="w")
        for d in parse_daily(fc):
            cell = ttk.Frame(row, padding=6)
            cell.pack(side="left")
            tk.Label(cell, text=d["day"]).pack()
            ic = icon(d["icon"], 48)
            if ic:
                tk.Label(cell, image=ic).pack()
            tk.Label(cell, text=f"{temp(d['max_c'])} / {temp(d['min_c'])}", font=("Arial", 8)).pack()

    def get_weather():
        error_lbl.config(text="")
        try:
            state["cur"], state["fc"] = fetch_all(city_var.get())
        except WeatherError as e:
            error_lbl.config(text=str(e))
            return
        except (KeyError, IndexError):
            error_lbl.config(text="Unexpected data received from the weather service.")
            return
        render()

    def auto_detect():
        city = detect_city_by_ip()
        if city:
            city_var.set(city)
            get_weather()
        else:
            error_lbl.config(text="Could not detect your location automatically.")

    ttk.Button(top, text="Get Weather", command=get_weather).pack(side="left", padx=4)
    ttk.Button(top, text="Use my location", command=auto_detect).pack(side="left")
    ttk.Checkbutton(top, text="Celsius", variable=unit_c, command=render).pack(side="left", padx=8)
    entry.bind("<Return>", lambda e: get_weather())
    root.mainloop()


if __name__ == "__main__":
    run_cli() if "--cli" in sys.argv else run_gui()
