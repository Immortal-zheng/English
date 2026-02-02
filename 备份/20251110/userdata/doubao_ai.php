<?php
/**
 * Doubao AI endpoint for word examples & mnemonics
 * POST JSON: { "word": "abandon", "mode": "example" | "mnemonic" }
 * Returns JSON:
 *  - example:   {"example":"...","translation":"..."}
 *  - mnemonic:  {"mnemonic":"..."}
 */

header("Content-Type: application/json; charset=utf-8");

// ===== debug switch =====
$AI_DEBUG = true;

// ===== read raw body =====
$raw = file_get_contents("php://input");
$in = json_decode($raw, true);
if (!$in || (empty($in['word']) && empty($in['words']))) {
  http_response_code(400);
  echo json_encode(["error" => "missing word"], JSON_UNESCAPED_UNICODE);
  exit;
}

$words = $in['words'] ?? $in['word'] ?? '';
if (is_array($words)) {
  $words = implode(', ', $words);
}
$word = trim($words);

$mode = isset($in['mode']) ? strtolower(trim($in['mode'])) : 'example';
if ($AI_DEBUG) {
  @file_put_contents(__DIR__."/ai_debug_last_request.json", json_encode($in, JSON_UNESCAPED_UNICODE|JSON_PRETTY_PRINT));
}

// ===== read API key =====
function get_api_key() {
  $k = getenv('ARK_API_KEY');
  if ($k) return trim($k);
  $f = __DIR__.'/.ark_api_key';
  if (is_readable($f)) {
    $k = trim(file_get_contents($f));
    if ($k) return $k;
  }
  return '';
}
$API_KEY = get_api_key();
if (!$API_KEY) {
  http_response_code(401);
  echo json_encode(["error" => "Missing ARK_API_KEY"], JSON_UNESCAPED_UNICODE);
  exit;
}

$MODEL = "doubao-seed-1-6-251015";
$URL   = "https://ark.cn-beijing.volces.com/api/v3/chat/completions";

// ===== helpers =====
function strip_fences($s) {
  $s = trim($s);
  $s = preg_replace('/^```(?:json)?/i', '', $s);
  $s = preg_replace('/```$/', '', $s);
  return trim($s);
}
function extract_first_json_object($s) {
  // try to find first {...} quickly
  $first = strpos($s, '{');
  $last  = strrpos($s, '}');
  if ($first !== false && $last !== false && $last > $first) {
    $json = substr($s, $first, $last - $first + 1);
    $try = json_decode($json, true);
    if (json_last_error() === JSON_ERROR_NONE) return $try;
  }
  return null;
}
function normalize_mnemonic_output($decoded, $rawContent = '') {
  // 1) standard
  if (is_array($decoded) && isset($decoded['mnemonic']) && is_string($decoded['mnemonic'])) {
    return trim($decoded['mnemonic']);
  }
  // 2) nested json string like {"mnemonic":"{\"mnemonic\":\"...\"}"}
  if (is_array($decoded) && isset($decoded['mnemonic']) && is_string($decoded['mnemonic'])) {
    $mn = trim($decoded['mnemonic']);
    if ($mn !== '' && $mn[0] === '{' && substr($mn, -1) === '}') {
      $inner = json_decode($mn, true);
      if (json_last_error() === JSON_ERROR_NONE && isset($inner['mnemonic'])) {
        return trim((string)$inner['mnemonic']);
      }
    }
  }
  // 3) try from raw content
  if (is_string($rawContent) && $rawContent !== '') {
    $c = strip_fences($rawContent);
    $first = extract_first_json_object($c);
    if ($first && isset($first['mnemonic'])) return trim((string)$first['mnemonic']);
    // fallback to plain text
    return trim($c);
  }
  return '';
}
function normalize_example_output($decoded, $rawContent = '') {
  $ex = ''; $zh = '';
  if (is_array($decoded)) {
    if (isset($decoded['example']))     $ex = (string)$decoded['example'];
    if (isset($decoded['sentence']))    $ex = (string)$decoded['sentence'];
    if (isset($decoded['en']))          $ex = (string)$decoded['en'];
    if (isset($decoded['translation'])) $zh = (string)$decoded['translation'];
    if (isset($decoded['zh']))          $zh = (string)$decoded['zh'];
    if (isset($decoded['cn']))          $zh = (string)$decoded['cn'];
  }
  $ex = trim($ex); $zh = trim($zh);
  if ($ex !== '' || $zh !== '') return [$ex, $zh];

  // from raw content
  $c = strip_fences((string)$rawContent);
  $inner = extract_first_json_object($c);
  if ($inner) {
    $ex = trim((string)($inner['example'] ?? $inner['sentence'] ?? $inner['en'] ?? ''));
    $zh = trim((string)($inner['translation'] ?? $inner['zh'] ?? $inner['cn'] ?? ''));
    return [$ex, $zh];
  }
  // last fallback: treat as one-line English
  return [trim($c), ''];
}

