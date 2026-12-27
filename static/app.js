/**
 * Shehr AI (شہر) — Frontend Application Logic
 */

document.addEventListener('DOMContentLoaded', () => {
  const chatStream = document.getElementById('chat-stream');
  const userInput = document.getElementById('user-input');
  const btnSend = document.getElementById('btn-send');
  const btnReset = document.getElementById('btn-reset');
  const cityCarousel = document.getElementById('city-carousel');
  const welcomeHero = document.getElementById('welcome-hero');

  let isGenerating = false;
  // This chat lives only in this page. It is sent with each question so the guide can follow along.
  let conversation = [];
  const MAX_HISTORY = 20;
  let currentChat = 0;
  let synth = window.speechSynthesis;
  let activeUtterance = null;

  // Initialize marked.js parser
  if (typeof marked !== 'undefined') {
    marked.setOptions({ breaks: true, gfm: true });
  }

  // The answer comes from an AI, so its HTML is cleaned before it is shown. Without both libraries
  // (for example if the CDN is blocked) it is shown as plain text.
  function renderMarkdown(target, text) {
    if (typeof marked !== 'undefined' && typeof DOMPurify !== 'undefined') {
      target.innerHTML = DOMPurify.sanitize(marked.parse(text));
    } else {
      target.style.whiteSpace = 'pre-wrap';
      target.textContent = text;
    }
  }

  // 1. Fetch & Populate Featured Cities
  async function loadCityCards() {
    try {
      const response = await fetch('/api/cities');
      if (!response.ok) return;
      const cities = await response.json();

      cityCarousel.innerHTML = '';
      cities.forEach((city) => {
        const card = document.createElement('button');
        card.type = 'button';
        card.className = 'city-card';
        card.innerHTML = `
          <div class="city-card-top">
            <span class="city-icon">${city.icon}</span>
            <span class="city-badge">${city.badge}</span>
          </div>
          <div class="city-name-group">
            <span class="city-card-name">${city.name}</span>
            <span class="city-card-urdu">${city.urdu}</span>
          </div>
          <p class="city-card-desc">${city.description}</p>
        `;
        card.addEventListener('click', () => {
          triggerPrompt(city.prompt);
        });
        cityCarousel.appendChild(card);
      });
    } catch (err) {
      console.warn('Could not load city cards:', err);
    }
  }

  // 2. Chat Message Rendering
  function appendMessage(role, rawContent) {
    // Hide welcome hero on first message
    if (welcomeHero && welcomeHero.parentNode) {
      welcomeHero.style.display = 'none';
    }

    const row = document.createElement('div');
    row.className = `message-row ${role}`;

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = role === 'user' ? '👤' : '🕌';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble';

    if (role === 'user') {
      bubble.textContent = rawContent;
    } else {
      // Parse markdown for model output
      renderMarkdown(bubble, rawContent);

      // Add Action Bar (Copy & Text-to-Speech)
      const actions = document.createElement('div');
      actions.className = 'bubble-actions';

      // Copy button
      const btnCopy = document.createElement('button');
      btnCopy.className = 'action-btn';
      btnCopy.innerHTML = `
        <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
          <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
        </svg>
        <span>Copy</span>
      `;
      btnCopy.addEventListener('click', () => {
        navigator.clipboard.writeText(rawContent).then(() => {
          btnCopy.innerHTML = `<span>✓ Copied</span>`;
          setTimeout(() => {
            btnCopy.innerHTML = `
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <rect x="9" y="9" width="13" height="13" rx="2" ry="2"></rect>
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"></path>
              </svg>
              <span>Copy</span>
            `;
          }, 2000);
        });
      });

      // Text-to-Speech (TTS) button
      if (synth) {
        const btnAudio = document.createElement('button');
        btnAudio.className = 'action-btn';
        btnAudio.innerHTML = `
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polygon points="11 5 6 9 2 9 2 15 6 15 11 19 11 5"></polygon>
            <path d="M19.07 4.93a10 10 0 0 1 0 14.14M15.54 8.46a5 5 0 0 1 0 7.07"></path>
          </svg>
          <span>Listen</span>
        `;
        btnAudio.addEventListener('click', () => {
          if (synth.speaking) {
            synth.cancel();
            btnAudio.classList.remove('active');
            btnAudio.querySelector('span').textContent = 'Listen';
            return;
          }

          // Strip markdown for speech synthesis
          const cleanText = rawContent.replace(/[*#`_\[\]()]/g, '');
          activeUtterance = new SpeechSynthesisUtterance(cleanText);
          activeUtterance.rate = 1.0;
          activeUtterance.pitch = 1.0;

          activeUtterance.onstart = () => {
            btnAudio.classList.add('active');
            btnAudio.querySelector('span').textContent = 'Stop';
          };
          activeUtterance.onend = () => {
            btnAudio.classList.remove('active');
            btnAudio.querySelector('span').textContent = 'Listen';
          };
          activeUtterance.onerror = () => {
            btnAudio.classList.remove('active');
            btnAudio.querySelector('span').textContent = 'Listen';
          };

          synth.speak(activeUtterance);
        });
        actions.appendChild(btnAudio);
      }

      actions.appendChild(btnCopy);
      bubble.appendChild(actions);
    }

    row.appendChild(avatar);
    row.appendChild(bubble);
    chatStream.appendChild(row);
    scrollToBottom();
    return row;
  }

  // 3. Typing Indicator
  function showTypingIndicator() {
    const row = document.createElement('div');
    row.id = 'typing-row';
    row.className = 'message-row model';

    const avatar = document.createElement('div');
    avatar.className = 'message-avatar';
    avatar.textContent = '🕌';

    const bubble = document.createElement('div');
    bubble.className = 'message-bubble typing-indicator';
    bubble.innerHTML = `
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
      <div class="typing-dot"></div>
    `;

    row.appendChild(avatar);
    row.appendChild(bubble);
    chatStream.appendChild(row);
    scrollToBottom();
  }

  function removeTypingIndicator() {
    const typing = document.getElementById('typing-row');
    if (typing) {
      typing.remove();
    }
  }

  function scrollToBottom() {
    chatStream.scrollTop = chatStream.scrollHeight;
  }

  // 4. Send Message Handler
  async function handleSend() {
    const text = userInput.value.trim();
    if (!text || isGenerating) return;

    triggerPrompt(text);
  }

  async function triggerPrompt(question) {
    if (isGenerating) return;

    userInput.value = '';
    userInput.style.height = 'auto';

    const chatId = currentChat;
    appendMessage('user', question);
    showTypingIndicator();
    isGenerating = true;
    btnSend.disabled = true;

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: question, history: conversation.slice(-MAX_HISTORY) }),
      });

      removeTypingIndicator();

      if (!response.ok) {
        const errorData = await response.json().catch(() => ({}));
        const detail = typeof errorData.detail === 'string' ? errorData.detail : 'That question could not be sent.';
        appendMessage('model', `❌ ${detail}`);
        return;
      }

      const data = await response.json();
      if (chatId !== currentChat) return; // the chat was reset while waiting
      conversation.push({ role: 'user', text: question }, { role: 'model', text: data.answer });
      appendMessage('model', data.answer);
    } catch (err) {
      removeTypingIndicator();
      appendMessage('model', `❌ Network error: Could not reach the Shehr AI server (${err.message}).`);
    } finally {
      isGenerating = false;
      btnSend.disabled = false;
      userInput.focus();
    }
  }

  // 5. Reset Conversation
  btnReset.addEventListener('click', () => {
    if (synth && synth.speaking) synth.cancel();
    conversation = [];
    currentChat += 1;

    // Clear messages and restore welcome hero
    chatStream.innerHTML = '';
    if (welcomeHero) {
      welcomeHero.style.display = 'flex';
      chatStream.appendChild(welcomeHero);
    }
  });

  // 6. UI Events & Auto-expanding Textarea
  btnSend.addEventListener('click', handleSend);

  userInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  });

  userInput.addEventListener('input', () => {
    userInput.style.height = 'auto';
    userInput.style.height = Math.min(userInput.scrollHeight, 140) + 'px';
  });

  // Suggested Chip buttons in Welcome Hero
  document.querySelectorAll('.chip-btn').forEach((chip) => {
    chip.addEventListener('click', () => {
      const q = chip.getAttribute('data-query');
      if (q) triggerPrompt(q);
    });
  });

  // Initialize
  loadCityCards();
});
