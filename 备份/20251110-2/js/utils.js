// 通用函数
function shuffleArray(arr) {
  return arr.sort(() => Math.random() - 0.5);
}

function sleep(ms) {
  return new Promise(resolve => setTimeout(resolve, ms));
}