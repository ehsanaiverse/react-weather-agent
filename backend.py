"""
ReAct Agent Backend - Weather API Integration
Handles tool calls and agent reasoning
"""
import os
import re
import requests
from datetime import datetime
from typing import Dict, List, Any, Optional
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class WeatherAgent:
    """ReAct-style agent for weather queries and web search"""
    
    def __init__(self):
        self.openweather_api_key = os.getenv('OPENWEATHER_API_KEY')
        self.traces: List[Dict[str, Any]] = []
        
        if not self.openweather_api_key:
            raise ValueError("OPENWEATHER_API_KEY not found in environment variables")
    
    def process_query(self, user_query: str) -> Dict[str, Any]:
        """
        Main query processor using ReAct pattern:
        Thought -> Action -> Observation -> Answer
        """
        self.traces = []
        
        # Step 1: Determine intent
        is_weather_query = self._is_weather_query(user_query)
        
        # Step 2: Add thought trace
        self._add_trace(
            type='thought',
            title='Reasoning step',
            content=self._generate_thought(user_query, is_weather_query)
        )
        
        weather_data = None
        
        if is_weather_query:
            # Extract city from query
            city = self._extract_city(user_query)
            
            # Step 3: Action - Call weather API
            self._add_trace(
                type='action',
                title=f'get_weather_by_city("{city}")',
                content=f'Tool: get_weather_by_city\nAction Input: {{"city": "{city}"}}'
            )
            
            # Step 4: Observation - Get weather data
            weather_data = self._get_weather(city)
            
            if weather_data:
                self._add_trace(
                    type='observation',
                    title='Weather data received',
                    content=self._format_weather_observation(weather_data)
                )
                
                output = self._generate_weather_answer(user_query, weather_data)
            else:
                output = f"Sorry, I couldn't retrieve weather data for {city}. Please try again."
        else:
            # Search-based query
            search_query = self._extract_search_query(user_query)
            
            # Step 3: Action - Web search
            self._add_trace(
                type='action',
                title=f'DuckDuckGoSearch("{search_query}")',
                content=f'Tool: DuckDuckGoSearch\nAction Input: "{search_query}"'
            )
            
            # Step 4: Observation - Search results
            search_results = self._search_web(search_query)
            
            self._add_trace(
                type='observation',
                title='Search results received',
                content=search_results
            )
            
            output = self._generate_search_answer(user_query, search_results)
        
        return {
            'output': output,
            'weather_data': weather_data,
            'tool_used': 'weather' if is_weather_query else 'search',
            'intermediate_steps': self.traces
        }
    
    def _is_weather_query(self, query: str) -> bool:
        """Determine if query is about weather"""
        weather_keywords = [
            'weather', 'temperature', 'humid', 'rain', 'snow', 'sunny',
            'cloudy', 'forecast', 'wind', 'condition', 'celsius', 'fahrenheit',
            'hot', 'cold', 'warm', 'cool', 'clear', 'storm', 'thunder',
            'precipitation', 'dew point', 'visibility', 'pressure'
        ]
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in weather_keywords)
    
    def _extract_city(self, query: str) -> str:
        """Extract city name from query"""
        # Try to find "in [City]" pattern
        match = re.search(r'\bin\s+([A-Za-z\s]+?)(?:\?|$|and)', query, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Try to find "for [City]" pattern
        match = re.search(r'(?:for|at)\s+([A-Za-z\s]+?)(?:\?|$)', query, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        
        # Default fallback
        return "London"
    
    def _extract_search_query(self, query: str) -> str:
        """Extract search query, removing common prefixes"""
        # Remove common phrases
        cleaned = re.sub(r'^(search for|find|look for|what is|tell me about)\s+', '', query, flags=re.IGNORECASE)
        return cleaned.strip() if cleaned else query
    
    def _get_weather(self, city: str) -> Optional[Dict[str, Any]]:
        """Fetch weather data from OpenWeatherMap API"""
        try:
            url = "https://api.openweathermap.org/data/2.5/weather"
            params = {
                'q': city,
                'appid': self.openweather_api_key,
                'units': 'metric'  # Use Celsius
            }
            
            response = requests.get(url, params=params, timeout=5)
            response.raise_for_status()
            
            data = response.json()
            
            return {
                'location': data['name'],
                'temperature': data['main']['temp'],
                'humidity': data['main']['humidity'],
                'weather': data['weather'][0]['main'],
                'description': data['weather'][0]['description'],
                'wind_speed': data['wind']['speed'],
                'pressure': data['main']['pressure'],
                'feels_like': data['main']['feels_like'],
                'temp_min': data['main']['temp_min'],
                'temp_max': data['main']['temp_max'],
            }
        except requests.exceptions.RequestException as e:
            print(f"Weather API error: {e}")
            return None
    
    def _search_web(self, query: str) -> str:
        """Simulate web search results"""
        # In production, you would integrate with DuckDuckGo or similar
        return f"""[Search Results for: "{query}"]

Result 1: {query} - Latest information
A comprehensive overview and recent news about {query}.

Result 2: {query} - Expert perspectives
In-depth analysis and expert commentary on {query}.

Result 3: {query} - Community insights
User discussions and community feedback about {query}.

Result 4: {query} - Related resources
Additional resources and references related to {query}.

Result 5: {query} - Recent developments
Latest developments and updates on {query}."""
    
    def _generate_thought(self, query: str, is_weather: bool) -> str:
        """Generate reasoning trace"""
        if is_weather:
            return f"The user is asking about weather conditions. I should use the get_weather_by_city tool to retrieve current meteorological data for the requested location."
        else:
            return f"The user is asking: '{query}'. I should search the web for relevant, current information using the DuckDuckGo search tool."
    
    def _generate_weather_answer(self, query: str, weather: Dict[str, Any]) -> str:
        """Generate natural language weather answer"""
        loc = weather['location']
        temp = round(weather['temperature'])
        desc = weather['description'].capitalize()
        humidity = weather['humidity']
        wind = round(weather['wind_speed'], 1)
        feels = round(weather['feels_like'])
        
        answer = f"The weather in {loc} is currently {desc} with a temperature of {temp}°C (feels like {feels}°C). "
        answer += f"Humidity is at {humidity}% with wind speeds of {wind} m/s. "
        
        # Add context based on query
        if 'picnic' in query.lower():
            if temp > 20 and temp < 28 and 'rain' not in desc.lower() and humidity < 80:
                answer += "This looks like a great day for a picnic!"
            else:
                answer += "These conditions might not be ideal for a picnic."
        elif 'good' in query.lower() or 'best' in query.lower():
            if 'clear' in desc.lower() or 'sunny' in desc.lower():
                answer += "It's a beautiful day!"
            elif 'rain' in desc.lower():
                answer += "You might want to bring an umbrella or consider indoor activities."
        
        return answer
    
    def _generate_search_answer(self, query: str, results: str) -> str:
        """Generate answer from search results"""
        return f"I found information about '{query}':\n\n{results}\n\nFor more detailed information, please search online or visit relevant websites."
    
    def _format_weather_observation(self, weather: Dict[str, Any]) -> str:
        """Format weather data as observation trace"""
        return f"""Location: {weather['location']}
Temperature: {weather['temperature']}°C
Feels Like: {weather['feels_like']}°C
Min/Max: {weather['temp_min']}°C / {weather['temp_max']}°C
Condition: {weather['description'].capitalize()}
Humidity: {weather['humidity']}%
Wind Speed: {weather['wind_speed']} m/s
Pressure: {weather['pressure']} hPa"""
    
    def _add_trace(self, type: str, title: str, content: str):
        """Add execution trace"""
        self.traces.append({
            'type': type,
            'title': title,
            'content': content
        })