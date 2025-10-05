const http = require('http');
const fs = require('fs');
const path = require('path');
const url = require('url');

// Simple HTTP server to serve the A2A client
const server = http.createServer((req, res) => {
    const parsedUrl = url.parse(req.url, true);
    const pathname = parsedUrl.pathname;

    // CORS headers
    res.setHeader('Access-Control-Allow-Origin', '*');
    res.setHeader('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS');
    res.setHeader('Access-Control-Allow-Headers', 'Content-Type, Authorization');

    if (req.method === 'OPTIONS') {
        res.writeHead(200);
        res.end();
        return;
    }

    // Serve static files
    if (pathname === '/' || pathname === '/index.html') {
        serveFile('src/main/resources/web/index.html', 'text/html', res);
    } else if (pathname.startsWith('/assets/')) {
        const filePath = `src/main/resources/web${pathname}`;
        const ext = path.extname(filePath);
        let contentType = 'text/plain';
        
        if (ext === '.css') contentType = 'text/css';
        else if (ext === '.js') contentType = 'application/javascript';
        
        serveFile(filePath, contentType, res);
    }
    // API endpoints
    else if (pathname === '/api/onboard' && req.method === 'POST') {
        handleOnboard(req, res);
    } else if (pathname === '/api/chat' && req.method === 'POST') {
        handleChat(req, res);
    } else if (pathname === '/api/skills' && req.method === 'GET') {
        handleSkills(req, res, parsedUrl.query);
    } else {
        res.writeHead(404);
        res.end('Not Found');
    }
});

function serveFile(filePath, contentType, res) {
    fs.readFile(filePath, (err, data) => {
        if (err) {
            res.writeHead(404);
            res.end('File not found');
            return;
        }
        res.writeHead(200, { 'Content-Type': contentType });
        res.end(data);
    });
}

function handleOnboard(req, res) {
    let body = '';
    req.on('data', chunk => {
        body += chunk.toString();
    });
    
    req.on('end', async () => {
        try {
            const { url: agentUrl } = JSON.parse(body);
            
            // Simulate onboarding by calling the agent's capabilities endpoint
            console.log(`Attempting to onboard agent: ${agentUrl}`);
            
            try {
                // In a real implementation, you would make an HTTP request to the agent
                // For demo purposes, we'll simulate a successful response
                const mockAgent = {
                    id: generateId(),
                    url: agentUrl,
                    name: `Agent at ${new URL(agentUrl).hostname}`,
                    description: 'A2A compliant agent providing various services',
                    skills: ['data-processing', 'analytics', 'reporting'],
                    capabilities: {
                        name: `Agent at ${new URL(agentUrl).hostname}`,
                        description: 'A2A compliant agent providing various services',
                        skills: ['data-processing', 'analytics', 'reporting'],
                        version: '1.0.0'
                    },
                    onboardedAt: new Date().toISOString()
                };

                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    success: true,
                    agent: mockAgent
                }));
            } catch (error) {
                console.error('Error onboarding agent:', error);
                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    success: false,
                    error: `Failed to onboard agent: ${error.message}`
                }));
            }
        } catch (error) {
            res.writeHead(400, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({
                success: false,
                error: 'Invalid JSON in request body'
            }));
        }
    });
}

function handleChat(req, res) {
    let body = '';
    req.on('data', chunk => {
        body += chunk.toString();
    });
    
    req.on('end', async () => {
        try {
            const { agentUrl, message } = JSON.parse(body);
            
            console.log(`Chat request to ${agentUrl}: ${message}`);
            
            // Simulate A2A compliant chat response
            // In a real implementation, you would make an HTTP request to the agent
            const mockResponses = [
                "I understand your request. Let me process that for you.",
                "Based on the A2A protocol, I can help you with that task.",
                "I've received your message and will provide the requested information.",
                "As an A2A agent, I'm designed to handle various types of requests efficiently.",
                "Thank you for your query. Here's the information you requested."
            ];
            
            const response = mockResponses[Math.floor(Math.random() * mockResponses.length)];
            
            // Simulate some processing time
            setTimeout(() => {
                res.writeHead(200, { 'Content-Type': 'application/json' });
                res.end(JSON.stringify({
                    success: true,
                    response: response,
                    timestamp: new Date().toISOString(),
                    agentUrl: agentUrl
                }));
            }, 1000 + Math.random() * 2000); // 1-3 second delay
            
        } catch (error) {
            res.writeHead(400, { 'Content-Type': 'application/json' });
            res.end(JSON.stringify({
                success: false,
                error: 'Invalid JSON in request body'
            }));
        }
    });
}

function handleSkills(req, res, query) {
    const agentUrl = query.agentUrl;
    
    if (!agentUrl) {
        res.writeHead(400, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({
            success: false,
            error: 'agentUrl parameter is required'
        }));
        return;
    }
    
    console.log(`Skills request for agent: ${agentUrl}`);
    
    // Simulate skills response
    const mockSkills = [
        'data-processing',
        'analytics', 
        'reporting',
        'integration',
        'transformation',
        'validation'
    ];
    
    res.writeHead(200, { 'Content-Type': 'application/json' });
    res.end(JSON.stringify({
        success: true,
        skills: mockSkills,
        agentUrl: agentUrl
    }));
}

function generateId() {
    return Math.random().toString(36).substr(2, 9);
}

const PORT = process.env.PORT || 8081;
server.listen(PORT, () => {
    console.log(`A2A Client Demo Server running on http://localhost:${PORT}`);
    console.log('Open your browser and navigate to the URL above to test the A2A client');
});
