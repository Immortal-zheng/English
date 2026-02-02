<?php
header("Content-Type: application/json; charset=utf-8");
$raw = file_get_contents("php://input");
if (!$raw) {
  http_response_code(400);
  echo json_encode(["status" => "error", "message" => "No data received"]);
  exit;
}
$data = json_decode($raw, true);
$ts = (int) round(microtime(true) * 1000); // 使用毫秒时间戳，避免设备时钟差导致回滚
$data["lastSync"] = $ts;
file_put_contents(__DIR__ . "/vocab_backup.json", json_encode($data, JSON_PRETTY_PRINT|JSON_UNESCAPED_UNICODE));
echo json_encode(["status" => "ok", "message" => "Backup saved", "lastSync" => $ts]);
?>
