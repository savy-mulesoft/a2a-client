#!/usr/bin/env python3
import http.server
import socketserver
import json
import urllib.parse
import os
import mimetypes
import random
import time
import socket
import requests
from datetime import datetime
from urllib.parse import urlparse

class A2AClientHandler(http.server.BaseHTTPRequestHandler):
    def do_OPTIONS(self):
        """Handle CORS preflight requests"""
        self.send_response(200)
        self.send_cors_headers()
        self.end_headers()

    def do_GET(self):
        """Handle GET requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        query = urllib.parse.parse_qs(parsed_path.query)

        if path == '/' or path == '/index.html':
            self.serve_file('src/main/resources/web/index.html', 'text/html')
        elif path.startswith('/assets/'):
            file_path = f'src/main/resources/web{path}'
            content_type = self.get_content_type(file_path)
            self.serve_file(file_path, content_type)
        elif path == '/api/skills':
            self.handle_skills(query)
        else:
            self.send_error(404, "Not Found")

    def do_POST(self):
        """Handle POST requests"""
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path

        if path == '/api/onboard':
            self.handle_onboard()
        elif path == '/api/chat':
            self.handle_chat()
        else:
            self.send_error(404, "Not Found")

    def send_cors_headers(self):
        """Send CORS headers"""
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')

    def serve_file(self, file_path, content_type):
        """Serve a static file"""
        try:
            with open(file_path, 'rb') as f:
                content = f.read()
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_error(404, "File not found")

    def get_content_type(self, file_path):
        """Get content type based on file extension"""
        content_type, _ = mimetypes.guess_type(file_path)
        if content_type is None:
            if file_path.endswith('.css'):
                return 'text/css'
            elif file_path.endswith('.js'):
                return 'application/javascript'
            else:
                return 'text/plain'
        return content_type

    def handle_onboard(self):
        """Handle agent onboarding"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            agent_url = data.get('url')
            if not agent_url:
                self.send_json_response(400, {
                    'success': False,
                    'error': 'URL is required'
                })
                return

            print(f"Attempting to onboard agent: {agent_url}")

            # Try to call the real agent's capabilities endpoint
            try:
                capabilities_url = f"{agent_url.rstrip('/')}/capabilities"
                print(f"Calling capabilities endpoint: {capabilities_url}")
                
                response = requests.get(capabilities_url, timeout=10)
                
                if response.status_code == 200:
                    capabilities_data = response.json()
                    parsed_url = urlparse(agent_url)
                    hostname = parsed_url.hostname or 'unknown'
                    
                    agent = {
                        'id': self.generate_id(),
                        'url': agent_url,
                        'name': capabilities_data.get('name', f'Agent at {hostname}'),
                        'description': capabilities_data.get('description', 'A2A compliant agent'),
                        'skills': capabilities_data.get('skills', []),
                        'capabilities': capabilities_data,
                        'onboardedAt': datetime.now().isoformat()
                    }

                    self.send_json_response(200, {
                        'success': True,
                        'agent': agent
                    })
                else:
                    # Fallback to mock data if capabilities endpoint fails
                    parsed_url = urlparse(agent_url)
                    hostname = parsed_url.hostname or 'unknown'
                    
                    mock_agent = {
                        'id': self.generate_id(),
                        'url': agent_url,
                        'name': f'Agent at {hostname}',
                        'description': 'A2A compliant agent (capabilities endpoint unavailable)',
                        'skills': ['data-processing', 'analytics', 'reporting'],
                        'capabilities': {
                            'name': f'Agent at {hostname}',
                            'description': 'A2A compliant agent (capabilities endpoint unavailable)',
                            'skills': ['data-processing', 'analytics', 'reporting'],
                            'version': '1.0.0'
                        },
                        'onboardedAt': datetime.now().isoformat()
                    }

                    self.send_json_response(200, {
                        'success': True,
                        'agent': mock_agent
                    })

            except requests.exceptions.RequestException as e:
                print(f"Error calling agent capabilities: {e}")
                # Fallback to mock data if network error
                parsed_url = urlparse(agent_url)
                hostname = parsed_url.hostname or 'unknown'
                
                mock_agent = {
                    'id': self.generate_id(),
                    'url': agent_url,
                    'name': f'Agent at {hostname}',
                    'description': 'A2A compliant agent (network error during onboarding)',
                    'skills': ['data-processing', 'analytics', 'reporting'],
                    'capabilities': {
                        'name': f'Agent at {hostname}',
                        'description': 'A2A compliant agent (network error during onboarding)',
                        'skills': ['data-processing', 'analytics', 'reporting'],
                        'version': '1.0.0'
                    },
                    'onboardedAt': datetime.now().isoformat()
                }

                self.send_json_response(200, {
                    'success': True,
                    'agent': mock_agent
                })
            except Exception as e:
                print(f"Error onboarding agent: {e}")
                self.send_json_response(500, {
                    'success': False,
                    'error': f'Failed to onboard agent: {str(e)}'
                })

        except json.JSONDecodeError:
            self.send_json_response(400, {
                'success': False,
                'error': 'Invalid JSON in request body'
            })
        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_chat(self):
        """Handle chat requests"""
        try:
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode('utf-8'))
            
            agent_url = data.get('agentUrl')
            message = data.get('message')
            
            if not agent_url or not message:
                self.send_json_response(400, {
                    'success': False,
                    'error': 'agentUrl and message are required'
                })
                return

            print(f"Chat request to {agent_url}: {message}")

            # Try to call the real agent's endpoint using JSON-RPC 2.0 format
            try:
                # Use the base agent URL directly (not /chat endpoint)
                chat_url = agent_url.rstrip('/')
                print(f"Calling agent endpoint: {chat_url}")
                
                # Prepare JSON-RPC 2.0 compliant request payload
                chat_payload = {
                    "jsonrpc": "2.0",
                    "id": "1",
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
                
                headers = {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json'
                }
                
                response = requests.post(chat_url, json=chat_payload, headers=headers, timeout=30)
                
                if response.status_code == 200:
                    response_data = response.json()
                    
                    # Extract message from JSON-RPC 2.0 response format
                    agent_response = "No response received"
                    if 'result' in response_data and 'status' in response_data['result']:
                        status = response_data['result']['status']
                        if 'message' in status and 'parts' in status['message']:
                            parts = status['message']['parts']
                            if parts and len(parts) > 0 and 'text' in parts[0]:
                                agent_response = parts[0]['text']
                    
                    self.send_json_response(200, {
                        'success': True,
                        'response': agent_response,
                        'timestamp': datetime.now().isoformat(),
                        'agentUrl': agent_url,
                        'rawResponse': response_data
                    })
                else:
                    # Return error response with details
                    error_msg = f"Agent returned status {response.status_code}"
                    try:
                        error_data = response.json()
                        error_msg = error_data.get('error', error_msg)
                    except:
                        error_msg = f"Agent returned status {response.status_code}: {response.text[:200]}"
                    
                    self.send_json_response(200, {
                        'success': False,
                        'error': error_msg,
                        'agentUrl': agent_url,
                        'statusCode': response.status_code
                    })

            except requests.exceptions.Timeout:
                self.send_json_response(200, {
                    'success': False,
                    'error': 'Request to agent timed out (30 seconds)',
                    'agentUrl': agent_url
                })
            except requests.exceptions.RequestException as e:
                print(f"Error calling agent chat endpoint: {e}")
                self.send_json_response(200, {
                    'success': False,
                    'error': f'Network error: {str(e)}',
                    'agentUrl': agent_url
                })
            except Exception as e:
                print(f"Error in chat handling: {e}")
                self.send_json_response(500, {
                    'success': False,
                    'error': f'Server error: {str(e)}',
                    'agentUrl': agent_url
                })

        except json.JSONDecodeError:
            self.send_json_response(400, {
                'success': False,
                'error': 'Invalid JSON in request body'
            })
        except Exception as e:
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}'
            })

    def handle_skills(self, query):
        """Handle skills requests"""
        agent_url = query.get('agentUrl', [None])[0]
        
        if not agent_url:
            self.send_json_response(400, {
                'success': False,
                'error': 'agentUrl parameter is required'
            })
            return

        print(f"Skills request for agent: {agent_url}")

        # Try to call the real agent's skills endpoint
        try:
            skills_url = f"{agent_url.rstrip('/')}/skills"
            print(f"Calling skills endpoint: {skills_url}")
            
            response = requests.get(skills_url, timeout=10)
            
            if response.status_code == 200:
                skills_data = response.json()
                skills = skills_data.get('skills', [])
                
                self.send_json_response(200, {
                    'success': True,
                    'skills': skills,
                    'agentUrl': agent_url,
                    'rawResponse': skills_data
                })
            else:
                # Fallback to mock skills if endpoint fails
                mock_skills = [
                    'data-processing',
                    'analytics', 
                    'reporting',
                    'integration',
                    'transformation',
                    'validation'
                ]
                
                selected_skills = random.sample(mock_skills, random.randint(3, 6))
                
                self.send_json_response(200, {
                    'success': True,
                    'skills': selected_skills,
                    'agentUrl': agent_url,
                    'note': f'Skills endpoint returned {response.status_code}, using fallback'
                })

        except requests.exceptions.RequestException as e:
            print(f"Error calling agent skills endpoint: {e}")
            # Fallback to mock skills if network error
            mock_skills = [
                'data-processing',
                'analytics', 
                'reporting',
                'integration',
                'transformation',
                'validation'
            ]
            
            selected_skills = random.sample(mock_skills, random.randint(3, 6))
            
            self.send_json_response(200, {
                'success': True,
                'skills': selected_skills,
                'agentUrl': agent_url,
                'note': f'Network error calling skills endpoint, using fallback: {str(e)}'
            })
        except Exception as e:
            print(f"Error in skills handling: {e}")
            self.send_json_response(500, {
                'success': False,
                'error': f'Server error: {str(e)}',
                'agentUrl': agent_url
            })

    def send_json_response(self, status_code, data):
        """Send JSON response"""
        json_data = json.dumps(data, indent=2)
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(json_data.encode('utf-8'))))
        self.send_cors_headers()
        self.end_headers()
        self.wfile.write(json_data.encode('utf-8'))

    def generate_id(self):
        """Generate a random ID"""
        import string
        return ''.join(random.choices(string.ascii_lowercase + string.digits, k=9))

    def log_message(self, format, *args):
        """Override to customize logging"""
        print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {format % args}")

