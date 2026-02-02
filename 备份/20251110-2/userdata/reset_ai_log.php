<?php
$path = __DIR__ . "/ai_log.txt";
file_put_contents($path, json_encode([
  "date" => date("Y-m-d"),
  "count" => 0
]));
echo json_encode(["status" => "ok"]);
?>