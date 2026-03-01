// ReAct Agent Console - Frontend Logic

let isThinking = false;
let thinkingEl = null;

function setInput(text) {
  const input = document.getElementById('user-input');
  input.value = text;
  input.focus();
  autoResize(input);
}

function autoResize(el) {
  el.style.height = 'auto';
  el.style.height = Math.min(el.scrollHeight, 120) + 'px';
}

document.getElementById('user-input').addEventListener('input', function() {
  autoResize(this);
});

document.getElementById('user-input').addEventListener('keydown', function(e) {
  if (e.key === 'Enter' && !e.shiftKey) {
    e.preventDefault();
    sendMessage();
  }
});

function getTime() {
  return new Date().toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' });
}

function setStatus(state) {
  const dot = document.getElementById('status-dot');
  const text = document.getElementById('status-text');
  dot.className = `status-dot ${state}`;
  text.textContent = state.toUpperCase();
}

function setStepActive(n) {
  for (let i = 1; i <= 5; i++) {
    const el = document.getElementById(`step-${i}`);
    el.className = 'step-item ' + (i < n ? 'done' : i === n ? 'active' : '');
  }
}

function resetSteps() {
  for (let i = 1; i <= 5; i++) {
    document.getElementById(`step-${i}`).className = 'step-item';
  }
}

function appendMessage(role, content, weatherData = null, traces = []) {
  const chatArea = document.getElementById('chat-area');
  const emptyState = document.getElementById('empty-state');
  if (emptyState) emptyState.remove();

  const msg = document.createElement('div');
  msg.className = 'message';

  const avatar = document.createElement('div');
  avatar.className = `msg-avatar ${role}`;
  avatar.textContent = role === 'user' ? '👤' : '⬡';

  const body = document.createElement('div');
  body.className = 'msg-content';

  const header = document.createElement('div');
  header.className = 'msg-header';
  header.innerHTML = `<span class="msg-role ${role}">${role === 'user' ? 'YOU' : 'AGENT'}</span><span class="msg-time">${getTime()}</span>`;

  const msgBody = document.createElement('div');
  msgBody.className = 'msg-body';
  msgBody.textContent = content;

  body.appendChild(header);
  body.appendChild(msgBody);

  // Render traces
  traces.forEach(trace => {
    const block = document.createElement('div');
    block.className = 'trace-block';
    const isOpen = trace.type === 'thought';
    block.innerHTML = `
      <div class="trace-header" onclick="toggleTrace(this)">
        <span class="trace-tag ${trace.type}">${trace.type}</span>
        <span class="trace-title">${trace.title}</span>
        <span class="trace-toggle ${isOpen ? 'open' : ''}">▾</span>
      </div>
      <div class="trace-body ${isOpen ? 'open' : ''}">${escapeHtml(trace.content)}</div>
    `;
    body.appendChild(block);
  });

  // Render weather card
  if (weatherData) {
    const icon = getWeatherIcon(weatherData.weather);
    const card = document.createElement('div');
    card.className = 'weather-card';
    card.innerHTML = `
      <div class="weather-icon">${icon}</div>
      <div class="weather-info">
        <div class="weather-loc">${weatherData.location}</div>
        <div class="weather-desc">${weatherData.weather}</div>
        <div class="weather-stats">
          <div class="weather-stat">
            <div class="weather-stat-val">${Math.round(weatherData.temperature)}°C</div>
            <div class="weather-stat-label">TEMPERATURE</div>
          </div>
          <div class="weather-stat">
            <div class="weather-stat-val">${weatherData.humidity}%</div>
            <div class="weather-stat-label">HUMIDITY</div>
          </div>
        </div>
      </div>
    `;
    body.appendChild(card);
  }

  msg.appendChild(avatar);
  msg.appendChild(body);
  chatArea.appendChild(msg);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function escapeHtml(text) {
  const div = document.createElement('div');
  div.textContent = text;
  return div.innerHTML;
}

function toggleTrace(header) {
  const body = header.nextElementSibling;
  const toggle = header.querySelector('.trace-toggle');
  body.classList.toggle('open');
  toggle.classList.toggle('open');
}

function getWeatherIcon(desc) {
  desc = desc.toLowerCase();
  if (desc.includes('clear') || desc.includes('sunny')) return '☀️';
  if (desc.includes('cloud')) return '☁️';
  if (desc.includes('rain') || desc.includes('drizzle')) return '🌧️';
  if (desc.includes('thunder') || desc.includes('storm')) return '⛈️';
  if (desc.includes('snow')) return '❄️';
  if (desc.includes('mist') || desc.includes('fog') || desc.includes('haze')) return '🌫️';
  if (desc.includes('wind')) return '💨';
  return '🌤️';
}

function showThinking() {
  const chatArea = document.getElementById('chat-area');
  const emptyState = document.getElementById('empty-state');
  if (emptyState) emptyState.remove();

  thinkingEl = document.createElement('div');
  thinkingEl.className = 'thinking-msg';
  thinkingEl.innerHTML = `
    <div class="msg-avatar agent">⬡</div>
    <div class="msg-content">
      <div class="thinking-dots">
        <span></span><span></span><span></span>
      </div>
      <span class="thinking-label" id="thinking-label">Agent reasoning...</span>
    </div>
  `;
  chatArea.appendChild(thinkingEl);
  chatArea.scrollTop = chatArea.scrollHeight;
}

function updateThinkingLabel(text) {
  const label = document.getElementById('thinking-label');
  if (label) label.textContent = text;
}

function hideThinking() {
  if (thinkingEl) {
    thinkingEl.remove();
    thinkingEl = null;
  }
}

function highlightTool(toolId) {
  document.querySelectorAll('.tool-card').forEach(c => c.classList.remove('active'));
  if (toolId) document.getElementById(toolId)?.classList.add('active');
}

async function sendMessage() {
  if (isThinking) return;
  const input = document.getElementById('user-input');
  const query = input.value.trim();
  if (!query) return;

  isThinking = true;
  document.getElementById('send-btn').disabled = true;
  input.value = '';
  input.style.height = 'auto';

  appendMessage('user', query);
  setStatus('thinking');
  resetSteps();
  setStepActive(1);
  showThinking();

  // Simulate step 2 (reasoning)
  await delay(600);
  setStepActive(2);
  updateThinkingLabel('Selecting tool...');

  try {
    // Call the Flask backend API
    const response = await fetch('/invoke', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ input: query })
    });

    if (!response.ok) {
      throw new Error(`Server error ${response.status}`);
    }

    const data = await response.json();

    setStepActive(3);
    highlightTool(data.tool_used === 'weather' ? 'tool-weather' : 'tool-search');
    updateThinkingLabel('Processing observation...');
    await delay(400);

    setStepActive(4);
    await delay(400);
    setStepActive(5);

    hideThinking();

    const traces = data.intermediate_steps?.map(step => ({
      type: step.type,
      title: step.title,
      content: step.content
    })) || [];

    appendMessage('agent', data.output, data.weather_data, traces);
    highlightTool(null);

  } catch (err) {
    console.error('Error:', err);
    hideThinking();
    highlightTool(null);
    
    const errorMsg = `Error: ${err.message}. Make sure the Flask backend is running on http://localhost:8000`;
    appendMessage('agent', errorMsg);
  }

  setStatus('idle');
  isThinking = false;
  document.getElementById('send-btn').disabled = false;
}

function delay(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}