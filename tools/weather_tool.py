import requests


def extract_city_from_query(user_query: str, llm_client) -> str:
    prompt = f"""
Извлеки город из запроса пользователя.

Запрос пользователя:
{user_query}

Правила:
- Верни только название города на английском языке.
- Не добавляй пояснения.
- Не добавляй кавычки.
- Не ставь точку в конце.
- Если города в запросе нет, верни UNKNOWN.

Примеры:
погода в Москве -> Moscow
погода белгород -> Belgorod
какая температура сейчас в Белгороде -> Belgorod
идёт ли дождь Санкт-Петербург -> Saint Petersburg
влажность Казань -> Kazan
какая сегодня погода -> UNKNOWN
"""

    response = llm_client.chat(prompt)

    city = response.choices[0].message.content.strip()

    if not city or city.upper() == "UNKNOWN":
        raise ValueError("Не удалось извлечь город из запроса")

    return city


def get_city_coordinates(city: str) -> dict:
    url = "https://geocoding-api.open-meteo.com/v1/search"

    params = {
        "name": city,
        "count": 1,
        "language": "en",
        "format": "json",
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    data = response.json()

    if "results" not in data or not data["results"]:
        raise ValueError(f"Город не найден: {city}")

    city_data = data["results"][0]

    return {
        "name": city_data.get("name"),
        "country": city_data.get("country"),
        "latitude": city_data.get("latitude"),
        "longitude": city_data.get("longitude"),
    }


def get_current_weather(city: str) -> dict:
    coordinates = get_city_coordinates(city)

    url = "https://api.open-meteo.com/v1/forecast"

    params = {
        "latitude": coordinates["latitude"],
        "longitude": coordinates["longitude"],
        "current": [
            "temperature_2m",
            "relative_humidity_2m",
            "apparent_temperature",
            "precipitation",
            "rain",
            "showers",
            "snowfall",
            "weather_code",
            "wind_speed_10m",
        ],
        "timezone": "auto",
    }

    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()

    weather_data = response.json()

    return {
        "city": coordinates["name"],
        "country": coordinates["country"],
        "latitude": coordinates["latitude"],
        "longitude": coordinates["longitude"],
        "current": weather_data.get("current", {}),
        "current_units": weather_data.get("current_units", {}),
    }