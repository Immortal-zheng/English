// 本地存储管理
function saveState(key, value) {
  localStorage.setItem(key, JSON.stringify(value));
}
function loadState(key, fallback = null) {
  const val = localStorage.getItem(key);
  return val ? JSON.parse(val) : fallback;
}