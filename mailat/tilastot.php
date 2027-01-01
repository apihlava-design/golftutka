<?php
// Kävijätilastot ylläpitäjälle: tilastot.php?avain=... Avain on palvelimella tiedostossa golftutka-tilastot/avain.txt
header('Cache-Control: no-store'); header('X-Robots-Tag: noindex'); header('Referrer-Policy: no-referrer'); header('Content-Type: text/html; charset=utf-8');
date_default_timezone_set('Europe/Helsinki');
$d = dirname(__DIR__, 2) . '/golftutka-tilastot'; if (!is_dir($d)) @mkdir($d, 0700, true);
$a = "$d/avain.txt"; if (!is_file($a) && @file_put_contents($a, bin2hex(random_bytes(12)))) @chmod($a, 0600);
$avain = trim((string)@file_get_contents($a)); $e = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);
echo '<!DOCTYPE html><html lang="fi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Kävijätilastot | Golftutka</title><link rel="stylesheet" href="tyyli.css"><style>td,th{text-align:right;padding:7px 0 7px 14px;border-top:1px solid var(--line)}td:first-child,th:first-child{text-align:left;padding-left:0;overflow-wrap:anywhere}table{width:100%;max-width:640px;border-collapse:collapse}th{font-size:14px}</style></head><body><header class="top"><div class="wrap"><h1>Kävijätilastot</h1></div></header><main class="wrap s">';
if (!$avain || !hash_equals($avain, (string)($_GET['avain'] ?? ''))) { http_response_code(403); exit('<p>Tämä sivu on vain ylläpitäjälle. Avain on palvelimen kansiossa golftutka-tilastot, tiedostossa avain.txt. Avaa sivu muodossa tilastot.php?avain=AVAIN.</p></main></body></html>'); }
$S = ['v' => [], 'k' => [], 'm' => []]; $r = '';
$y = [0, 0, 0, 0];
for ($i = 0; $i < 30; $i++) { $p = date('Y-m-d', strtotime("-$i days")); $x = json_decode((string)@file_get_contents("$d/$p.json"), true); if (!is_array($x)) continue;
  foreach ($S as $k => $_) foreach ($x[$k] ?? [] as $n => $c) $S[$k][$n] = ($S[$k][$n] ?? 0) + $c;
  $l = [$x['kaynnit'] ?? 0, array_sum($x['v'] ?? []), array_sum($x['k'] ?? []), array_sum($x['m'] ?? [])]; foreach ($l as $q => $c) $y[$q] += $c;
  $r .= '<tr><td>' . date('j.n.Y', strtotime($p)) . '</td><td>' . implode('</td><td>', $l) . '</td></tr>'; }
echo '<p>Viimeiset 30 päivää. Käynti tarkoittaa, että sivulle on tultu muualta. Sama henkilö voi näkyä useana käyntinä.</p><table><tr><th>Päivä</th><th>Käynnit</th><th>Sivut</th><th>Kaupat</th><th>Mainos</th></tr><tr><td><b>Yhteensä</b></td><td><b>' . implode('</b></td><td><b>', $y) . '</b></td></tr>' . $r . '</table>';
foreach (['k' => 'Siirtymiset kauppoihin', 'v' => 'Suosituimmat sivut', 'm' => 'Mainosten klikkaukset'] as $k => $o) { if (!$S[$k]) continue; arsort($S[$k]); echo "<h2>$o</h2><table>"; foreach (array_slice($S[$k], 0, 30, true) as $n => $c) echo '<tr><td>' . $e($n === '/' ? 'Etusivu' : $n) . "</td><td>$c</td></tr>"; echo '</table>'; }
echo '</main></body></html>';
