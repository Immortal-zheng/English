// 抽查逻辑
function startMasteredReview(count = 20) {
  if (!window.mastered || Object.keys(mastered).length === 0) {
    alert('暂无已掌握单词');
    return;
  }
  const words = Object.keys(mastered);
  const selected = shuffleArray(words).slice(0, count);
  startReviewSession(selected);
}

function startReviewSession(selected) {
  console.log('开始抽查：', selected);
  saveState('currentReview', selected);
  alert('抽查 ' + selected.length + ' 个单词');
}