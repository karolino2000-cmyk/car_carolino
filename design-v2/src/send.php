<?php
/*
  Заявка с первого экрана: телефон и до 6 фото повреждений.
  Принимает POST от js/form.js (форма с data-multi), отправляет письмо через PHPMailer
  и отвечает JSON: {"ok":true} или {"ok":false,"error":"текст для клиента"}.

  Настройка без правки этого файла: рядом положить send-config.php, который возвращает массив
  (пример в send-config.example.php): адрес отправителя, путь к PHPMailer, SMTP.
  Работает на PHP 7.2 и новее.
*/

$CONFIG = [
    'to'         => 'karolino2000@gmail.com',
    'from'       => 'noreply@carolino.by',
    'from_name'  => 'Сайт carolino.by',
    // Где искать PHPMailer: composer или папка src из архива PHPMailer.
    'phpmailer'  => [__DIR__ . '/vendor/autoload.php', __DIR__ . '/PHPMailer/src', __DIR__ . '/phpmailer/src', __DIR__ . '/PHPMailer', __DIR__ . '/phpmailer'],
    'smtp'       => null, // ['host' => 'smtp.example.by', 'port' => 465, 'user' => '', 'pass' => '', 'secure' => 'ssl']
    'max_files'  => 6,
    'max_file'   => 8 * 1024 * 1024,
    'max_total'  => 30 * 1024 * 1024,
    'min_fill_ms'=> 1500,   // быстрее человек форму не заполнит
    'rate_limit' => 5,      // заявок с одного IP
    'rate_window'=> 600,    // за 10 минут
    'global_alert'=> 60,    // заявок со всех IP за час: выше этого раз в час пишем предупреждение в лог
    'global_max' => 300,    // жёсткий потолок в час: защищает ящик и почтовую квоту хостинга от завала
];
if (is_file(__DIR__ . '/send-config.php')) {
    $CONFIG = array_replace($CONFIG, (array) require __DIR__ . '/send-config.php');
}

date_default_timezone_set('Europe/Minsk');

const CALL_US = 'Позвоните нам: +375 33 622-52-22.';
const TYPES = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];

header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Cache-Control: no-store');

