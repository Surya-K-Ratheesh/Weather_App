"""
Weather API Service Module
Handles all interactions with the OpenWeatherMap API
"""
import requests
from typing import Dict, Optional, Tuple
import json


class WeatherAPI:
    """Service class for fetching weather data from OpenWeatherMap API"""
    
    def __init__(self, api_key: str):
        """
        Initialize the Weather API service
        
        Args:
            api_key: OpenWeatherMap API key
        """
        self.api_key = api_key
        self.base_url = "https://api.openweathermap.org/data/2.5"
        self.geocoding_url = "https://api.openweathermap.org/geo/1.0"
        
    def get_location_suggestions(self, location: str, limit: int = 10, country_code: str = None) -> list:
        """
        Get multiple location suggestions for autocomplete
        
        Args:
            location: Partial location name
            limit: Maximum number of suggestions to return
            country_code: Optional country code filter (e.g., "IN" for India)
            
        Returns:
            List of dictionaries with location info (name, country, state, lat, lon)
        """
        try:
            url = f"{self.geocoding_url}/direct"
            params = {
                "q": location,
                "limit": limit,
                "appid": self.api_key
            }
            
            # Add country code filter if provided
            if country_code:
                params["q"] = f"{location},{country_code}"
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if not isinstance(data, list):
                print(f"Geocoding API returned unexpected type: {type(data)} - {str(data)[:200]}")
                return []
            
            suggestions = []
            for item in data:
                name = item.get("name", "")
                country = item.get("country", "")
                state = item.get("state", "")
                
                # Filter for India if country_code is IN, or include all if not specified
                if country_code and country != country_code:
                    continue
                
                # Format display name
                if state:
                    display_name = f"{name}, {state}, {country}"
                else:
                    display_name = f"{name}, {country}"
                
                suggestions.append({
                    "display": display_name,
                    "name": name,
                    "country": country,
                    "state": state,
                    "lat": item.get("lat"),
                    "lon": item.get("lon")
                })
            
            return suggestions
        except requests.exceptions.HTTPError as e:
            if e.response is not None and getattr(e.response, 'status_code', None) == 401:
                print("Invalid API key (401). Get a new key from https://openweathermap.org/api")
            else:
                print(f"Geocoding API HTTP error: {e}")
            if hasattr(e, 'response') and e.response is not None and hasattr(e.response, 'text'):
                print(f"Response: {e.response.text[:300]}")
            return []
        except requests.exceptions.RequestException as e:
            print(f"Error getting location suggestions (network): {e}")
            return []
        except Exception as e:
            print(f"Error getting location suggestions: {e}")
            return []
    
    def get_coordinates(self, location: str) -> Optional[Tuple[float, float]]:
        """
        Get latitude and longitude for a given location name
        
        Args:
            location: City name or location string
            
        Returns:
            Tuple of (latitude, longitude) or None if not found
        """
        try:
            url = f"{self.geocoding_url}/direct"
            params = {
                "q": location,
                "limit": 1,
                "appid": self.api_key
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()
            
            if data and len(data) > 0:
                return (data[0]["lat"], data[0]["lon"])
            return None
        except Exception as e:
            print(f"Error getting coordinates: {e}")
            return None
    
    def get_current_weather(self, lat: float, lon: float, units: str = "metric") -> Optional[Dict]:
        """
        Get current weather data for given coordinates
        
        Args:
            lat: Latitude
            lon: Longitude
            units: Temperature units ("metric" for Celsius, "imperial" for Fahrenheit)
            
        Returns:
            Dictionary containing current weather data or None if error
        """
        try:
            url = f"{self.base_url}/weather"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": self.api_key,
                "units": units
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching current weather: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    
    def get_forecast(self, lat: float, lon: float, units: str = "metric") -> Optional[Dict]:
        """
        Get 5-day weather forecast with 3-hour intervals
        
        Args:
            lat: Latitude
            lon: Longitude
            units: Temperature units ("metric" for Celsius, "imperial" for Fahrenheit)
            
        Returns:
            Dictionary containing forecast data or None if error
        """
        try:
            url = f"{self.base_url}/forecast"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": self.api_key,
                "units": units
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching forecast: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
    
    def get_one_call_forecast(self, lat: float, lon: float, units: str = "metric") -> Optional[Dict]:
        """
        Get comprehensive forecast including hourly and daily data
        Note: Requires One Call API subscription (free tier available)
        
        Args:
            lat: Latitude
            lon: Longitude
            units: Temperature units ("metric" for Celsius, "imperial" for Fahrenheit)
            
        Returns:
            Dictionary containing comprehensive forecast or None if error
        """
        try:
            url = f"https://api.openweathermap.org/data/3.0/onecall"
            params = {
                "lat": lat,
                "lon": lon,
                "appid": self.api_key,
                "units": units,
                "exclude": "minutely,alerts"
            }
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error fetching one call forecast: {e}")
            return None
        except Exception as e:
            print(f"Unexpected error: {e}")
            return None
