<?php
header("Content-Type: application/json; charset=utf-8");
$input = json_decode(file_get_contents('php://input'), true);
$words = $input['words'] ?? [];
if (empty($words)) { echo json_encode(["error" => "未收到单词"]); exit; }

$prompt = "请用以下单词编一个简短、有趣、逻辑自然的小故事或段落，帮助记忆这些单词，并附中文翻译：\n" . implode(", ", $words);

$ch = curl_init("https://ark.cn-beijing.volces.com/api/v3/chat/completions");
curl_setopt_array($ch, [
  CURLOPT_HTTPHEADER => [
    "Authorization: Bearer " . getenv("DOUBAO_API_KEY"),
    "Content-Type: application/json"
  ],
  CURLOPT_POST => true,
  CURLOPT_RETURNTRANSFER => true,
  CURLOPT_POSTFIELDS => json_encode([
    "model" => "ep-20250211153608-b3jcg",
    "messages" => [
      ["role" => "system", "content" => "你是一位擅长词汇联想教学的老师，能根据多个英文单词编写帮助记忆的小故事。"],
      ["role" => "user", "content" => $prompt]
    ]
  ])
]);
$response = curl_exec($ch);
curl_close($ch);

$data = json_decode($response, true);
echo json_encode(["story" => $data['choices'][0]['message']['content'] ?? '']);
?>