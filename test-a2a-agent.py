#!/usr/bin/env python3
"""
Test script to discover the correct JSON-RPC method for the A2A agent
"""

import requests
import json
import time

def test_jsonrpc_method(method_name, agent_url):
    """Test a specific JSON-RPC method"""
    
    # Standard A2A payload
    a2a_payload = {
        "conversation_id": "conv_12345",
        "user_input": "How can I improve my credit score from 700?",
        "context": {
            "user_id": "user_67890",
            "session_id": "session_abc123",
            "preferences": {
                "response_style": "detailed",
                "max_length": 500,
                "language": "en"
            }
        },
        "model_config": {
            "creativity": 0.7,
            "response_tokens": 300,
            "temperature": 0.8
        }
    }
    
    # JSON-RPC payload
    jsonrpc_payload = {
        "jsonrpc": "2.0",
        "id": "test_1",
        "method": method_name,
        "params": a2a_payload
    }
    
    headers = {
        'Content-Type': 'application/json',
        'X-API-Key': 'sk-1234567890abcdef'
    }
    
    try:
        print(f"\n🔍 Testing method: {method_name}")
        print(f"📤 Payload: {json.dumps(jsonrpc_payload, indent=2)}")
        
        response = requests.post(
            agent_url,
            headers=headers,
            json=jsonrpc_payload,
            timeout=10
        )
        
        print(f"📥 Status: {response.status_code}")
        print(f"📥 Response: {response.text}")
        
        if response.status_code == 200:
            try:
                json_response = response.json()
                if "result" in json_response and "error" not in json_response:
                    print(f"✅ SUCCESS! Method '{method_name}' works!")
                    return True, json_response
                elif "error" in json_response:
                    print(f"❌ JSON-RPC Error: {json_response['error']}")
                else:
                    print(f"⚠️  Unexpected response format")
            except:
                print(f"⚠️  Non-JSON response")
        else:
            print(f"❌ HTTP Error: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Request Error: {e}")
    
    return False, None

def main():
    agent_url = "https://a2a-erp-gateway-fomag7.j1peng.usa-e2.cloudhub.io/external-azure-fins/"
    
    # Common A2A method names to test
    methods_to_test = [
        "handle_message",
        "process_message", 
        "chat",
        "message",
        "conversation",
        "send_message",
        "receive_message",
        "interact",
        "communicate",
        "respond",
        "query",
        "ask",
        "help",
        "assist",
        "support",
        "service",
        "endpoint",
        "api",
        "a2a",
        "agent",
        "fins",
        "financial",
        "credit",
        "score"
    ]
    
    print("🚀 Testing A2A Agent JSON-RPC Methods")
    print(f"🎯 Agent URL: {agent_url}")
    print("=" * 60)
    
    successful_methods = []
    
    for method in methods_to_test:
        success, response = test_jsonrpc_method(method, agent_url)
        if success:
            successful_methods.append((method, response))
        
        # Small delay to avoid overwhelming the server
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print("📊 RESULTS SUMMARY")
    print("=" * 60)
    
    if successful_methods:
        print(f"✅ Found {len(successful_methods)} working method(s):")
        for method, response in successful_methods:
            print(f"   • {method}")
            print(f"     Response: {json.dumps(response, indent=2)}")
    else:
        print("❌ No working JSON-RPC methods found")
        print("\n💡 Possible issues:")
        print("   • Agent might not be running")
        print("   • Different protocol (not JSON-RPC)")
        print("   • Authentication required")
        print("   • Different endpoint structure")

if __name__ == "__main__":
    main()