function call_doubao($url, $apiKey, $model, $sys, $usr) {
  $payload = [
    "model" => $model,
    "messages" => [
      ["role" => "system", "content" => $sys],
      ["role" => "user",   "content" => $usr],
    ],
    "max_completion_tokens" => 512,
  ];
  $ch = curl_init($url);
  curl_setopt_array($ch, [
    CURLOPT_RETURNTRANSFER => true,
    CURLOPT_POST => true,
    CURLOPT_HTTPHEADER => [
      "Content-Type: application/json",
      "Authorization: Bearer {$apiKey}"
    ],
    CURLOPT_POSTFIELDS => json_encode($payload, JSON_UNESCAPED_UNICODE),
    CURLOPT_TIMEOUT => 30,
  ]);
  $resp = curl_exec($ch);
  $http = curl_getinfo($ch, CURLINFO_HTTP_CODE);
  $err  = curl_error($ch);
  curl_close($ch);

  if ($resp === false) {
    return ["ok"=>false, "http"=>$http, "error"=>"curl_error: ".$err];
  }
  $obj = json_decode($resp, true);
  if (json_last_error() !== JSON_ERROR_NONE) {
    return ["ok"=>false, "http"=>$http, "error"=>"invalid_json", "raw"=>$resp];
  }
  if ($http < 200 || $http >= 300) {
    return ["ok"=>false, "http"=>$http, "error"=>$obj['error'] ?? $obj];
  }

  $content = $obj['choices'][0]['message']['content'] ?? '';
  return ["ok"=>true, "http"=>$http, "obj"=>$obj, "content"=>$content];
}

// ===== build prompt =====
if ($mode === 'mnemonic') {
  $sys = "You are a fun, humorous, and imaginative language coach who ONLY returns compact JSON. No preface, no code fences.";
  $usr = <<<EOT
请为英语单词 "{$word}" 生成一个幽默、轻松、有画面感的中文记忆技巧（可以使用谐音、词根拆解、联想小故事）。
严格返回以下 JSON（不要添加任何多余内容或字段）：
{"mnemonic":"你的记忆技巧"}
EOT;
} else {
  // default: example
  $mode = 'example';
  $sys = "You are a helpful assistant that ONLY returns compact JSON. No commentary.";
  $usr = <<<EOT
请为英语单词 "{$word}" 生成一条简洁自然的英文例句，并给出地道的中文翻译。
严格返回以下 JSON（不要添加多余内容）：
{"example":"英文例句","translation":"中文翻译"}
EOT;
}

// ===== call model =====
$res = call_doubao($URL, $API_KEY, $MODEL, $sys, $usr);
if ($AI_DEBUG) {
  @file_put_contents(__DIR__."/ai_debug_last_response.json", json_encode($res, JSON_UNESCAPED_UNICODE|JSON_PRETTY_PRINT));
}
if (!$res['ok']) {
  http_response_code(502);
  echo json_encode(["error"=>"AI request failed", "detail"=>$res], JSON_UNESCAPED_UNICODE);
  exit;
}
$content = (string)($res['content'] ?? '');
if ($AI_DEBUG) {
  @file_put_contents(__DIR__."/ai_debug_last_content.txt", $content);
}

// try parse as json
$clean = strip_fences($content);
$decoded = json_decode($clean, true);
if (json_last_error() !== JSON_ERROR_NONE) {
  $decoded = extract_first_json_object($clean);
}

// ===== build output =====
if ($mode === 'mnemonic') {
  $mn = normalize_mnemonic_output($decoded, $content);
  if ($mn === '') {
    http_response_code(502);
    echo json_encode(["error"=>"AI 返回为空（mnemonic）"], JSON_UNESCAPED_UNICODE);
    exit;
  }
  echo json_encode(["mnemonic"=>$mn], JSON_UNESCAPED_UNICODE);
  exit;
} else {
  list($ex, $zh) = normalize_example_output($decoded, $content);
  if ($ex === '' && $zh === '') {
    http_response_code(502);
    echo json_encode(["error"=>"AI 返回为空（example）"], JSON_UNESCAPED_UNICODE);
    exit;
  }
  echo json_encode(["example"=>$ex, "translation"=>$zh], JSON_UNESCAPED_UNICODE);
  exit;
}