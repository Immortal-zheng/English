<?php
header('Content-Type: text/plain; charset=utf-8');

echo "=== 群晖 Web 环境检测 ===\n\n";

// 1️⃣ PHP 检查
echo "[1] PHP 运行状态：\n";
echo "PHP 版本： " . phpversion() . "\n";
if (function_exists('file_put_contents')) {
  echo "✅ file_put_contents() 可用\n";
} else {
  echo "❌ file_put_contents() 不可用\n";
}
echo "\n";

// 2️⃣ 写入权限检查
$dir = __DIR__;
$testFile = $dir . '/test_write.json';
echo "[2] 写入权限检查：\n";
echo "检测目录： $dir\n";
$testData = json_encode(['time' => date('Y-m-d H:i:s')], JSON_PRETTY_PRINT);
$writeResult = @file_put_contents($testFile, $testData);
if ($writeResult !== false) {
  echo "✅ 可以写入文件\n";
} else {
  echo "❌ 无法写入，请检查 http 用户权限\n";
}
echo "\n";

// 3️⃣ 实际写入 backup.json 测试
echo "[3] 写入 backup.json 测试：\n";
$backupPath = $dir . '/backup.json';
if (file_exists($backupPath)) {
  echo "找到 backup.json 文件。\n";
} else {
  echo "⚠️ 未找到 backup.json，脚本将自动创建。\n";
}
$sample = [
  'test' => 'backup write test',
  'timestamp' => date('Y-m-d H:i:s'),
];
$result = @file_put_contents($backupPath, json_encode($sample, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE));

if ($result !== false) {
  echo "✅ backup.json 写入成功！\n";
} else {
  echo "❌ backup.json 写入失败。\n";
  echo "建议执行以下命令修复权限：\n";
  echo "  sudo chown -R http:http $dir\n";
  echo "  sudo chmod -R 775 $dir\n";
}

echo "\n=== 检测结束 ===\n";
?>