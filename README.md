# ReAct Weather Agent Console

A sophisticated weather agent application built with Flask and a modern frontend interface. The agent uses ReAct (Reasoning + Acting) pattern to intelligently respond to weather queries and search requests.

## Project Structure

```
weather-app/
├── app.py              ← Main Flask application (start here!)
├── backend.py          ← Agent logic and OpenWeatherMap API
├── .env                ← Environment variables (API keys)
├── requirements.txt    ← Python dependencies
├── templates/
│   └── index.html      ← HTML frontend
└── static/
    ├── css/style.css   ← Styling
    └── js/app.js       ← Frontend logic
```

## Quick Start

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the Application

```bash
python app.py
```

The server will start at `http://localhost:8000`

### 3. Open in Browser

Open your web browser and navigate to:
```
http://localhost:8000
```

## Features

### ReAct Agent Pattern
The agent follows a structured reasoning pattern:
1. **Thought** - Analyzes the user query
2. **Action** - Selects appropriate tool (weather API or web search)
3. **Observation** - Processes tool output
4. **Answer** - Generates natural language response

### Available Tools

#### 🌤 Weather Tool
- Real-time weather data via OpenWeatherMap API
- Supports any city worldwide
- Returns: temperature, humidity, conditions, wind speed, pressure

#### 🔍 Search Tool
- Web search capability
- Provides current information on any topic
- Returns formatted search results

### UI Features

- **Real-time Execution Trace**: Watch the agent's thinking process step-by-step
- **Tool Highlighting**: See which tool is being used
- **Weather Cards**: Beautiful visualization of weather data
- **Expandable Traces**: Click to expand/collapse reasoning traces
- **Responsive Design**: Works on desktop and mobile
- **Dark Theme**: Cyberpunk-inspired interface with animated accents

## Configuration

### API Key Setup

The app uses your OpenWeatherMap API key from the `.env` file:

```dotenv
OPENWEATHER_API_KEY=your_api_key_here
```

To get a free API key:
1. Visit https://openweathermap.org/api
2. Sign up for a free account
3. Get your API key from the dashboard
4. Add it to the `.env` file

## Usage Examples

Try these queries in the chat:
- "What is the weather in London?"
- "Is it good weather for a picnic in Paris?"
- "Tell me about the latest AI news"
- "What's the weather in Tokyo and is it sunny?"
- "Search for machine learning trends"

## Quick Prompts

Pre-built buttons for quick testing:
- 🌤 Weather in Karachi
- 🌤 Weather in Tokyo
- 🌤 Weather in Islamabad
- 🌤 Picnic weather NYC

## API Endpoints

### POST /invoke
Sends a query to the agent and returns structured response.

**Request:**
```json
{
  "input": "What is the weather in New York?"
}
```

**Response:**
```json
{
  "output": "The weather in New York is...",
  "weather_data": {
    "location": "New York",
    "temperature": 22,
    "humidity": 65,
    "weather": "Partly cloudy"
  },
  "tool_used": "weather",
  "intermediate_steps": [
    {
      "type": "thought",
      "title": "Reasoning step",
      "content": "..."
    }
  ]
}
```

## Troubleshooting

### "Connection refused" error
Make sure the Flask server is running:
```bash
python app.py
```

### API key errors
- Check that `.env` file exists in the root directory
- Verify the API key is valid
- Ensure `OPENWEATHER_API_KEY` is correctly named

### Weather API returns 404
- City name might be misspelled
- Some very small cities may not be in the database
- Try using country code: "London, UK" or "Paris, FR"

## Technologies Used

- **Backend**: Flask (Python web framework)
- **Frontend**: Vanilla JavaScript, HTML5, CSS3
- **APIs**: OpenWeatherMap for weather data
- **Design**: Modern dark theme with cyan/green accents
- **Fonts**: JetBrains Mono (code) + Syne (headers)

## Development Notes

### Adding New Tools

To add a new tool to the agent:

1. Create a method in `WeatherAgent` class (backend.py)
2. Update `_is_weather_query()` to detect the tool type
3. Handle the tool in `process_query()`
4. Add traces for thought/action/observation steps

### Customizing the UI

Edit `static/css/style.css` to customize:
- Colors (CSS variables in `:root`)
- Fonts and typography
- Animations and transitions
- Component styles


## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify API key and internet connection
3. Check browser console for JavaScript errors
4. Check Flask terminal for backend errors

---

## Author
Created by [Ehsan Ullah] - [GitHub](https://github.com/ehsanaiverse)

Built with ⬡ ReAct Agent Framework