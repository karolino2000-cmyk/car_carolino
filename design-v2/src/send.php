<?php
/*
  Заявка с форм сайта. Страницы остаются HTML: браузер шлёт FormData на этот файл.
  Письмо собирает PHPMailer и отправляет на почту сервиса.
  Ответ JSON: {"ok":true} или {"ok":false,"error":"текст для клиента"}.

  Пароль SMTP лежит только в send-config.php рядом с этим файлом и не попадает в git.
  Пример настроек: send-config.example.php. Инструкция: ../SMTP.md
*/

$CONFIG = [
    'to'          => 'karolino2000@gmail.com',
    'from'        => 'noreply@carolino.by',
    'from_name'   => 'Сайт ACG',
    'subject'     => 'Новая заявка на оценку ремонта — ACG',
    'phpmailer'   => [__DIR__ . '/PHPMailer/src', __DIR__ . '/vendor/autoload.php'],
    'smtp'        => null,
    'max_files'   => 10,
    'max_file'    => 10 * 1024 * 1024,
    'max_total'   => 40 * 1024 * 1024,
    'max_pixels'  => 40 * 1000 * 1000,
    'max_message' => 1000,
    'min_fill_ms' => 1500,
    'rate_limit'  => 5,
    'rate_window' => 600,
    'phone_limit' => 3,
];
if (is_file(__DIR__ . '/send-config.php')) {
    $CONFIG = array_replace($CONFIG, (array) require __DIR__ . '/send-config.php');
}

date_default_timezone_set('Europe/Minsk');

const CALL_US = 'Позвоните нам: +375 33 622-52-22.';
const TYPES = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];

ini_set('display_errors', '0');
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Referrer-Policy: no-referrer');
header('Cache-Control: no-store');

set_exception_handler(function ($error) {
    error_log('send.php: ' . $error->getMessage());
    if (!headers_sent()) {
        http_response_code(500);
        header('Content-Type: application/json; charset=utf-8');
    }
    echo json_encode(['ok' => false, 'error' => 'Заявка не отправилась. Попробуйте ещё раз или позвоните: +375 33 622-52-22.'], JSON_UNESCAPED_UNICODE);
    exit;
});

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

function clean_phone($value)
{
    $digits = preg_replace('/\D+/', '', (string) $value);
    if (strpos($digits, '80') === 0 && strlen($digits) === 11) {
        $digits = '375' . substr($digits, 2);
    }
    if (!preg_match('/^375(15|16|17|21|22|23|24|25|29|33|44)(\d{3})(\d{2})(\d{2})$/', $digits, $m)) {
        return null;
    }
    return "+375 ($m[1]) $m[2]-$m[3]-$m[4]";
}

function plain($value, $limit)
{
    $text = trim(strip_tags((string) $value));
    $text = preg_replace('/\s+/u', ' ', $text);
    if (function_exists('mb_substr')) {
        return mb_substr($text, 0, $limit, 'UTF-8');
    }
    return substr($text, 0, $limit);
}