function reply($code, array $body)
{
    http_response_code($code);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

function fail($code, $message)
{
    reply($code, ['ok' => false, 'error' => $message]);
}

function client_ip()
{
    return isset($_SERVER['REMOTE_ADDR']) ? $_SERVER['REMOTE_ADDR'] : '0.0.0.0';
}

/*
  Ключ для лимита: IPv4 целиком, IPv6 по подсети /64, которую обычно получает один абонент.
  IPv4, записанный как IPv6 (::ffff:a.b.c.d и NAT64 64:ff9b::a.b.c.d), считается по самому IPv4,
  иначе все такие клиенты попали бы в одну общую подсеть.
*/
function ip_key($ip)
{
    $bin = @inet_pton($ip);
    if ($bin === false || strlen($bin) !== 16) {
        return $ip;
    }
    $mapped = substr($bin, 0, 12) === str_repeat("\0", 10) . "\xff\xff";
    $nat64 = substr($bin, 0, 12) === "\x00\x64\xff\x9b" . str_repeat("\0", 8);
    return $mapped || $nat64 ? inet_ntop(substr($bin, 12)) : bin2hex(substr($bin, 0, 8)) . '::/64';
}

/* Телефон: белорусский номер или международный от 10 до 15 цифр. Возвращает +цифры или null. */
function clean_phone($value)
{
    $digits = preg_replace('/\D+/', '', (string) $value);
    if (strpos($digits, '80') === 0 && strlen($digits) === 11) {
        $digits = '375' . substr($digits, 2);
    }
    if (strpos($digits, '375') === 0) {
        return preg_match('/^375(15|16|17|21|22|23|24|25|29|33|44)(\d{3})(\d{2})(\d{2})$/', $digits, $m) ? "+375 ($m[1]) $m[2]-$m[3]-$m[4]" : null;
    }
    return strlen($digits) >= 10 && strlen($digits) <= 15 ? '+' . $digits : null;
}

/*
  Лимит: проверка и запись заявки в одном шаге под блокировкой файла, поэтому
  параллельные запросы не проскочат лимит. Учёт во временной папке хостинга.
*/
function take_slot($key, $limit, $window)
{
    $handle = @fopen(sys_get_temp_dir() . '/acg-send-' . md5($key) . '.json', 'c+');
    if (!$handle) {
        return true;
    }
    flock($handle, LOCK_EX);
    $now = time();
    $times = json_decode(stream_get_contents($handle), true);
    $times = array_values(array_filter(is_array($times) ? $times : [], function ($t) use ($now, $window) {
        return $now - (int) $t < $window;
    }));
    $free = count($times) < $limit;
    if ($free) {
        $times[] = $now;
        ftruncate($handle, 0);
        rewind($handle);
        fwrite($handle, json_encode($times));
    }
    flock($handle, LOCK_UN);
    fclose($handle);
    return $free;
}

/* Список загруженных фото после проверки: размер, количество, настоящий тип по содержимому. */
function checked_photos(array $config)
{
    if (empty($_FILES['photos']) || !is_array($_FILES['photos']['name'])) {
        return [];
    }
    $f = $_FILES['photos'];
    $count = count($f['name']);
    if ($count > $config['max_files']) {
        fail(422, 'Можно приложить до ' . $config['max_files'] . ' фото.');
    }
    $finfo = new finfo(FILEINFO_MIME_TYPE);
    $photos = [];
    $total = 0;
    for ($i = 0; $i < $count; $i++) {
        if ($f['error'][$i] === UPLOAD_ERR_NO_FILE) {
            continue;
        }
        if (in_array($f['error'][$i], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true) || $f['size'][$i] > $config['max_file']) {
            fail(413, 'Фото слишком большое. Уберите его или выберите другое.');
        }
        if ($f['error'][$i] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'][$i])) {
            fail(422, 'Фото не загрузилось. Попробуйте ещё раз.');
        }
        $mime = $finfo->file($f['tmp_name'][$i]);
        if (!isset(TYPES[$mime]) || @getimagesize($f['tmp_name'][$i]) === false) {
            fail(415, 'Подходят только фото JPG, PNG и WebP.');
        }
        $total += $f['size'][$i];
        if ($total > $config['max_total']) {
            fail(413, 'Фото слишком большие. Уберите часть и отправьте ещё раз.');
        }
        $photos[] = ['path' => $f['tmp_name'][$i], 'name' => 'foto-' . (count($photos) + 1) . '.' . TYPES[$mime], 'mime' => $mime];
    }
    return $photos;
}

function load_phpmailer(array $paths)
{
    foreach ($paths as $path) {
        if (substr($path, -4) === '.php' && is_file($path)) {
            require_once $path;
        } elseif (is_file($path . '/PHPMailer.php')) {
            require_once $path . '/Exception.php';
            require_once $path . '/PHPMailer.php';
            require_once $path . '/SMTP.php';
        }
        if (class_exists('PHPMailer\PHPMailer\PHPMailer')) {
            return true;
        }
    }
    return false;
}

function letter($phone, $photos, $page, $note)
{
    $rows = [
        'Телефон' => $phone,
        'Фото'    => $photos ? count($photos) . ' шт., во вложении' : 'не приложены',
        'Форма'   => $note,
        'Страница'=> $page,
        'Время'   => date('d.m.Y H:i'),
    ];
    $html = '<h2 style="font-family:Arial,sans-serif">Заявка на оценку ремонта</h2><table cellpadding="6" style="font-family:Arial,sans-serif;font-size:15px;border-collapse:collapse">';
    $text = "Заявка на оценку ремонта\n\n";
    foreach ($rows as $label => $value) {
        $safe = htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
        if ($label === 'Телефон') {
            $safe = '<a href="tel:' . $safe . '"><b>' . $safe . '</b></a>';
        }
        $html .= '<tr><td style="color:#666">' . $label . '</td><td>' . $safe . '</td></tr>';
        $text .= $label . ': ' . $value . "\n";
    }
    return [$html . '</table>', $text];
}

/* ---- приём заявки ---- */

if (!isset($_SERVER['REQUEST_METHOD']) || $_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    fail(405, 'Заявка принимается только из формы на сайте.');
}
// Запрос больше post_max_size: PHP отбрасывает и поля, и файлы.
if (empty($_POST) && empty($_FILES) && !empty($_SERVER['CONTENT_LENGTH'])) {
    fail(413, 'Фото слишком большие. Уберите часть и отправьте ещё раз.');
}
// Скрытое поле заполняют только боты: отвечаем «успешно», письмо не шлём.
if (!empty($_POST['check_val'])) {
    reply(200, ['ok' => true]);
}
// Слишком быстрая отправка похожа на бота. Человек после этого просто нажмёт кнопку ещё раз.
$elapsed = isset($_POST['elapsed']) ? (int) $_POST['elapsed'] : 0;
if ($elapsed < $CONFIG['min_fill_ms']) {
    fail(422, 'Проверьте номер телефона и нажмите кнопку ещё раз.');
}
$phone = clean_phone(isset($_POST['phone']) ? $_POST['phone'] : '');
if (!$phone) {
    fail(422, 'Введите телефон с кодом, например +375 29 123-45-67.');
}
$photos = checked_photos($CONFIG);
// Место в лимите занимаем только для заявки, прошедшей проверки, и до отправки письма.
if (!take_slot('ip:' . ip_key(client_ip()), $CONFIG['rate_limit'], $CONFIG['rate_window'])) {
    fail(429, 'Слишком много заявок подряд. Подождите 10 минут или ' . mb_strtolower(CALL_US, 'UTF-8'));
}
// Общий счётчик: до global_alert молча, выше раз в час предупреждение в лог, выше global_max отказ.
// Потолок намного выше обычного числа заявок, чтобы бот не мог легко закрыть форму для клиентов.
if (!take_slot('all', $CONFIG['global_max'], 3600)) {
    fail(429, 'Сейчас заявки временно не принимаются. ' . CALL_US);
}
if (!take_slot('all-alert', $CONFIG['global_alert'], 3600) && take_slot('all-alert-log', 1, 3600)) {
    error_log('send.php: больше ' . $CONFIG['global_alert'] . ' заявок за час, возможна атака ботов');
}
$note = mb_substr(trim(strip_tags(isset($_POST['pos-name']) ? $_POST['pos-name'] : 'Форма на сайте')), 0, 120, 'UTF-8');
$page = filter_var(isset($_POST['page']) ? $_POST['page'] : '', FILTER_VALIDATE_URL) ?: '';

if (!load_phpmailer($CONFIG['phpmailer'])) {
    error_log('send.php: PHPMailer не найден, проверьте путь в send-config.php');
    fail(500, 'Заявка не отправлена: ошибка на сайте. ' . CALL_US);
}

$mail = new PHPMailer\PHPMailer\PHPMailer(true);
try {
    if ($CONFIG['smtp']) {
        $smtp = $CONFIG['smtp'];
        $mail->isSMTP();
        $mail->Host = $smtp['host'];
        $mail->Port = (int) $smtp['port'];
        $mail->SMTPAuth = !empty($smtp['user']);
        $mail->Username = isset($smtp['user']) ? $smtp['user'] : '';
        $mail->Password = isset($smtp['pass']) ? $smtp['pass'] : '';
        $mail->SMTPSecure = isset($smtp['secure']) ? $smtp['secure'] : 'ssl';
    }
    $mail->CharSet = 'UTF-8';
    $mail->setFrom($CONFIG['from'], $CONFIG['from_name']);
    $mail->addAddress($CONFIG['to']);
    $mail->Subject = 'Заявка на оценку ремонта: ' . $phone;
    list($html, $text) = letter($phone, $photos, $page, $note);
    $mail->isHTML(true);
    $mail->Body = $html;
    $mail->AltBody = $text;
    foreach ($photos as $photo) {
        $mail->addAttachment($photo['path'], $photo['name'], 'base64', $photo['mime']);
    }
    $mail->send();
} catch (Exception $e) {
    error_log('send.php: ' . $mail->ErrorInfo);
    fail(502, 'Письмо не отправилось. Попробуйте ещё раз через минуту или ' . mb_strtolower(CALL_US, 'UTF-8'));
}

reply(200, ['ok' => true]);
