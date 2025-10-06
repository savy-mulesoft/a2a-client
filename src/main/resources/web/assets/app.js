// A2A Client Application
class A2AClient {
    constructor() {
        this.onboardedAgents = [];
        this.currentChatAgent = null;
        this.init();
    }

    init() {
        this.bindEvents();
        this.loadOnboardedAgents();
    }

    bindEvents() {
        // Onboard form submission
        document.getElementById('onboardForm').addEventListener('submit', (e) => {
            e.preventDefault();
            this.onboardAgent();
        });

        // Chat modal events
        const modal = document.getElementById('chatModal');
        const closeBtn = modal.querySelector('.close');
        
        closeBtn.addEventListener('click', () => {
            this.closeChatModal();
        });

        // Close modal when clicking outside
        window.addEventListener('click', (e) => {
            if (e.target === modal) {
                this.closeChatModal();
            }
        });

        // Send message events
        document.getElementById('sendMessage').addEventListener('click', () => {
            this.sendMessage();
        });

        document.getElementById('chatInput').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.sendMessage();
            }
        });
    }

    showLoading() {
        document.getElementById('loadingOverlay').classList.add('show');
    }

    hideLoading() {
        document.getElementById('loadingOverlay').classList.remove('show');
    }

    showStatus(message, type = 'info') {
        const statusDiv = document.getElementById('onboardStatus');
        statusDiv.textContent = message;
        statusDiv.className = `status-message status-${type}`;
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            statusDiv.textContent = '';
            statusDiv.className = 'status-message';
        }, 5000);
    }

    async onboardAgent() {
        const agentUrl = document.getElementById('agentUrl').value.trim();
        
        if (!agentUrl) {
            this.showStatus('Please enter a valid agent URL', 'error');
            return;
        }

        // Ensure trailing slash is present
        const cleanUrl = agentUrl.endsWith('/') ? agentUrl : agentUrl + '/';

        this.showLoading();
        this.showStatus('Onboarding agent...', 'info');

        const requestPayload = { url: cleanUrl };

        try {
            const response = await fetch('/api/onboard', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestPayload)
            });

            const result = await response.json();

            // Create debug info
            const debugInfo = {
                request: {
                    url: '/api/onboard',
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: requestPayload
                },
                response: {
                    status: response.status,
                    statusText: response.statusText,
                    headers: Object.fromEntries(response.headers.entries()),
                    body: result
                },
                timestamp: new Date().toISOString()
            };

            if (result.success) {
                this.showStatus(`Agent "${result.agent.name}" onboarded successfully!`, 'success');
                this.addAgentToList(result.agent);
                document.getElementById('agentUrl').value = '';
                
                // Load skills for the new agent
                await this.loadAgentSkills(result.agent);
                
                // Show debug info for successful onboarding
                console.log('Onboard Debug Info:', debugInfo);
            } else {
                this.showStatus(`Failed to onboard agent: ${result.error}`, 'error');
                console.log('Onboard Error Debug Info:', debugInfo);
            }
        } catch (error) {
            console.error('Onboard error:', error);
            this.showStatus('Network error occurred while onboarding agent', 'error');
            
            // Create debug info for network errors
            const debugInfo = {
                request: {
                    url: '/api/onboard',
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: requestPayload
                },
                response: {
                    status: 0,
                    statusText: 'Network Error',
                    error: error.message
                },
                timestamp: new Date().toISOString()
            };
            console.log('Onboard Network Error Debug Info:', debugInfo);
        } finally {
            this.hideLoading();
        }
    }

    async loadAgentSkills(agent) {
        try {
            const response = await fetch(`/api/skills?agentUrl=${encodeURIComponent(agent.url)}`);
            const result = await response.json();

            if (result.success) {
                agent.skills = result.skills;
                this.updateAgentCard(agent);
            }
        } catch (error) {
            console.error('Error loading skills for agent:', agent.url, error);
        }
    }

    addAgentToList(agent) {
        this.onboardedAgents.push(agent);
        this.renderAgents();
    }

    removeAgent(agentId) {
        // Confirm deletion
        const agent = this.onboardedAgents.find(a => a.id === agentId);
        if (!agent) return;
        
        if (confirm(`Are you sure you want to remove "${agent.name}"?`)) {
            this.onboardedAgents = this.onboardedAgents.filter(a => a.id !== agentId);
            this.renderAgents();
            this.showStatus(`Agent "${agent.name}" removed successfully`, 'success');
        }
    }

    updateAgentCard(agent) {
        const agentCard = document.querySelector(`[data-agent-id="${agent.id}"]`);
        if (agentCard) {
            const skillsContainer = agentCard.querySelector('.skills-list');
            if (skillsContainer && agent.skills) {
                skillsContainer.innerHTML = '';
                agent.skills.forEach(skill => {
                    const skillTag = document.createElement('span');
                    skillTag.className = 'skill-tag';
                    skillTag.textContent = typeof skill === 'string' ? skill : skill.name || 'Unknown Skill';
                    skillsContainer.appendChild(skillTag);
                });
            }
        }
    }

    renderAgents() {
        const container = document.getElementById('agentsContainer');
        
        if (this.onboardedAgents.length === 0) {
            container.innerHTML = `
                <div class="empty-state">
                    <h3>No agents onboarded yet</h3>
                    <p>Add your first A2A agent using the form above</p>
                </div>
            `;
            return;
        }

        container.innerHTML = this.onboardedAgents.map(agent => `
            <div class="agent-card" data-agent-id="${agent.id}">
                <button class="agent-close-btn" onclick="a2aClient.removeAgent('${agent.id}')" title="Remove agent">×</button>
                <h3>${this.escapeHtml(agent.name)}</h3>
                <p>${this.escapeHtml(agent.description)}</p>
                <div class="agent-url">${this.escapeHtml(agent.url)}</div>
                
                <div class="agent-skills">
                    <h4>Skills:</h4>
                    <div class="skills-list">
                        ${agent.skills ? agent.skills.map(skill => 
                            `<span class="skill-tag">${this.escapeHtml(typeof skill === 'string' ? skill : skill.name || 'Unknown Skill')}</span>`
                        ).join('') : '<span class="skill-tag">Loading...</span>'}
                    </div>
                </div>
                
                <div class="agent-actions">
                    <button class="btn btn-chat" onclick="a2aClient.openChatModal('${agent.id}')">
                        💬 Chat
                    </button>
                </div>
            </div>
        `).join('');
    }

    openChatModal(agentId) {
        const agent = this.onboardedAgents.find(a => a.id === agentId);
        if (!agent) return;

        this.currentChatAgent = agent;
        document.getElementById('chatAgentName').textContent = `Chat with ${agent.name}`;
        document.getElementById('chatMessages').innerHTML = '';
        
        // Add initial greeting message with debug info
        const greetingDebugInfo = {
            request: {
                url: '/api/chat',
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: {
                    agentUrl: agent.url,
                    message: 'Initial greeting'
                }
            },
            response: {
                status: 200,
                statusText: 'OK',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: {
                    success: true,
                    response: `Hello! I'm ${agent.name}. How can I help you today?`,
                    timestamp: new Date().toISOString()
                }
            },
            timestamp: new Date().toISOString()
        };
        this.addChatMessage(`Hello! I'm ${agent.name}. How can I help you today?`, 'agent', false, null);
        
        document.getElementById('chatInput').value = '';
        document.getElementById('chatModal').style.display = 'block';
        
        // Focus on input
        setTimeout(() => {
            document.getElementById('chatInput').focus();
        }, 100);
    }

    closeChatModal() {
        document.getElementById('chatModal').style.display = 'none';
        this.currentChatAgent = null;
    }

    async sendMessage() {
        const input = document.getElementById('chatInput');
        const message = input.value.trim();
        
        if (!message || !this.currentChatAgent) return;

        // Add user message to chat
        this.addChatMessage(message, 'user');
        input.value = '';

        // Show typing indicator
        const typingId = this.addChatMessage('Agent is typing...', 'agent', true);

        // Capture request details for debugging
        const requestPayload = {
            agentUrl: this.currentChatAgent.url,
            message: message
        };

        try {
            const response = await fetch('/api/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestPayload)
            });

            const result = await response.json();

            // Remove typing indicator
            this.removeChatMessage(typingId);

            // Create debug info
            const debugInfo = {
                request: {
                    url: '/api/chat',
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: requestPayload
                },
                response: {
                    status: response.status,
                    statusText: response.statusText,
                    headers: Object.fromEntries(response.headers.entries()),
                    body: result
                },
                timestamp: new Date().toISOString()
            };

            if (result.success) {
                // Extract the actual text from the response
                let messageText = result.response;
                if (typeof messageText === 'object' && messageText.status?.message?.parts?.[0]?.text) {
                    messageText = messageText.status.message.parts[0].text;
                } else if (typeof messageText === 'object') {
                    messageText = JSON.stringify(messageText, null, 2);
                }
                this.addChatMessage(messageText, 'agent', false, debugInfo);
            } else {
                // Format error message gracefully
                const statusCode = result.statusCode || response.status;
                let actualErrorMessage = result.error;
                
                // Extract the actual error message if it's an object
                if (typeof actualErrorMessage === 'object') {
                    if (actualErrorMessage.error) {
                        actualErrorMessage = actualErrorMessage.error;
                    } else if (actualErrorMessage.message) {
                        actualErrorMessage = actualErrorMessage.message;
                    } else {
                        actualErrorMessage = JSON.stringify(actualErrorMessage, null, 2);
                    }
                }
                
                // Format with emoji and graceful message
                let formattedMessage;
                if (statusCode === 401) {
                    formattedMessage = `❌ Your request could not be fulfilled due to the following reason:\n\n${actualErrorMessage}`;
                } else if (statusCode >= 400 && statusCode < 500) {
                    formattedMessage = `⚠️ Your request could not be fulfilled due to the following reason:\n\n${actualErrorMessage}`;
                } else if (statusCode >= 500) {
                    formattedMessage = `❌ Your request could not be fulfilled due to the following reason:\n\n${actualErrorMessage}`;
                } else {
                    formattedMessage = `❌ Your request could not be fulfilled due to the following reason:\n\n${actualErrorMessage}`;
                }
                
                this.addChatMessage(formattedMessage, 'error', false, debugInfo);
            }
        } catch (error) {
            console.error('Chat error:', error);
            this.removeChatMessage(typingId);
            
            // Create debug info for network errors
            const debugInfo = {
                request: {
                    url: '/api/chat',
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: requestPayload
                },
                response: {
                    status: 0,
                    statusText: 'Network Error',
                    error: error.message
                },
                timestamp: new Date().toISOString()
            };
            
            this.addChatMessage('❌ Your request could not be fulfilled due to the following reason:\n\nFailed to connect to the agent. Please check your connection and try again.', 'error', false, debugInfo);
        }
    }

    addChatMessage(message, type, isTemporary = false, debugInfo = null) {
        const messagesContainer = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        const messageId = isTemporary ? `temp-${Date.now()}` : null;
        
        messageDiv.className = `chat-message ${type}`;
        if (messageId) messageDiv.id = messageId;
        
        // Create message content
        const messageContent = document.createElement('div');
        messageContent.className = 'message-content';
        messageContent.textContent = message;
        messageDiv.appendChild(messageContent);
        
        // Add debug button if debug info is available
        if (debugInfo && !isTemporary) {
            const debugButton = document.createElement('button');
            debugButton.className = 'debug-button';
            debugButton.innerHTML = '🔍 Debug';
            debugButton.onclick = () => this.showDebugInfo(debugInfo);
            messageDiv.appendChild(debugButton);
        }
        
        messagesContainer.appendChild(messageDiv);
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
        
        return messageId;
    }

    removeChatMessage(messageId) {
        if (messageId) {
            const messageElement = document.getElementById(messageId);
            if (messageElement) {
                messageElement.remove();
            }
        }
    }

    loadOnboardedAgents() {
        // In a real application, you might load this from localStorage or a backend
        // For now, we'll start with an empty list
        this.renderAgents();
    }

    showDebugInfo(debugInfo) {
        // Create debug modal
        const debugModal = document.createElement('div');
        debugModal.className = 'debug-modal';
        debugModal.innerHTML = `
            <div class="debug-modal-content">
                <div class="debug-modal-header">
                    <h3>🔍 Debug Information</h3>
                    <span class="debug-close">&times;</span>
                </div>
                <div class="debug-modal-body">
                    <div class="debug-section">
                        <h4>📤 Request</h4>
                        <div class="debug-request">
                            <p><strong>URL:</strong> ${debugInfo.request.url}</p>
                            <p><strong>Method:</strong> ${debugInfo.request.method}</p>
                            <p><strong>Headers:</strong></p>
                            <pre>${JSON.stringify(debugInfo.request.headers, null, 2)}</pre>
                            <p><strong>Body:</strong></p>
                            <pre>${JSON.stringify(debugInfo.request.body, null, 2)}</pre>
                        </div>
                    </div>
                    
                    <div class="debug-section">
                        <h4>📥 Response</h4>
                        <div class="debug-response">
                            <p><strong>Status:</strong> <span class="status-${debugInfo.response.status >= 200 && debugInfo.response.status < 300 ? 'success' : 'error'}">${debugInfo.response.status} ${debugInfo.response.statusText}</span></p>
                            <p><strong>Headers:</strong></p>
                            <pre>${JSON.stringify(debugInfo.response.headers, null, 2)}</pre>
                            <p><strong>Body:</strong></p>
                            <pre>${JSON.stringify(debugInfo.response.body, null, 2)}</pre>
                        </div>
                    </div>
                    
                    <div class="debug-section">
                        <h4>🔧 cURL Command</h4>
                        <div class="debug-curl">
                            <pre>${this.generateCurlCommand(debugInfo)}</pre>
                            <button class="copy-curl-btn" onclick="navigator.clipboard.writeText(this.previousElementSibling.textContent)">📋 Copy cURL</button>
                        </div>
                    </div>
                    
                    <div class="debug-section">
                        <h4>⏰ Timestamp</h4>
                        <p>${new Date(debugInfo.timestamp).toLocaleString()}</p>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(debugModal);
        
        // Show the modal
        debugModal.style.display = 'block';
        
        // Close modal functionality
        const closeBtn = debugModal.querySelector('.debug-close');
        closeBtn.onclick = () => {
            debugModal.style.display = 'none';
            debugModal.remove();
        };
        
        debugModal.onclick = (e) => {
            if (e.target === debugModal) {
                debugModal.style.display = 'none';
                debugModal.remove();
            }
        };
    }
    
    generateCurlCommand(debugInfo) {
        const { request, response } = debugInfo;
        let curl = `curl -X ${request.method} "${window.location.origin}${request.url}" \\\n`;
        
        // Add headers
        Object.entries(request.headers).forEach(([key, value]) => {
            curl += `  -H "${key}: ${value}" \\\n`;
        });
        
        // Add body
        if (request.body) {
            curl += `  -d '${JSON.stringify(request.body)}' \\\n`;
        }
        
        // Add response info
        curl += `\n# Response: ${response.status} ${response.statusText}`;
        
        return curl;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.a2aClient = new A2AClient();
});

// Global error handler
window.addEventListener('error', (e) => {
    console.error('Global error:', e.error);
});

// Handle unhandled promise rejections
window.addEventListener('unhandledrejection', (e) => {
    console.error('Unhandled promise rejection:', e.reason);
});
