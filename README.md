# A2A Client - Agent-to-Agent Communication Interface

A comprehensive web-based client for onboarding and interacting with A2A (Agent-to-Agent) compliant agents.

## Features

- **Agent Onboarding**: Add A2A agents by providing their URL endpoints
- **Skills Discovery**: Automatically discover and display agent capabilities
- **Real-time Chat**: Interactive chat interface with onboarded agents
- **Agent Management**: Visual cards showing agent information and status
- **A2A Protocol Compliance**: Follows A2A communication standards

## Quick Start

### Option 1: Python Demo Server (Recommended)

1. **Start the server:**
   ```bash
   python3 demo-server.py
   ```

2. **Open your browser:**
   Navigate to `http://localhost:8081`

### Option 2: Mule Runtime (Advanced)

The project includes a complete Mule 4 application with the following components:

- **Mule Configuration**: `src/main/mule/a2a-client.xml`
- **Dependencies**: Configured in `pom.xml`
- **Web Assets**: Located in `src/main/resources/web/`

## How to Use

### 1. Onboard an A2A Agent

1. Enter the agent URL in the input field (e.g., `https://a2a-erp-gateway-fomag7.j1peng.usa-e2.cloudhub.io/external-azure-fins/`)
2. Click "Go - Onboard Agent"
3. The system will:
   - Call the agent's `/capabilities` endpoint
   - Retrieve agent information and skills
   - Create a new agent card

### 2. View Agent Information

Each onboarded agent displays:
- **Agent Name**: Derived from the hostname or provided by the agent
- **Description**: Agent's purpose and capabilities
- **URL**: The agent's endpoint
- **Skills**: List of available capabilities (e.g., data-processing, analytics, reporting)

### 3. Chat with Agents

1. Click the "💬 Chat" button on any agent card
2. A chat modal will open
3. Type your message and press Enter or click "Send"
4. The system sends A2A compliant requests to the agent
5. Responses are displayed in the chat interface

## A2A Protocol Implementation

### Onboarding Flow

```
Client → Agent: GET /capabilities
Agent → Client: {
  "name": "Agent Name",
  "description": "Agent description",
  "skills": ["skill1", "skill2"],
  "version": "1.0.0"
}
```

### Chat Flow

```
Client → Agent: POST /chat
{
  "message": "User message",
  "timestamp": "2023-10-02T21:18:00Z",
  "requestId": "unique-id",
  "clientInfo": {
    "name": "A2A Client",
    "version": "1.0.0"
  }
}

Agent → Client: {
  "response": "Agent response",
  "timestamp": "2023-10-02T21:18:01Z"
}
```

### Skills Discovery

```
Client → Agent: GET /skills
Agent → Client: {
  "skills": ["data-processing", "analytics", "reporting"]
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