function take_slot($key, $limit, $window)
{
    $handle = @fopen(sys_get_temp_dir() . '/acg-send-' . hash('sha256', $key) . '.json', 'c+');
    if (!$handle) {
        return true;
    }
    flock($handle, LOCK_EX);
    $now = time();
    $times = json_decode((string) stream_get_contents($handle), true);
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

function file_bag()
{
    foreach (['upload', 'photos'] as $key) {
        if (!empty($_FILES[$key]['name'])) {
            return $_FILES[$key];
        }
    }
    return null;
}

function one_level($bag)
{
    if (!is_array($bag['name'])) {
        foreach ($bag as $field => $value) {
            $bag[$field] = [$value];
        }
    }
    return $bag;
}

function safe_filename($name, $ext, $index)
{
    $base = pathinfo((string) $name, PATHINFO_FILENAME);
    $base = preg_replace('/[^\p{L}\p{N}._-]+/u', '-', $base);
    $base = trim((string) $base, '.-');
    if ($base === '') {
        $base = 'foto-' . $index;
    }
    if (function_exists('mb_substr')) {
        $base = mb_substr($base, 0, 60, 'UTF-8');
    }
    return $base . '.' . $ext;
}

function checked_photos(array $config)
{
    $bag = file_bag();
    if (!$bag) {
        return [];
    }
    $f = one_level($bag);
    $count = count($f['name']);
    if ($count > $config['max_files']) {
        fail(422, 'Можно отправить до 10 фотографий.');
    }
    $photos = [];
    $seen = [];
    $total = 0;
    for ($i = 0; $i < $count; $i++) {
        if ($f['error'][$i] === UPLOAD_ERR_NO_FILE) {
            continue;
        }
        if (in_array($f['error'][$i], [UPLOAD_ERR_INI_SIZE, UPLOAD_ERR_FORM_SIZE], true) || $f['size'][$i] > $config['max_file']) {
            fail(422, 'Фотография должна быть непустой и не больше 10 МБ.');
        }
        if ($f['error'][$i] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'][$i]) || !$f['size'][$i]) {
            fail(422, 'Фото не загрузилось. Попробуйте ещё раз.');
        }
        $info = @getimagesize($f['tmp_name'][$i]);
        $mime = is_array($info) && isset($info['mime']) ? $info['mime'] : '';
        $ext = strtolower(pathinfo((string) $f['name'][$i], PATHINFO_EXTENSION));
        $extOk = in_array($ext, ['jpg', 'jpeg', 'png', 'webp'], true);
        if (!$extOk || !isset(TYPES[$mime]) || $info === false) {
            fail(422, 'Выберите фотографию JPG, PNG или WebP.');
        }
        if ($info[0] * $info[1] > $config['max_pixels']) {
            fail(422, 'Нужно фото JPG, PNG или WebP до 10 МБ и 40 мегапикселей.');
        }
        $hash = hash_file('sha256', $f['tmp_name'][$i]);
        if (isset($seen[$hash])) {
            fail(422, 'Выберите разные фотографии без повторов.');
        }
        $seen[$hash] = true;
        $total += $f['size'][$i];
        if ($total > $config['max_total']) {
            fail(422, 'Фото слишком большие. Уберите часть и отправьте ещё раз.');
        }
        $photos[] = [
            'path' => $f['tmp_name'][$i],
            'name' => safe_filename($f['name'][$i], TYPES[$mime], count($photos) + 1),
            'mime' => $mime,
        ];
    }
    $n = count($photos);
    if ($n > 0 && $n < 3) {
        fail(422, 'Добавьте ещё ' . (3 - $n) . ' фото или удалите снимки и опишите повреждение.');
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
        if (class_exists('PHPMailer\\PHPMailer\\PHPMailer')) {
            return true;
        }
    }
    return false;
}

function same_site()
{
    $origin = isset($_SERVER['HTTP_ORIGIN']) ? $_SERVER['HTTP_ORIGIN'] : '';
    if ($origin === '') {
        return true;
    }
    $host = isset($_SERVER['HTTP_HOST']) ? preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST']) : '';
    $from = parse_url($origin, PHP_URL_HOST);
    return is_string($from) && strcasecmp($from, $host) === 0;
}

function dry_run()
{
    return getenv('ACG_MAIL_DRY') === '1' && in_array(client_ip(), ['127.0.0.1', '::1'], true);
}

function row($label, $value)
{
    return [$label, $value];
}

if (!isset($_SERVER['REQUEST_METHOD']) || $_SERVER['REQUEST_METHOD'] !== 'POST') {
    header('Allow: POST');
    fail(405, 'Заявка принимается только из формы на сайте.');
}
if (!same_site()) {
    fail(403, 'Заявка принимается только с сайта ACG.');
}
if (empty($_POST) && empty($_FILES) && !empty($_SERVER['CONTENT_LENGTH'])) {
    fail(413, 'Фото слишком большие. Уберите часть и отправьте ещё раз.');
}
if (!empty($_POST['check_val'])) {
    reply(200, ['ok' => true]);
}
$elapsed = isset($_POST['elapsed']) ? (int) $_POST['elapsed'] : 0;
if ($elapsed < $CONFIG['min_fill_ms']) {
    fail(422, 'Подождите секунду и нажмите кнопку ещё раз.');
}

$phone = clean_phone(isset($_POST['phone']) ? $_POST['phone'] : '');
if (!$phone) {
    fail(422, 'Введите корректный телефон с кодом страны, например +375 29 123-45-67.');
}
$name = plain(isset($_POST['name']) ? $_POST['name'] : '', 80);
$car = plain(isset($_POST['car_brand']) ? $_POST['car_brand'] : '', 80);
$message = plain(isset($_POST['message']) ? $_POST['message'] : '', $CONFIG['max_message']);
$place = plain(isset($_POST['pos-name']) ? $_POST['pos-name'] : '', 120);
$insurance = plain(isset($_POST['insurance']) ? $_POST['insurance'] : '', 40);
$allowedInsurance = ['автогражданка', 'КАСКО', 'нет, за свой счёт', 'нужна консультация'];
if ($insurance !== '' && !in_array($insurance, $allowedInsurance, true)) {
    $insurance = '';
}
$photos = checked_photos($CONFIG);
if ($message === '' && !$photos) {
    fail(422, 'Опишите повреждение или прикрепите минимум 3 фото.');
}
if (!take_slot('ip:' . ip_key(client_ip()), $CONFIG['rate_limit'], $CONFIG['rate_window'])
    || !take_slot('phone:' . preg_replace('/\D+/', '', $phone), $CONFIG['phone_limit'], $CONFIG['rate_window'])) {
    fail(429, 'Слишком много заявок подряд. Подождите 10 минут или позвоните: +375 33 622-52-22.');
}

if (!load_phpmailer($CONFIG['phpmailer'])) {
    error_log('send.php: PHPMailer не найден');
    fail(500, 'Заявка не отправилась: ошибка на сайте. ' . CALL_US);
}

$when = date('d.m.Y H:i');
$rows = [row('Телефон', $phone), row('Дата и время', $when)];
if ($name !== '') {
    $rows[] = row('Имя', $name);
}
if ($car !== '') {
    $rows[] = row('Автомобиль', $car);
}
if ($insurance !== '') {
    $rows[] = row('Страховая', $insurance);
}
if ($message !== '') {
    $rows[] = row('Комментарий', $message);
}
if ($place !== '') {
    $rows[] = row('Форма', $place);
}
$rows[] = row('Фото', $photos ? count($photos) . ' во вложении' : 'нет');

$html = '<h2 style="font-family:Arial,sans-serif">Новая заявка на оценку ремонта</h2><table cellpadding="6" style="font-family:Arial,sans-serif;font-size:15px;border-collapse:collapse">';
$text = "Новая заявка на оценку ремонта — ACG\n\n";
foreach ($rows as $item) {
    $safe = htmlspecialchars($item[1], ENT_QUOTES, 'UTF-8');
    if ($item[0] === 'Телефон') {
        $safe = '<a href="tel:+' . preg_replace('/\D+/', '', $item[1]) . '"><b>' . $safe . '</b></a>';
    }
    $html .= '<tr><td style="color:#666">' . $item[0] . '</td><td>' . $safe . '</td></tr>';
    $text .= $item[0] . ': ' . $item[1] . "\n";
}
$html .= '</table>';

$mail = new PHPMailer\PHPMailer\PHPMailer(true);
try {
    $smtp = $CONFIG['smtp'];
    if (is_array($smtp) && !empty($smtp['host'])) {
        $mail->isSMTP();
        $mail->Host = $smtp['host'];
        $mail->Port = (int) $smtp['port'];
        $mail->SMTPAuth = !empty($smtp['user']);
        $mail->Username = isset($smtp['user']) ? (string) $smtp['user'] : '';
        $mail->Password = isset($smtp['pass']) ? (string) $smtp['pass'] : '';
        $secure = isset($smtp['secure']) ? $smtp['secure'] : 'ssl';
        $mail->SMTPSecure = $secure === 'tls' ? PHPMailer\PHPMailer\PHPMailer::ENCRYPTION_STARTTLS : PHPMailer\PHPMailer\PHPMailer::ENCRYPTION_SMTPS;
    }
    $mail->CharSet = 'UTF-8';
    $mail->setFrom($CONFIG['from'], $CONFIG['from_name']);
    $mail->addAddress($CONFIG['to']);
    $mail->Subject = $CONFIG['subject'];
    $mail->isHTML(true);
    $mail->Body = $html;
    $mail->AltBody = $text;
    foreach ($photos as $photo) {
        $mail->addAttachment($photo['path'], $photo['name'], 'base64', $photo['mime']);
    }
    if (dry_run()) {
        reply(200, ['ok' => true]);
    }
    $mail->send();
} catch (Exception $e) {
    error_log('send.php: ' . $mail->ErrorInfo);
    fail(502, 'Письмо не отправилось. Попробуйте ещё раз через минуту или позвоните: +375 33 622-52-22.');
}

reply(200, ['ok' => true]);
