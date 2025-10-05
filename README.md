# A2A Client - Agent-to-Agent Communication Interface

A comprehensive web-based client for onboarding and interacting with A2A (Agent-to-Agent) compliant agents.

## Features

- **Agent Onboarding**: Add A2A agents by providing their URL endpoints
- **Skills Discovery**: Automatically discover and display agent capabilities
- **Real-time Chat**: Interactive chat interface with onboarded agents using JSON-RPC 2.0
- **Agent Management**: Visual cards showing agent information with remove capability
- **Debug Mode**: Built-in request/response debugging with cURL command generation
- **A2A Protocol Compliance**: Follows A2A communication standards with `.well-known/agent.json` support
- **Error Handling**: User-friendly error messages with detailed debugging information

## Quick Start

### Recommended: Flask Demo Server

1. **Start the server:**
   ```bash
   PORT=8082 python3 flask-demo-server-fixed.py
   ```

2. **Open your browser:**
   Navigate to `http://localhost:8082`

3. **Onboard an agent:**
   - Enter the agent URL (e.g., `http://ec2-44-211-229-82.compute-1.amazonaws.com:8081/external-azure-fins/`)
   - Click "Go - Onboard Agent"
   - The agent card will appear below with skills and a chat button

### Option 2: Mule Runtime (Advanced)

The project includes a complete Mule 4 application with the following components:

- **Mule Configuration**: `src/main/mule/a2a-client.xml`
- **Dependencies**: Configured in `pom.xml`
- **Web Assets**: Located in `src/main/resources/web/`

**Note**: The Mule application serves API endpoints at `http://localhost:8081/api/*` while the Flask server provides both UI and API at `http://localhost:8082`.

## How to Use

### 1. Onboard an A2A Agent

1. Enter the agent URL in the input field (ensure it ends with `/`)
2. Click "Go - Onboard Agent"
3. The system will:
   - Call the agent's `/.well-known/agent.json` endpoint
   - Retrieve agent information, description, and skills
   - Create a new agent card with the agent's capabilities

### 2. Manage Agents

Each onboarded agent displays:
- **Agent Name**: Provided by the agent's configuration
- **Description**: Agent's purpose and capabilities
- **URL**: The agent's endpoint
- **Skills**: List of available capabilities (e.g., data-processing, analytics, reporting)
- **Close Button (×)**: Click to remove the agent from the list

### 3. Chat with Agents

1. Click the "💬 Chat" button on any agent card
2. A chat modal will open with a greeting message
3. Type your message and press Enter or click "Send"
4. The system sends JSON-RPC 2.0 compliant requests to the agent using the `message/send` method
5. Agent responses are displayed in the chat interface
6. Click the "🔍 Debug" button on any message to view:
   - Complete request details (headers, body, URL)
   - Full response details (status, headers, body)
   - Generated cURL command for testing

**Note**: The chat interface includes PII detection. If you include personally identifiable information (like email addresses), the agent will respond with a 401 error and list the detected PII.

## A2A Protocol Implementation

This client implements the A2A (Agent-to-Agent) protocol using JSON-RPC 2.0 for communication.

### Onboarding Flow

```
Client → Agent: GET /.well-known/agent.json
Agent → Client: {
  "name": "ACME FINS Agent",
  "description": "Agent description",
  "skills": ["skill1", "skill2"],
  "capabilities": {
    "streaming": true,
    "fileProcessing": false
  }
}
```

### Chat Flow (JSON-RPC 2.0)

```
Client → Agent: POST /
{
  "jsonrpc": "2.0",
  "id": "req_unique-id",
  "method": "message/send",
  "params": {
    "message": {
      "role": "user",
      "parts": [
        {
          "kind": "text",
          "text": "User message"
        }
      ]
    }
  }
}

Agent → Client: {
  "jsonrpc": "2.0",
  "id": "req_unique-id",
  "result": {
    "status": {
      "message": {
        "role": "assistant",
        "parts": [
          {
            "kind": "text",
            "text": "Agent response"
          }
        ]
      }
    }
  }
}
```

### Skills Discovery

```
Client → Agent: GET /.well-known/agent.json
Agent → Client: {
  "skills": ["data-processing", "analytics", "reporting"],
  "capabilities": {...}
}
```

## Project Structure

```
a2a-client/
├── src/
│   └── main/
│       ├── mule/
│       │   └── a2a-client.xml          # Mule flows and configurations
│       └── resources/
│           ├── web/
│           │   ├── index.html          # Main UI
│           │   └── assets/
│           │       ├── styles.css      # Styling
│           │       └── app.js          # JavaScript functionality
│           └── log4j2.xml              # Logging configuration
├── demo-server.py                      # Python demo server
├── demo-server.js                      # Node.js demo server (alternative)
├── pom.xml                            # Maven configuration
└── README.md                          # This file
```

## API Endpoints

### `/api/onboard` (POST)
Onboard a new A2A agent

**Request:**
```json
{
  "url": "https://agent-endpoint.com"
}
```

**Response:**
```json
{
  "success": true,
  "agent": {
    "id": "unique-id",
    "url": "https://agent-endpoint.com",
    "name": "Agent Name",
    "description": "Agent description",
    "skills": ["skill1", "skill2"],
    "onboardedAt": "2023-10-02T21:18:00Z"
  }
}
```

### `/api/chat` (POST)
Send a message to an agent

**Request:**
```json
{
  "agentUrl": "https://agent-endpoint.com",
  "message": "Hello, agent!"
}
```

**Response:**
```json
{
  "success": true,
  "response": "Hello! How can I help you?",
  "timestamp": "2023-10-02T21:18:01Z",
  "agentUrl": "https://agent-endpoint.com"
}
```

### `/api/skills` (GET)
Get agent skills

**Query Parameters:**
- `agentUrl`: The agent's URL

**Response:**
```json
{
  "success": true,
  "skills": ["data-processing", "analytics", "reporting"],
  "agentUrl": "https://agent-endpoint.com"
}
```

## Technologies Used

- **Frontend**: HTML5, CSS3, Vanilla JavaScript
- **Backend**: Mule 4 Runtime / Python 3
- **Protocol**: HTTP/HTTPS with JSON payloads
- **Standards**: A2A (Agent-to-Agent) communication protocol

## Demo Mode

The Python demo server simulates A2A agent responses for testing purposes. In production, the client would communicate with real A2A compliant agents.

## Error Handling

The application includes comprehensive error handling for:
- Network connectivity issues
- Invalid agent URLs
- Agent communication failures
- Malformed responses
- Timeout scenarios

## Browser Compatibility

- Chrome 80+
- Firefox 75+
- Safari 13+
- Edge 80+

## Development

To extend the A2A client:

1. **Add new API endpoints** in the Mule configuration or demo server
2. **Enhance the UI** by modifying the HTML, CSS, and JavaScript files
3. **Implement additional A2A protocol features** as needed
4. **Add authentication/authorization** for secure agent communication

## License

This project is provided as a demonstration of A2A client capabilities.
