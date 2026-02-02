<?php
header("Content-Type: application/json; charset=utf-8");
$raw = file_get_contents("php://input");
if (!$raw) {
  http_response_code(400);
  echo json_encode(["status" => "error", "message" => "No data received"]);
  exit;
}
$data = json_decode($raw, true);
$data["lastSync"] = time(); // 添加时间戳
file_put_contents(__DIR__ . "/vocab_backup.json", json_encode($data, JSON_PRETTY_PRINT|JSON_UNESCAPED_UNICODE));
echo json_encode(["status" => "ok", "message" => "Backup saved"]);
?>