def find_free_port(start_port=8080, max_port=9000):
    """Find a free port starting from start_port"""
    for port in range(start_port, max_port):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.bind(('localhost', port))
                return port
        except OSError:
            continue
    raise RuntimeError(f"No free port found between {start_port} and {max_port}")

def main():
    # Try to get port from environment, otherwise find a free one
    try:
        PORT = int(os.environ.get('PORT', 0))
        if PORT == 0:
            PORT = find_free_port()
    except ValueError:
        PORT = find_free_port()
    
    try:
        # Bind to localhost specifically
        with http.server.HTTPServer(("localhost", PORT), A2AClientHandler) as httpd:
            print(f"A2A Client Demo Server running on http://localhost:{PORT}")
            print("Open your browser and navigate to the URL above to test the A2A client")
            print("Press Ctrl+C to stop the server")
            
            try:
                httpd.serve_forever()
            except KeyboardInterrupt:
                print("\nServer stopped.")
    except OSError as e:
        if e.errno == 48:  # Address already in use
            print(f"Port {PORT} is already in use. Trying to find another port...")
            try:
                PORT = find_free_port(PORT + 1)
                with http.server.HTTPServer(("localhost", PORT), A2AClientHandler) as httpd:
                    print(f"A2A Client Demo Server running on http://localhost:{PORT}")
                    print("Open your browser and navigate to the URL above to test the A2A client")
                    print("Press Ctrl+C to stop the server")
                    
                    try:
                        httpd.serve_forever()
                    except KeyboardInterrupt:
                        print("\nServer stopped.")
            except Exception as retry_error:
                print(f"Failed to start server: {retry_error}")
        else:
            print(f"Failed to start server: {e}")

if __name__ == "__main__":
    main()
