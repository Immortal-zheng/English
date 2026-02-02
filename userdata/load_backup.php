<?php
// 从 NAS 服务器读取备份数据
header("Content-Type: application/json; charset=utf-8");

$file = __DIR__ . "/vocab_backup.json";

if (!file_exists($file)) {
  http_response_code(404);
  echo json_encode(["status" => "error", "message" => "Backup file not found"]);
  exit;
}

echo file_get_contents($file);
?>