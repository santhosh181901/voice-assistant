document.addEventListener('DOMContentLoaded', () => {
    const micBtn = document.getElementById('mic-btn');
    const listeningStatus = document.getElementById('listening-status');
    const commandForm = document.getElementById('command-form');
    const commandInput = document.getElementById('command-input');
    const logContainer = document.getElementById('conversation-log');
    const clearLogBtn = document.getElementById('clear-log-btn');
    
    const geminiStatusEl = document.getElementById('gemini-status');
    const weatherBox = document.getElementById('weather-box');
    const weatherCity = document.getElementById('weather-city');
    const weatherDesc = document.getElementById('weather-desc');
    const reminderList = document.getElementById('reminder-list');
    const customCmdList = document.getElementById('custom-cmd-list');

    const addCmdBtn = document.getElementById('add-cmd-btn');
    const customCmdModal = document.getElementById('custom-cmd-modal');
    const closeModalBtn = document.getElementById('close-modal-btn');
    const newCustomCmdForm = document.getElementById('new-custom-cmd-form');

    let isListening = false;
    let webSpeechRecognizer = null;

    // Initialize Web Speech Recognition if available in browser
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (SpeechRecognition) {
        webSpeechRecognizer = new SpeechRecognition();
        webSpeechRecognizer.continuous = false;
        webSpeechRecognizer.interimResults = false;
        webSpeechRecognizer.lang = 'en-US';

        webSpeechRecognizer.onstart = () => {
            isListening = true;
            micBtn.classList.add('listening');
            listeningStatus.textContent = 'Listening to your voice... Speak now!';
        };

        webSpeechRecognizer.onresult = (event) => {
            const transcript = event.results[0][0].transcript;
            listeningStatus.textContent = `Recognized: "${transcript}"`;
            sendCommand(transcript);
        };

        webSpeechRecognizer.onerror = (event) => {
            isListening = false;
            micBtn.classList.remove('listening');
            listeningStatus.textContent = 'Speech recognition error. Please try again.';
        };

        webSpeechRecognizer.onend = () => {
            isListening = false;
            micBtn.classList.remove('listening');
            listeningStatus.textContent = 'Tap microphone to speak';
        };
    }

    micBtn.addEventListener('click', () => {
        if (!webSpeechRecognizer) {
            alert('Browser speech recognition is not supported in this browser. Please use Chrome/Edge.');
            return;
        }

        if (isListening) {
            webSpeechRecognizer.stop();
        } else {
            webSpeechRecognizer.start();
        }
    });

    // Handle Form Submit
    commandForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const text = commandInput.value.strip ? commandInput.value.strip() : commandInput.value.trim();
        if (text) {
            sendCommand(text);
            commandInput.value = '';
        }
    });

    // Quick prompt buttons
    document.querySelectorAll('.tag-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const cmd = btn.getAttribute('data-cmd');
            if (cmd) sendCommand(cmd);
        });
    });

    clearLogBtn.addEventListener('click', () => {
        logContainer.innerHTML = '';
    });

    // Speak response using browser SpeechSynthesis
    function speakText(text) {
        if ('speechSynthesis' in window && text) {
            window.speechSynthesis.cancel();
            const utterance = new SpeechSynthesisUtterance(text);
            utterance.rate = 1.0;
            window.speechSynthesis.speak(utterance);
        }
    }

    // Send Command to Backend API
    async function sendCommand(commandText) {
        appendLog('user', commandText);

        try {
            const res = await fetch('/api/command', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ command: commandText })
            });
            const data = await res.json();

            const responseText = data.response || 'Command executed.';
            const intent = data.intent || 'UNKNOWN';

            appendLog('assistant', responseText, intent);
            speakText(responseText);
            fetchStatusAndReminders();
        } catch (err) {
            appendLog('assistant', 'Error communicating with assistant backend.');
        }
    }

    function appendLog(speaker, text, intent = null) {
        const entry = document.createElement('div');
        entry.className = `log-entry ${speaker}`;

        const speakerLabel = speaker === 'user' ? 'You' : 'Assistant';
        let intentHtml = intent ? `<span class="intent-badge">${intent}</span>` : '';

        entry.innerHTML = `
            <div class="speaker">${speakerLabel} ${intentHtml}</div>
            <div class="message">${escapeHtml(text)}</div>
        `;

        logContainer.appendChild(entry);
        logContainer.scrollTop = logContainer.scrollHeight;
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    // Fetch System Status, Weather, Reminders, and Custom Commands
    async function fetchStatusAndReminders() {
        try {
            const statusRes = await fetch('/api/status');
            const statusData = await statusRes.json();

            geminiStatusEl.textContent = statusData.gemini_enabled ? 'Connected' : 'Offline / Demo';
            geminiStatusEl.style.color = statusData.gemini_enabled ? '#10b981' : '#f59e0b';

            // Reminders
            renderReminders(statusData.active_reminders || []);

            // Custom commands
            const cmdRes = await fetch('/api/custom-commands');
            const cmdData = await cmdRes.json();
            renderCustomCommands(cmdData.commands || []);

            // Weather
            const weatherRes = await fetch('/api/weather?city=New%20York');
            const weatherData = await weatherRes.json();
            weatherCity.textContent = weatherData.city || 'New York';
            weatherDesc.textContent = weatherData.weather || '';

        } catch (err) {
            console.error('Failed to fetch dashboard data:', err);
        }
    }

    function renderReminders(reminders) {
        if (!reminders.length) {
            reminderList.innerHTML = '<div class="empty-state">No active reminders</div>';
            return;
        }
        reminderList.innerHTML = reminders.map(r => `
            <div class="reminder-item">
                <span>🔔 ${escapeHtml(r.task)}</span>
                <span style="color: var(--text-dim); font-size: 0.75rem;">${r.seconds}s (${r.status})</span>
            </div>
        `).join('');
    }

    function renderCustomCommands(commands) {
        if (!commands.length) {
            customCmdList.innerHTML = '<div class="empty-state">No custom commands</div>';
            return;
        }
        customCmdList.innerHTML = commands.map(c => `
            <div class="custom-cmd-item">
                <strong>"${escapeHtml(c.trigger)}"</strong>
                <span style="color: var(--accent);">${escapeHtml(c.action)}</span>
            </div>
        `).join('');
    }

    // Modal Events
    addCmdBtn.addEventListener('click', () => {
        customCmdModal.style.display = 'flex';
    });
    closeModalBtn.addEventListener('click', () => {
        customCmdModal.style.display = 'none';
    });

    newCustomCmdForm.addEventListener('submit', async (e) => {
        e.preventDefault();
        const trigger = document.getElementById('cmd-trigger').value;
        const action = document.getElementById('cmd-action').value;
        const target = document.getElementById('cmd-target').value;
        const response = document.getElementById('cmd-response').value;

        try {
            await fetch('/api/custom-commands', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ trigger, action, target, response })
            });
            customCmdModal.style.display = 'none';
            newCustomCmdForm.reset();
            fetchStatusAndReminders();
        } catch (err) {
            alert('Failed to save custom command.');
        }
    });

    // Initial load
    fetchStatusAndReminders();
});
