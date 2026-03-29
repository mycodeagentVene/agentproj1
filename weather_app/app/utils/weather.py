import requests
from typing import Dict, Optional, Tuple


# Mapping from Open-Meteo weather codes to Weather Icons CSS classes
WEATHER_CODE_MAPPING = {
    0: 'wi-day-sunny',           # Clear sky
    1: 'wi-day-sunny',           # Mainly clear
    2: 'wi-day-cloudy',          # Partly cloudy
    3: 'wi-cloudy',              # Overcast
    45: 'wi-fog',                # Foggy
    48: 'wi-fog',                # Depositing rime fog
    
    51: 'wi-day-sprinkle',       # Light drizzle
    53: 'wi-day-rain',           # Moderate drizzle
    55: 'wi-rain',               # Dense drizzle
    
    61: 'wi-day-rain',           # Slight rain
    63: 'wi-rain',               # Moderate rain
    65: 'wi-rain',               # Heavy rain
    
    71: 'wi-snow',               # Slight snow
    73: 'wi-snow',               # Moderate snow
    75: 'wi-snow',               # Heavy snow
    77: 'wi-snow',               # Snow grains
    
    80: 'wi-showers',            # Light rain showers
    81: 'wi-showers',            # Moderate rain showers
    82: 'wi-thunderstorm',       # Violent rain showers
    
    85: 'wi-snow',               # Slight snow showers
    86: 'wi-snow',               # Heavy snow showers
    
    80: 'wi-showers',            # Rain showers
    81: 'wi-showers',            # Rain showers
    82: 'wi-thunderstorm',       # Rain showers
    
    95: 'wi-thunderstorm',       # Thunderstorm
    96: 'wi-thunderstorm',       # Thunderstorm with slight hail
    99: 'wi-thunderstorm',       # Thunderstorm with heavy hail
}


def celsius_to_fahrenheit(celsius: float) -> float:
    """Convert Celsius to Fahrenheit"""
    return celsius * 9 / 5 + 32


def fetch_coordinates(city: str) -> Optional[Tuple[float, float, str, str]]:
    """
    Geocode a city name to coordinates (latitude, longitude).
    Returns tuple of (latitude, longitude, city_name, country_code) or None if not found.
    """
    try:
        url = "https://geocoding-api.open-meteo.com/v1/search"
        params = {
            'name': city.strip(),
            'count': 1,
            'language': 'en',
            'format': 'json'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        
        if not data.get('results'):
            return None
        
        result = data['results'][0]
        latitude = result['latitude']
        longitude = result['longitude']
        city_name = result['name']
        country_code = result.get('country_code', 'N/A')
        
        return latitude, longitude, city_name, country_code
        
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.RequestException:
        return None
    except (KeyError, IndexError):
        return None


def fetch_weather(latitude: float, longitude: float) -> Optional[Dict]:
    """
    Fetch current weather for given coordinates from Open-Meteo.
    Returns dict with weather data or None if error occurs.
    """
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': latitude,
            'longitude': longitude,
            'current': [
                'weather_code',
                'temperature_2m',
                'apparent_temperature',
                'uv_index',
            ],
            'temperature_unit': 'celsius',
            'timezone': 'auto'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        current = data.get('current', {})
        
        weather_code = current.get('weather_code', 0)
        temp_c = current.get('temperature_2m', 0)
        feels_like_c = current.get('apparent_temperature', 0)
        uv_index = current.get('uv_index', 0)
        
        return {
            'temp_c': temp_c,
            'temp_f': round(celsius_to_fahrenheit(temp_c), 1),
            'feels_like_c': feels_like_c,
            'feels_like_f': round(celsius_to_fahrenheit(feels_like_c), 1),
            'weather_code': weather_code,
            'weather_description': get_weather_description(weather_code),
            'icon_class': WEATHER_CODE_MAPPING.get(weather_code, 'wi-na'),
            'uv_index': round(uv_index, 1),
        }
        
    except requests.exceptions.Timeout:
        return None
    except requests.exceptions.RequestException:
        return None
    except (KeyError, TypeError):
        return None


def get_weather_description(code: int) -> str:
    """Get human-readable description for weather code"""
    descriptions = {
        0: 'Clear',
        1: 'Mainly Clear',
        2: 'Partly Cloudy',
        3: 'Overcast',
        45: 'Foggy',
        48: 'Foggy',
        51: 'Light Drizzle',
        53: 'Moderate Drizzle',
        55: 'Heavy Drizzle',
        61: 'Rainy',
        63: 'Rainy',
        65: 'Heavy Rain',
        71: 'Snowy',
        73: 'Snowy',
        75: 'Heavy Snow',
        77: 'Snow',
        80: 'Showers',
        81: 'Showers',
        82: 'Heavy Showers',
        85: 'Snow Showers',
        86: 'Snow Showers',
        95: 'Thunderstorm',
        96: 'Thunderstorm with Hail',
        99: 'Thunderstorm with Heavy Hail',
    }
    return descriptions.get(code, 'Unknown')


def get_weather_for_city(city: str) -> Dict:
    """
    Main function: Get weather data for a city.
    Returns dict with weather data or error message.
    """
    if not city or len(city.strip()) < 2:
        return {'error': 'City name must be at least 2 characters'}
    
    # Geocode the city
    coords = fetch_coordinates(city)
    if not coords:
        return {'error': f'City "{city}" not found. Please try another city.'}
    
    latitude, longitude, city_name, country_code = coords
    
    # Fetch weather
    weather = fetch_weather(latitude, longitude)
    if not weather:
        return {'error': 'Unable to fetch weather data. Please try again.'}
    
    return {
        'city': city_name,
        'country_code': country_code,
        **weather
    }
