// 页面UI控制
function toggleMeaning(show) {
  document.querySelectorAll('.word-meaning').forEach(div => {
    div.style.display = show ? 'block' : 'none';
  });
}

function showFloatingComposeButton() {
  const btn = document.createElement('button');
  btn.textContent = '✍ AI 造句';
  btn.className = 'aiComposeBtn';
  btn.style.cssText = `
    position: fixed; right: 20px; bottom: 20px;
    background: #1976d2; color: white;
    border-radius: 50px; padding: 12px 20px;
    border: none; cursor: pointer; font-size: 16px;
    box-shadow: 0 3px 8px rgba(0,0,0,0.3);
  `;
  btn.addEventListener('click', async () => {
    const selected = Array.from(document.querySelectorAll('.memWordCheckbox:checked')).map(cb => cb.dataset.word);
    if (selected.length === 0) return alert('请先选择单词');
    btn.disabled = true;
    try {
      const data = await callDoubaoAPI({ mode: 'compose', words: selected });
      showSentenceCard(data.example, data.translation);
    } catch (err) {
      alert('AI 造句失败: ' + err.message);
    }
    btn.disabled = false;
  });
  document.body.appendChild(btn);
}

function showSentenceCard(example, translation) {
  const card = document.createElement('div');
  card.className = 'aiSentenceCard';
  card.style.cssText = `
    position: fixed; bottom: 100px; right: 20px;
    background: #fff; border-radius: 12px; padding: 16px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.2); width: 360px;
    z-index: 9999; line-height: 1.6; font-size: 16px;
  `;
  card.innerHTML = `
    <div style="font-size:18px;font-weight:bold;">${example}</div>
    <div style="margin-top:8px;color:#555;">${translation}</div>
    <button style="margin-top:10px;" onclick="this.parentNode.remove()">关闭</button>
  `;
  document.body.appendChild(card);
}