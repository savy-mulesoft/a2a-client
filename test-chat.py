#!/usr/bin/env python3
import requests
import json
import time

def test_mule_chat():
    """Test the Mule application chat functionality"""
    
    # Test data
    agent_url = "http://localhost:8082"
    message = "Hello, can you help me with data processing?"
    
    # Test the chat endpoint
    print("Testing Mule application chat endpoint...")
    print(f"Agent URL: {agent_url}")
    print(f"Message: {message}")
    
    try:
        response = requests.post(
            "http://localhost:8081/api/chat",
            headers={"Content-Type": "application/json"},
            json={
                "agentUrl": agent_url,
                "message": message
            },
            timeout=10
        )
        
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.text}")
        
        if response.status_code == 200:
            data = response.json()
            if data.get("success"):
                print("✅ Chat test successful!")
                print(f"Agent response: {data.get('response', 'No response')}")
            else:
                print("❌ Chat test failed!")
                print(f"Error: {data.get('error', 'Unknown error')}")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

def test_demo_server():
    """Test the demo server directly"""
    print("\nTesting demo server directly...")
    
    try:
        response = requests.post(
            "http://localhost:8082/api/chat",
            headers={"Content-Type": "application/json"},
            json={
                "agentUrl": "http://localhost:8082",
                "message": "Hello from direct test"
            },
            timeout=5
        )
        
        print(f"Demo server status: {response.status_code}")
        print(f"Demo server response: {response.text}")
        
    except requests.exceptions.RequestException as e:
        print(f"Demo server error: {e}")

if __name__ == "__main__":
    print("=== A2A Client Chat Test ===")
    test_demo_server()
    test_mule_chat()

