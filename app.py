"""
ReAct Agent Weather App - Main Flask Application
Run this file to start the server: python app.py
"""
from flask import Flask, render_template, request, jsonify
import logging
from backend import WeatherAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Initialize the weather agent
agent = WeatherAgent()

@app.route('/')
def index():
    """Serve the main HTML page"""
    return render_template('index.html')

@app.route('/invoke', methods=['POST'])
def invoke():
    """
    Main API endpoint for the ReAct agent.
    Receives user query and returns agent response with traces.
    """
    try:
        data = request.get_json()
        user_input = data.get('input', '').strip()
        
        if not user_input:
            return jsonify({'error': 'Empty input'}), 400
        
        logger.info(f"User query: {user_input}")
        
        # Process the query through the agent
        result = agent.process_query(user_input)
        
        logger.info(f"Agent response: {result['output']}")
        
        return jsonify(result), 200
    
    except Exception as e:
        logger.error(f"Error processing query: {str(e)}")
        return jsonify({
            'error': str(e),
            'output': 'An error occurred while processing your request.'
        }), 500

if __name__ == '__main__':
    print("""
    ╔════════════════════════════════════════════════╗
    ║         ReAct Weather Agent Started            ║
    ║     Server running on http://localhost:8000    ║
    ║        Press CTRL+C to stop the server         ║
    ╚════════════════════════════════════════════════╝
    """)
    app.run(debug=True, host='localhost', port=8000, use_reloader=False)