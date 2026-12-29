<?php
declare(strict_types=1);
// Stable entry point. For custom hosting layouts change only this path.
ini_set('display_errors','0');
$privatePath=''; // optional fixed absolute path
$otherRoots=[]; // absolute paths of other domains and aliases
$path=$privatePath?:dirname($_SERVER['DOCUMENT_ROOT']).'/mds-private';
$root=@realpath($path);
ini_set('display_errors','0');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('X-Frame-Options: DENY');
header('Cache-Control: no-store');
header('Referrer-Policy: no-referrer');
header("Content-Security-Policy: default-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'; object-src 'none'");
function stopApp($text,$status=503){http_response_code($status);exit(json_encode(['error'=>$text]));}
$web=realpath($_SERVER['DOCUMENT_ROOT']);
$local=PHP_SAPI==='cli-server' && $_SERVER['REMOTE_ADDR']==='127.0.0.1' && preg_match('/^127\.0\.0\.1:\d+$/D',$_SERVER['HTTP_HOST']);
$secure=in_array($_SERVER['HTTPS']??'',['on','1'],true);
if(!$secure&&!$local)stopApp('HTTPS erforderlich.',403);
if(!$web||!$root||str_starts_with(strtolower($root.DIRECTORY_SEPARATOR),strtolower($web.DIRECTORY_SEPARATOR)))stopApp('Privaten Speicher außerhalb des Webroots einrichten.');
if(is_link($path))stopApp('Verzeichnislink nicht erlaubt.');
foreach([$web,...$otherRoots] as $entry){
 $dir=@realpath($entry);
 if(!$dir||str_starts_with(strtolower($root.DIRECTORY_SEPARATOR),strtolower($dir.DIRECTORY_SEPARATOR))||str_starts_with(strtolower($dir.DIRECTORY_SEPARATOR),strtolower($root.DIRECTORY_SEPARATOR)))stopApp('Öffentliche Pfade prüfen.');
}
foreach(['config','database','sessions','logs','backups','imports','releases'] as $dir){
 $actual=realpath($root.'/'.$dir);
 if(is_link($root.'/'.$dir)||!$actual||!str_starts_with($actual,$root.DIRECTORY_SEPARATOR))stopApp('Privates Unterverzeichnis fehlt oder verweist nach außen.');
}
if(PHP_VERSION_ID<80200)stopApp('PHP 8.2 oder neuer erforderlich (erkannt: '.PHP_VERSION.').');
define('HOME4',$root);
define('TLS4',$secure);
$version=trim((string)@file_get_contents($root.'/config/current'));
if(!preg_match('/^\d+\.\d+\.\d+$/D',$version))stopApp('Freigabestand fehlt.');
$release=$root.'/releases/'.$version;
$manifest=json_decode((string)@file_get_contents("$release/manifest.json"),true);
if(!is_array($manifest)||is_link($release)||array_diff(['main.php','store.php','scanner.php','service.php','merge.php','engine.php','dates.php','research_mode.php','intelligence.php','schema.sql','index.html','selection.js','navigation.js','link_opener.js','inbox.js','ui.js','style.css','seeds.json'],array_keys($manifest)))stopApp('Unvollständiger Release.');
foreach($manifest as $name=>$digest){
 if(!preg_match('/^[a-z0-9._-]+$/iD',$name)||is_link("$release/$name")||!is_file("$release/$name")||hash_file('sha256',"$release/$name")!==$digest)stopApp('Integritätsprüfung fehlgeschlagen.');
}
define('VERSION4',$version);
require "$release/main.php";
