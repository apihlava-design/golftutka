<?php
// Kävijälaskuri: kasvattaa päivän yhteismääriä. Ei tallenna IP-osoitetta, selainta eikä tunnisteita.
http_response_code(204); header('Cache-Control: no-store');
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') exit;
if (!in_array($_SERVER['HTTP_SEC_FETCH_SITE'] ?? 'same-origin', ['same-origin'], true)) exit;
if (preg_match('/bot|crawl|spider|slurp|headless|lighthouse|preview/i', $_SERVER['HTTP_USER_AGENT'] ?? 'bot')) exit;
$t = (string)($_POST['t'] ?? ''); $n = strtolower((string)($_POST['n'] ?? ''));
$ok = ['v' => '~^/([a-z0-9-]+/){0,3}([a-z0-9-]+\.html)?$~', 'k' => '~^[a-z0-9.-]{3,60}$~', 'm' => '~^[a-z0-9-]{1,40}$~'];
if (!isset($ok[$t]) || strlen($n) > 140 || !preg_match($ok[$t], $n)) exit;
date_default_timezone_set('Europe/Helsinki');
$d = dirname(__DIR__, 2) . '/golftutka-tilastot';
if (!is_dir($d) && !@mkdir($d, 0700, true)) exit;
$f = @fopen("$d/" . date('Y-m-d') . '.json', 'c+'); if (!$f || !flock($f, LOCK_EX)) exit;
$x = json_decode(stream_get_contents($f) ?: '{}', true); if (!is_array($x)) $x = [];
if (isset($x[$t][$n]) || count($x[$t] ?? []) < 2000) $x[$t][$n] = ($x[$t][$n] ?? 0) + 1;
if ($t === 'v' && !empty($_POST['r'])) $x['kaynnit'] = ($x['kaynnit'] ?? 0) + 1;
$j = json_encode($x, JSON_UNESCAPED_SLASHES); if ($j) { ftruncate($f, 0); rewind($f); fwrite($f, $j); }
flock($f, LOCK_UN); fclose($f);
