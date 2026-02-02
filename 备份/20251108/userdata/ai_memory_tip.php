<?php
header("Content-Type: application/json; charset=utf-8");
$input = json_decode(file_get_contents('php://input'), true);
$word = trim($input['word'] ?? '');
if (!$word) { echo json_encode(["error" => "无效单词"]); exit; }

$prompt = "请为英文单词「{$word}」生成一个简短的记忆技巧（如谐音、词根、场景联想等方式），用中文解释。";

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
      ["role" => "system", "content" => "你是一个英语记忆专家，擅长用词根、谐音和联想帮助记忆。"],
      ["role" => "user", "content" => $prompt]
    ]
  ])
]);
$response = curl_exec($ch);
curl_close($ch);

$data = json_decode($response, true);
echo json_encode(["memoryTip" => $data['choices'][0]['message']['content'] ?? '']);
?>