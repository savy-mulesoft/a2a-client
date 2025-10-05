#!/usr/bin/env python3
from flask import Flask, request, jsonify, send_file, send_from_directory
import json
import random
import time
import requests
from datetime import datetime
from urllib.parse import urlparse
import os

app = Flask(__name__)

# Enable CORS
@app.after_request
def after_request(response):
    response.headers.add('Access-Control-Allow-Origin', '*')
    response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
    response.headers.add('Access-Control-Allow-Methods', 'GET,PUT,POST,DELETE,OPTIONS')
    return response

@app.route('/')
def serve_index():
    """Serve the main HTML page"""
    return send_file('src/main/resources/web/index.html')

@app.route('/assets/<path:filename>')
def serve_assets(filename):
    """Serve static assets"""
    return send_from_directory('src/main/resources/web/assets', filename)

@app.route('/api/onboard', methods=['POST'])
def onboard_agent():
    """Handle agent onboarding"""
    try:
        data = request.get_json()
        agent_url = data.get('url')
        
        if not agent_url:
            return jsonify({
                'success': False,
                'error': 'URL is required'
            }), 400

        print(f"Attempting to onboard agent: {agent_url}")

        # Simulate onboarding process
        try:
            parsed_url = urlparse(agent_url)
            hostname = parsed_url.hostname or 'unknown'
            
            # Fetch agent info from .well-known/agent.json
            agent_info_url = agent_url.rstrip('/') + '/.well-known/agent.json'
            agent_response = requests.get(agent_info_url, timeout=10)
            agent_data = agent_response.json()
            
            # Simulate a successful onboarding
            import uuid
            return jsonify({
                'success': True,
                'message': f'Agent successfully onboarded from {hostname}',
                'agent': {
                    'id': str(uuid.uuid4()),
                    'url': agent_url,
                    'name': agent_data.get('name', 'Unknown Agent'),
                    'description': agent_data.get('description', ''),
                    'skills': agent_data.get('skills', []),
                    'capabilities': agent_data.get('capabilities', {})
                },
                'timestamp': datetime.now().isoformat()
            })
            
        except Exception as e:
            return jsonify({
                'success': False,
                'error': f'Failed to onboard agent: {str(e)}'
            }), 500

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}'
        }), 500

@app.route('/api/chat', methods=['POST'])
def chat_with_agent():
    """Handle chat requests"""
    try:
        data = request.get_json()
        agent_url = data.get('agentUrl')
        message = data.get('message')
        
        if not agent_url or not message:
            return jsonify({
                'success': False,
                'error': 'agentUrl and message are required',
                'errorCode': 'MISSING_PARAMETERS',
                'timestamp': datetime.now().isoformat()
            }), 400

        print(f"Chat request to {agent_url}: {message}")

        # Make actual REST call to the real A2A agent
        try:
            # Prepare the request payload in the correct JSON-RPC format
            a2a_payload = {
                "jsonrpc": "2.0",
                "id": f"req_{generate_id()}",
                "method": "message/send",
                "params": {
                    "message": {
                        "role": "user",
                        "parts": [
                            {
                                "kind": "text",
                                "text": message
                            }
                        ]
                    }
                }
            }
            
            # Make the actual HTTP request to the A2A agent
            headers = {
                'Content-Type': 'application/json'
            }
            
            print(f"Making request to: {agent_url}")
            print(f"Payload: {json.dumps(a2a_payload, indent=2)}")
            
            response = requests.post(
                agent_url,
                json=a2a_payload,
                headers=headers,
                timeout=60  # Increased timeout to 60 seconds
            )
            
            print(f"Response status: {response.status_code}")
            print(f"Response body: {response.text[:500]}")
            
            if response.status_code == 200:
                try:
                    result = response.json()
                    if "result" in result:
                        return jsonify({
                            'success': True,
                            'response': result["result"],
                            'timestamp': datetime.now().isoformat()
                        })
                    elif "error" in result:
                        return jsonify({
                            'success': False,
                            'error': f"Agent error: {result['error']}",
                            'timestamp': datetime.now().isoformat()
                        }), 500
                    else:
                        return jsonify({
                            'success': True,
                            'response': result,
                            'timestamp': datetime.now().isoformat()
                        })
                except json.JSONDecodeError:
                    return jsonify({
                        'success': True,
                        'response': response.text,
                        'timestamp': datetime.now().isoformat()
                    })
            else:
                # Handle different error status codes
                error_message = response.text
                
                # For 4XX errors, show the full error message (like PII detection)
                if 400 <= response.status_code < 500:
                    return jsonify({
                        'success': False,
                        'error': error_message,
                        'statusCode': response.status_code,
                        'timestamp': datetime.now().isoformat()
                    }), response.status_code
                # For 5XX errors, show a generic server error message
                else:
                    return jsonify({
                        'success': False,
                        'error': f"Server error occurred (Status {response.status_code}). The agent may be experiencing issues.",
                        'statusCode': response.status_code,
                        'timestamp': datetime.now().isoformat()
                    }), response.status_code
                
        except requests.exceptions.Timeout:
            return jsonify({
                'success': False,
                'error': 'Request timeout - agent took too long to respond',
                'timestamp': datetime.now().isoformat()
            }), 504
        except requests.exceptions.RequestException as e:
            print(f"Request error: {str(e)}")
            print("Falling back to mock response...")
        
        # Mock response for demo purposes
        mock_responses = [
            f"I understand your request: '{message}'. I'm currently in demo mode as the real agent endpoint is not available. In production, I would process this request through the actual A2A agent.",
            f"Thank you for your message: '{message}'. This is a demo response. The real A2A agent would provide more detailed assistance.",
            f"Demo response to: '{message}'. In a real implementation, I would connect to the A2A agent and provide intelligent responses.",
            f"Your message '{message}' has been received. This is a simulated response from the A2A agent demo.",
            f"Processing your request: '{message}'. Demo mode active - real agent integration would provide enhanced capabilities."
        ]
        
        return jsonify({
            'success': True,
            'response': random.choice(mock_responses),
            'demo': True,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/skills', methods=['GET'])
def get_agent_skills():
    """Get agent capabilities/skills"""
    try:
        agent_url = request.args.get('agentUrl')
        
        if not agent_url:
            return jsonify({
                'success': False,
                'error': 'agentUrl parameter is required'
            }), 400

        # Simulate fetching agent capabilities
        capabilities = [
            'Natural language processing',
            'Financial data analysis', 
            'ERP system integration',
            'Real-time data queries',
            'Credit score analysis',
            'Financial planning assistance',
            'Transaction processing',
            'Account management'
        ]
        
        return jsonify({
            'success': True,
            'capabilities': capabilities,
            'agentUrl': agent_url,
            'timestamp': datetime.now().isoformat()
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }), 500

def generate_id():
    """Generate a random ID"""
    import string
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=10))

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8082))
    print(f"A2A Client Demo Server running on http://localhost:{port}")
    print("Open your browser and navigate to the URL above to test the A2A client")
    print("Press Ctrl+C to stop the server")
    app.run(host='0.0.0.0', port=port, debug=False)
