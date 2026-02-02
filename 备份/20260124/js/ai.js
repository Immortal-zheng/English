// AI 调用统一封装
async function callDoubaoAPI(payload) {
  const res = await fetch('/userdata/doubao_ai.php', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error('HTTP error ' + res.status);
  return await res.json();
}