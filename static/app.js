function addMsg(text, who='bot') {
  const box = document.getElementById('chat-box');
  const div = document.createElement('div');
  div.className = 'msg ' + who;
  div.innerHTML = text;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
}

async function sendMessage() {
  const input = document.getElementById('chat-input');
  const text = input.value.trim();
  if (!text) return;
  addMsg(text, 'user');
  input.value = '';
  try {
    const res = await fetch('/api/chat', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({message: text})
    });
    const data = await res.json();
    addMsg(data.reply || 'Sorry, I did not understand.', 'bot');
  } catch (e) {
    addMsg('Network error. Please try again later.', 'bot');
  }
}

window.addEventListener('DOMContentLoaded', () => {
  const btn = document.getElementById('chat-send');
  const input = document.getElementById('chat-input');
  if (btn && input) {
    btn.addEventListener('click', sendMessage);
    input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') sendMessage();
    });
  }
});
