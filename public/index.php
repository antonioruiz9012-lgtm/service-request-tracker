<?php
declare(strict_types=1);
ini_set('display_errors','0');
header("Content-Security-Policy: default-src 'self'; frame-ancestors 'none'; form-action 'self'; base-uri 'none'");
session_start(['cookie_httponly'=>true,'cookie_samesite'=>'Strict','use_strict_mode'=>true]);
$token = $_SESSION['token'] ??= bin2hex(random_bytes(32));
session_write_close();
$states=['pending'=>'Pendiente','active'=>'En curso','closed'=>'Cerrada'];

function stop(int $code,string $message): never {
    http_response_code($code);
    header('Content-Type: text/plain; charset=utf-8');
    exit($message);
}
function field(mixed $value,int $limit,bool $optional=false): string {
    if (!is_string($value) || !mb_check_encoding($value,'UTF-8') || preg_match('/\p{Cc}/u',$value))
        stop(422,'Texto no válido.');
    $value=preg_replace('/^\s+|\s+$/u','',$value);
    if ((!$optional && $value==='') || mb_strlen($value,'UTF-8')>$limit)
        stop(422,'Verifica los campos y su longitud.');
    return $value;
}
function h(string $s): string { return htmlspecialchars($s, ENT_QUOTES|ENT_SUBSTITUTE,'UTF-8'); }
function safeCell(string $s): string {
    return preg_match('/^[\s\p{Cf}]*[=+@\-＝＋－＠]/u',$s) ? "'".$s : $s;
}
require __DIR__.'/../db.php';
$status=field($_GET['status']??'',10,true);
$q=field($_GET['q']??'',120,true);
if ($status!=='' && !isset($states[$status])) stop(422,'Estado no válido.');
$params=http_build_query(['status'=>$status,'q'=>$q]);
try {
    $db=connectDB();
    if ($_SERVER['REQUEST_METHOD']==='POST') {
        if (!is_string($_POST['token']??null) || !hash_equals($token,$_POST['token'])) stop(403,'Recarga la página.');
        if (($_POST['action']??'')==='create') {
            $title=field($_POST['title']??null,120);
            $zone=field($_POST['zone']??null,50);
            $db->prepare('INSERT INTO requests(title,zone) VALUES (?,?)')->execute([$title,$zone]);
            header('Location: ./',true,303);
        } elseif (($_POST['action']??'')==='update') {
            $id=filter_var($_POST['id']??null,FILTER_VALIDATE_INT,['options'=>['min_range'=>1]]);
            $next=field($_POST['status']??null,10);
            if (!$id || !isset($states[$next])) stop(422,'Solicitud o estado no válido.');
            $db->prepare('UPDATE requests SET status=? WHERE id=?')->execute([$next,$id]);
            header('Location: ./?'.$params,true,303);
        } else stop(422,'Acción no válida.');
        exit;
    }
    $sql='SELECT id,title,zone,status FROM requests WHERE 1=1';
    $args=[];
    if ($status!=='') { $sql.=' AND status=?'; $args[]=$status; }
    if ($q!=='') { $sql.=' AND (LOCATE(?,title)>0 OR LOCATE(?,zone)>0)'; array_push($args,$q,$q); }
    $stmt=$db->prepare($sql.' ORDER BY id DESC');
    $stmt->execute($args);
    $rows=$stmt->fetchAll();
} catch (PDOException $e) { stop(503,'Base de datos no disponible.'); }
if (isset($_GET['csv'])) {
    header('Content-Type: text/csv; charset=utf-8');
    header('Content-Disposition: attachment; filename="solicitudes.csv"');
    $out=fopen('php://output','w');
    fwrite($out,"\xEF\xBB\xBF");
    fputcsv($out,['ID','Título','Zona','Estado'],',','"','');
    foreach ($rows as $r) fputcsv($out,[$r['id'],safeCell($r['title']),safeCell($r['zone']),$states[$r['status']]],',','"','');
    exit;
}
?>
<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Solicitudes de servicio</title><link rel="stylesheet" href="app.css"><script defer src="app.js"></script>
<main><header><strong>DATA CODEX</strong><small>DEMO · DATOS FICTICIOS</small></header>
<h1>Solicitudes de servicio</h1>
<form class="new" method="post">
<input type="hidden" name="token" value="<?=$token?>"><input type="hidden" name="action" value="create">
<label>Solicitud<input required name="title" maxlength="120" placeholder="Ej. Revisar sensor"></label>
<label>Zona<input required name="zone" maxlength="50" placeholder="Ej. Taller"></label>
<button>Crear solicitud</button></form>
<h2>Registro <span><?=count($rows)?></span></h2>
<form class="filters"><label>Buscar<input type="search" name="q" maxlength="120" placeholder="Título o zona" value="<?=h($q)?>"></label>
<label>Estado<select name="status"><option value="">Todos</option>
<?php foreach ($states as $key=>$label): ?><option value="<?=$key?>" <?=$status===$key?'selected':''?>><?=$label?></option><?php endforeach ?>
</select></label><button>Filtrar</button><a href="./">Limpiar</a><a id="csv" href="?<?=h($params)?>&amp;csv=1">Descargar CSV</a></form>
<?php if (!$rows): ?><p>No hay solicitudes con estos filtros.</p><?php endif ?>
<?php foreach ($rows as $r): ?>
<article data-id="<?=$r['id']?>" data-status="<?=$r['status']?>">
<div><small>#<?=$r['id']?> / <span class="zone"><?=h($r['zone'])?></span></small><h3><?=h($r['title'])?></h3></div>
<form method="post"><input type="hidden" name="token" value="<?=$token?>"><input type="hidden" name="action" value="update">
<input type="hidden" name="id" value="<?=$r['id']?>">
<select name="status" aria-label="Estado de solicitud <?=$r['id']?>">
<?php foreach ($states as $key=>$label): ?><option value="<?=$key?>" <?=$r['status']===$key?'selected':''?>><?=$label?></option><?php endforeach ?>
</select><button>Guardar</button></form></article>
<?php endforeach ?>
</main></html>
