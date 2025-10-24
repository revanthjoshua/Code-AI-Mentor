let conversationActive = false;
let progressLevel = 0;

document.addEventListener('DOMContentLoaded', () => {
    checkAuth();
    setupEventListeners();
    updateCharCount();
});

async function checkAuth() {
    try {
        const response = await fetch('/api/check-auth');
        const data = await response.json();
        
        if (!data.authenticated) {
            window.location.href = '/';
            return;
        }
        
        document.getElementById('userEmail').textContent = data.user.email;
    } catch (error) {
        console.error('Auth check failed:', error);
        window.location.href = '/';
    }
}

function setupEventListeners() {
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    document.getElementById('analyzeBtn').addEventListener('click', () => analyzeCode());
    document.getElementById('clearBtn').addEventListener('click', handleClear);
    document.getElementById('newSessionBtn').addEventListener('click', handleNewSession);
    document.getElementById('codeEditor').addEventListener('input', updateCharCount);
    document.getElementById('sendBtn').addEventListener('click', handleSendMessage);
    document.getElementById('userMessage').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleSendMessage();
    });
    document.getElementById('tryAgainBtn').addEventListener('click', handleTryAgain);
    document.getElementById('finalAnswerBtn').addEventListener('click', handleFinalAnswer);
}

async function handleLogout() {
    try {
        await fetch('/api/logout', { method: 'POST' });
        window.location.href = '/';
    } catch (error) {
        console.error('Logout error:', error);
        alert('Logout failed. Please try again.');
    }
}

function handleClear() {
    if (confirm('Clear all code?')) {
        document.getElementById('codeEditor').value = '';
        updateCharCount();
    }
}

async function handleNewSession() {
    if (!confirm('Start a new session? This will clear the conversation.')) return;
    
    try {
        await fetch('/api/reset-conversation', { method: 'POST' });
        document.getElementById('codeEditor').value = '';
        document.getElementById('aiChat').innerHTML = `
            <div class="welcome-card">
                <div class="welcome-icon">👋</div>
                <h3>Ready for a new challenge!</h3>
                <p>Paste your code and let's start debugging together.</p>
            </div>
        `;
        progressLevel = 0;
        updateProgress(0);
        conversationActive = false;
        updateCharCount();
    } catch (error) {
        console.error('Reset error:', error);
        alert('Failed to reset session.');
    }
}

function handleSendMessage() {
    const message = document.getElementById('userMessage').value.trim();
    if (message) {
        analyzeCode(message);
        document.getElementById('userMessage').value = '';
    }
}

function handleTryAgain() {
    addAIMessage("Great! Show me what you've tried. Paste your updated code above and click 'Analyze Code' again.");
    updateProgress(Math.min(progressLevel + 10, 80));
}

function handleFinalAnswer() {
    analyzeCode(null, true);
}

async function analyzeCode(userMessage = null, requestFinal = false) {
    const code = document.getElementById('codeEditor').value.trim();
    const language = document.getElementById('languageSelect').value;
    
    if (!code) {
        alert('Please paste some code first!');
        return;
    }
    
    showLoading(true);
    
    try {
        const response = await fetch('/api/analyze-code', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                code: code,
                language: language,
                message: userMessage,
                request_final: requestFinal
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            if (!conversationActive) {
                document.getElementById('aiChat').innerHTML = '';
                conversationActive = true;
            }
            
            addAIMessage(data.response, data.is_final);
            
            if (data.is_final) {
                updateProgress(100);
                document.getElementById('progressLabel').textContent = 'Completed!';
            } else {
                progressLevel = Math.min(progressLevel + 20, 80);
                updateProgress(progressLevel);
                document.getElementById('progressLabel').textContent = 'In Progress';
            }
        } else {
            alert('Error: ' + data.message);
        }
    } catch (error) {
        console.error('Analysis error:', error);
        alert('An error occurred. Please try again.');
    } finally {
        showLoading(false);
    }
}

function addAIMessage(message, isFinal = false) {
    const aiChat = document.getElementById('aiChat');
    const messageDiv = document.createElement('div');
    messageDiv.className = isFinal ? 'ai-message final' : 'ai-message';
    
    if (isFinal) {
        messageDiv.innerHTML = `<strong>🎉 Final Solution:</strong><br><br>${formatMessage(message)}`;
    } else {
        messageDiv.innerHTML = formatMessage(message);
    }
    
    aiChat.appendChild(messageDiv);
    aiChat.scrollTop = aiChat.scrollHeight;
}

function formatMessage(message) {
    message = message.replace(/```(\w+)?\n([\s\S]*?)```/g, '<pre><code>$2</code></pre>');
    message = message.replace(/`([^`]+)`/g, '<code>$1</code>');
    message = message.replace(/\n/g, '<br>');
    return message;
}

function updateProgress(percent) {
    document.getElementById('progressBar').style.width = percent + '%';
}

function updateCharCount() {
    const code = document.getElementById('codeEditor').value;
    document.getElementById('charCount').textContent = `${code.length} characters`;
}

function showLoading(show) {
    const overlay = document.getElementById('loadingOverlay');
    if (show) {
        overlay.classList.add('active');
    } else {
        overlay.classList.remove('active');
    }
}