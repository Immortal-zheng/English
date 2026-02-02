document.addEventListener('DOMContentLoaded', async () => {
  // ========= 更健壮的 vocab_backup.json 自动恢复 =========
  const backupKey = 'vocab_backup';
  const existing = localStorage.getItem(backupKey);

  if (!existing) {
    try {
      const res = await fetch('./userdata/vocab_backup.json', { cache: 'no-store' });
      if (!res.ok) throw new Error('HTTP ' + res.status);
      const raw = await res.text();

      console.log("📂 vocab_backup.json 文件内容（前200字符）:", raw.slice(0, 200));

      // 清理潜在 BOM 或格式问题
      const cleaned = raw.replace(/^\uFEFF/, '').trim();
      let data;
      try {
        data = JSON.parse(cleaned);
      } catch (e) {
        console.error('❌ vocab_backup.json 不是合法 JSON。', e);
        alert('⚠️ vocab_backup.json 文件格式错误，请检查文件内容。');
        throw e;
      }

      localStorage.setItem(backupKey, JSON.stringify(data));
      console.log("✅ vocab_backup.json 已成功加载至 localStorage。字段：", Object.keys(data));
    } catch (err) {
      console.error('❌ 自动加载 vocab_backup.json 出错：', err);
      alert('⚠️ 无法加载 vocab_backup.json，请确认文件路径或格式正确。');
    }
  } else {
    console.log('📦 已检测到现有 localStorage 备份，无需恢复');
  }

  // 记住并切到上次停留的视图
  let view = loadState('currentView', 'home');
  // 将当前视图写到全局，供其他脚本复用（保持与你现有代码一致的变量名）
  window.currentView = view;
  if (typeof switchView === 'function') {
    switchView(view);
  }
  console.log('当前视图：', view);

  // 只在今日记忆页显示 AI 造句悬浮按钮
  if (typeof showFloatingComposeButton === 'function') {
    if (view === 'memory') showFloatingComposeButton();
    else {
      const fab = document.getElementById('aiComposeBtn');
      if (fab) fab.style.display = 'none';
    }
  }

  // ========= 随机抽查按钮逻辑 =========
  const randomBtn = document.querySelector(".random-review-btn") || document.getElementById("randomReviewBtn");
  if (!randomBtn) {
    console.warn("⚠️ 没找到随机抽查按钮 .random-review-btn / #randomReviewBtn");
    return;
  }

  console.log("✅ 随机抽查按钮已找到，绑定事件中…");

  randomBtn.addEventListener("click", () => {
    console.log("🎯 随机抽查按钮被点击");

    const options = ["20", "50", "80", "100"];
    const choice = prompt(`请选择随机抽查单词数量：\n${options.join("、")}`, "20");
    if (!choice) return;

    const num = parseInt(choice);
    if (!options.includes(choice)) {
      alert("请输入正确的数字：20、50、80 或 100");
      return;
    }

    const vocabData = JSON.parse(localStorage.getItem("vocab_backup") || "{}");
    if (!vocabData.words || vocabData.words.length === 0) {
      alert("⚠️ 没有找到单词数据，请确认 vocab_backup 已加载。");
      return;
    }

    const unmastered = vocabData.words.filter(w => !w.mastered);
    if (unmastered.length === 0) {
      alert("🎉 所有单词都掌握了，无需抽查！");
      return;
    }

    const selected = [];
    const copy = [...unmastered];
    for (let i = 0; i < num && copy.length > 0; i++) {
      const idx = Math.floor(Math.random() * copy.length);
      selected.push(copy.splice(idx, 1)[0]);
    }

    localStorage.setItem("todayMemory", JSON.stringify(selected));
    console.log(`✅ 已抽取 ${selected.length} 个单词，跳转到记忆模式。`);
    window.location.href = "word_viewer_V1.html?mode=memory";
  });
});
// ======== 确保随机抽查按钮在首页渲染后绑定 ========
function bindRandomButton() {
  const tryBind = () => {
    const randomBtn = document.querySelector(".random-review-btn") || document.getElementById("randomReviewBtn");
    if (randomBtn) {
      console.log("✅ 成功找到随机抽查按钮");
      randomBtn.addEventListener("click", () => {
        console.log("🎯 随机抽查按钮被点击");

        const options = ["20", "50", "80", "100"];
        const choice = prompt(`请选择随机抽查单词数量：\n${options.join("、")}`, "20");
        if (!choice) return;
        const num = parseInt(choice);
        if (!options.includes(choice)) {
          alert("请输入正确的数字：20、50、80 或 100");
          return;
        }

        const vocabData = JSON.parse(localStorage.getItem("vocab_backup") || "{}");
        if (!vocabData.words || vocabData.words.length === 0) {
          alert("⚠️ 没有找到单词数据，请确认 vocab_backup 已加载。");
          return;
        }

        const unmastered = vocabData.words.filter(w => !w.mastered);
        if (unmastered.length === 0) {
          alert("🎉 所有单词都掌握了，无需抽查！");
          return;
        }

        const selected = [];
        const copy = [...unmastered];
        for (let i = 0; i < num && copy.length > 0; i++) {
          const idx = Math.floor(Math.random() * copy.length);
          selected.push(copy.splice(idx, 1)[0]);
        }

        localStorage.setItem("todayMemory", JSON.stringify(selected));
        console.log(`✅ 已抽取 ${selected.length} 个单词，跳转到记忆模式。`);
        window.location.href = "word_viewer_V1.html?mode=memory";
      });
      return true;
    }
    return false;
  };

  if (!tryBind()) {
    console.warn("⚠️ 暂未找到随机抽查按钮，2 秒后重试...");
    setTimeout(tryBind, 2000);
  }
}

// 页面加载完成后尝试绑定
document.addEventListener("DOMContentLoaded", bindRandomButton);