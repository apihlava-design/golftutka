<?php
// Palautelomake: lähettää viestin osoitteeseen info@golftutka.fi. Ei tallenna viestiä eikä IP-osoitetta palvelimelle.
header('Cache-Control: no-store'); header('Content-Type: text/plain; charset=utf-8'); header('X-Robots-Tag: noindex');
function loppu($koodi, $x) { http_response_code($koodi); exit($x); }
if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') loppu(405, 'vain POST');
if (!in_array($_SERVER['HTTP_SEC_FETCH_SITE'] ?? 'same-origin', ['same-origin'], true)) loppu(403, 'esto');
$o = parse_url($_SERVER['HTTP_ORIGIN'] ?? '', PHP_URL_HOST);
if ($o && !preg_match('/^(www\.)?golftutka\.fi$/', $o)) loppu(403, 'esto');
$k = fn($a, $n) => is_string($_POST[$a] ?? null) ? mb_substr(trim(preg_replace('/[^\P{C}\n\t]/u', '', str_replace("\r\n", "\n", mb_scrub($_POST[$a], 'UTF-8'))) ?? ''), 0, $n, 'UTF-8') : '';
if ($k('verkkosivu', 9) !== '') loppu(200, 'ok'); // piilokenttä, jonka vain botit täyttävät
$viesti = $k('viesti', 5000); $osoite = $k('osoite', 200); $tiedot = str_replace("\n", ' ', $k('tiedot', 200));
if (mb_strlen($viesti) < 3) loppu(422, 'viesti');
if ($osoite !== '' && !filter_var($osoite, FILTER_VALIDATE_EMAIL)) loppu(422, 'osoite');
// Roskapostin varalta enintään 5 viestiä minuutissa ja 100 päivässä koko sivustolta
date_default_timezone_set('Europe/Helsinki');
$d = dirname(__DIR__, 2) . '/golftutka-tilastot';
if (!is_dir($d)) @mkdir($d, 0700, true);
$f = @fopen("$d/palauteraja.txt", 'c+'); if (!$f || !flock($f, LOCK_EX)) loppu(500, 'virhe');
$a = array_filter(array_map('intval', explode(' ', stream_get_contents($f) ?: '')), fn($t) => $t > time() - 86400);
if (count($a) >= 100 || count(array_filter($a, fn($t) => $t > time() - 60)) >= 5) loppu(429, 'ruuhka');
$a[] = time(); ftruncate($f, 0); rewind($f); fwrite($f, implode(' ', $a)); flock($f, LOCK_UN); fclose($f);
$runko = $viesti . "\n\n--\n" . ($osoite !== '' ? "Vastausosoite: $osoite\n" : "Ei vastausosoitetta\n") . $tiedot . "\n";
$h = ['From' => 'Golftutka-palaute <info@golftutka.fi>', 'MIME-Version' => '1.0', 'Content-Type' => 'text/plain; charset=UTF-8', 'Content-Transfer-Encoding' => 'base64'];
if ($osoite !== '') $h['Reply-To'] = $osoite;
loppu(...(@mail('info@golftutka.fi', 'Golftutka-palaute lomakkeelta', chunk_split(base64_encode($runko)), $h, '-finfo@golftutka.fi') ? [200, 'ok'] : [500, 'virhe']));
