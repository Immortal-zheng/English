<?php
$limit_file = __DIR__ . "/ai_daily_limit.json";

if (file_exists($limit_file)) {
    unlink($limit_file);
}

file_put_contents($limit_file, json_encode([
    "date" => date('Y-m-d'),
    "count" => 0
], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT));

header("Content-Type: application/json; charset=utf-8");
echo json_encode([
    "status" => "ok",
    "message" => "AI 调用次数已成功重置",
    "date" => date('Y-m-d'),
    "count" => 0
], JSON_UNESCAPED_UNICODE | JSON_PRETTY_PRINT);
?>