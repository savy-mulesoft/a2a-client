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
            
            mock_agent = {
                'id': generate_id(),
                'url': agent_url,
                'name': f'Agent at {hostname}',
                'description': 'A2A compliant agent providing various services',
                'skills': ['data-processing', 'analytics', 'reporting'],
                'capabilities': {
                    'name': f'Agent at {hostname}',
                    'description': 'A2A compliant agent providing various services',
                    'skills': ['data-processing', 'analytics', 'reporting'],
                    'version': '1.0.0'
                },
                'onboardedAt': datetime.now().isoformat()
            }

            return jsonify({
                'success': True,
                'agent': mock_agent
            })

        except Exception as e:
            print(f"Error onboarding agent: {e}")
            return jsonify({
                'success': False,
                'error': f'Failed to onboard agent: {str(e)}'
            })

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
            
            # Try JSON-RPC format first (since we discovered the agent uses JSON-RPC 2.0)
            jsonrpc_payload = {
                "jsonrpc": "2.0",
                "id": generate_id(),
                "method": "handle_message",  # Try common A2A method names
                "params": a2a_payload
            }
            
            # Try different JSON-RPC methods
            methods_to_try = ['handle_message', 'process_message', 'chat', 'message', 'conversation']
            
            response = None
            successful_method = None
            
            for method in methods_to_try:
                try:
                    jsonrpc_payload["method"] = method
                    print(f"Trying JSON-RPC method: {method}")
                    print(f"Payload: {json.dumps(jsonrpc_payload, indent=2)}")
                    
                    response = requests.post(
                        agent_url,  # Use root endpoint for JSON-RPC
                        headers=headers,
                        json=jsonrpc_payload,
                        timeout=30
                    )
                    
                    print(f"Response status for method {method}: {response.status_code}")
                    print(f"Response body: {response.text}")
                    
                    if response.status_code == 200:
                        # Check if it's a valid JSON-RPC response
                        try:
                            json_response = response.json()
                            if "result" in json_response and "error" not in json_response:
                                successful_method = method
                                break
                            elif "error" in json_response:
                                print(f"JSON-RPC error for method {method}: {json_response['error']}")
                                continue
                        except:
                            # Not JSON-RPC, might be regular JSON
                            successful_method = method
                            break
                    else:
                        print(f"Method {method} returned {response.status_code}: {response.text}")
                        continue
                        
                except requests.exceptions.RequestException as e:
                    print(f"Error with method {method}: {e}")
                    continue
            
            if not response:
                raise requests.exceptions.RequestException("No valid JSON-RPC method found")
            
            print(f"Response status: {response.status_code}")
            print(f"Response body: {response.text}")
            
            if response.status_code == 200:
                agent_response = response.json()
                
                # Extract the actual response from the agent
                if 'response' in agent_response:
                    response_text = agent_response['response']
                elif 'message' in agent_response:
                    response_text = agent_response['message']
                elif 'content' in agent_response:
                    response_text = agent_response['content']
                else:
                    response_text = str(agent_response)
                
                return jsonify({
                    'success': True,
                    'response': response_text,
                    'a2aPayload': agent_response,
                    'timestamp': datetime.now().isoformat(),
                    'agentUrl': agent_url,
                    'statusCode': response.status_code,
                    'processingTime': f"{response.elapsed.total_seconds():.2f}s",
                    'requestPayload': a2a_payload,
                    'successfulEndpoint': successful_endpoint
                })
            else:
                return jsonify({
                    'success': False,
                    'error': f'Agent returned status {response.status_code}: {response.text}',
                    'errorCode': 'AGENT_ERROR',
                    'timestamp': datetime.now().isoformat(),
                    'agentUrl': agent_url,
                    'statusCode': response.status_code
                }), 500
                
        except requests.exceptions.RequestException as e:
            print(f"Request error: {e}")
            print("Falling back to mock response...")
            
            # Fallback to mock response when real agent is not available
            message_lower = message.lower()
            
            if 'credit' in message_lower or 'score' in message_lower:
                mock_response = "I can help you with credit-related inquiries. Based on your request, here are some strategies to improve your credit score: 1) Pay bills on time, 2) Keep credit utilization below 30%, 3) Don't close old accounts, 4) Check for errors on your credit report, 5) Consider a secured credit card if needed."
            elif 'loan' in message_lower or 'mortgage' in message_lower:
                mock_response = "I can assist with loan and mortgage information. For the best rates, you'll typically need a credit score of 740 or higher. I can help you explore different loan options and calculate potential payments based on your financial profile."
            elif 'budget' in message_lower or 'expense' in message_lower:
                mock_response = "I can help you create a comprehensive budget. Let me analyze your income and expenses to provide personalized recommendations for financial planning and expense management."
            elif 'investment' in message_lower or 'portfolio' in message_lower:
                mock_response = "I can provide investment guidance and portfolio analysis. Based on your risk tolerance and financial goals, I can suggest appropriate investment strategies and asset allocation."
            elif 'hello' in message_lower or 'hi' in message_lower:
                mock_response = f"Hello! I'm your A2A financial assistant. I can help you with credit management, loans, budgeting, investments, and financial planning. How can I assist you today?"
            else:
                mock_response = f"I understand your request: '{message}'. I'm currently in demo mode as the real agent endpoint is not available. In production, I would process this request through the actual A2A agent."
            
            # Create mock A2A response payload
            mock_a2a_response = {
                'id': generate_id(),
                'sessionId': generate_id(),
                'message': {
                    'messageId': generate_id(),
                    'role': 'assistant',
                    'parts': [
                        { 'type': 'text', 'text': mock_response }
                    ]
                },
                'timestamp': datetime.now().isoformat(),
                'status': 'success',
                'mode': 'demo_fallback'
            }
            
            return jsonify({
                'success': True,
                'response': mock_response,
                'a2aPayload': mock_a2a_response,
                'timestamp': datetime.now().isoformat(),
                'agentUrl': agent_url,
                'statusCode': 200,
                'processingTime': "0.1s",
                'requestPayload': a2a_payload,
                'successfulEndpoint': 'demo_fallback',
                'warning': 'Using demo mode - real agent endpoint not available'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'Server error: {str(e)}',
            'errorCode': 'INTERNAL_ERROR',
            'timestamp': datetime.now().isoformat()
        }), 500

@app.route('/api/skills', methods=['GET'])
def get_agent_skills():
    """Handle skills requests"""
    agent_url = request.args.get('agentUrl')
    
    if not agent_url:
        return jsonify({
            'success': False,
            'error': 'agentUrl parameter is required'
        }), 400

    print(f"Skills request for agent: {agent_url}")

    # Simulate skills response
    mock_skills = [
        'data-processing',
        'analytics', 
        'reporting',
        'integration',
        'transformation',
        'validation',
        'real-time-processing',
        'batch-processing'
    ]
    
    # Randomly select 3-6 skills
    selected_skills = random.sample(mock_skills, random.randint(3, 6))
    
    return jsonify({
        'success': True,
        'skills': selected_skills,
        'agentUrl': agent_url
    })

def generate_id():
    """Generate a random ID"""
    import string
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))

if __name__ == '__main__':
    PORT = int(os.environ.get('PORT', 8081))
    print(f"A2A Client Demo Server running on http://localhost:{PORT}")
    print("Open your browser and navigate to the URL above to test the A2A client")
    print("Press Ctrl+C to stop the server")
    app.run(host='0.0.0.0', port=PORT, debug=False)
