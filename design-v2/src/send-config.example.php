<?php
/*
  Пример настроек send.php. Скопируйте в send-config.php рядом с send.php и укажите свои значения.
  Нужны только те ключи, которые отличаются от значений по умолчанию в send.php.
*/
return [
    // Ящик на домене сайта: так письма реже попадают в спам.
    'from' => 'noreply@carolino.by',
    // Если PHPMailer лежит не в vendor/ и не в PHPMailer/src, укажите путь к его папке src:
    // 'phpmailer' => [__DIR__ . '/lib/PHPMailer/src'],
    // Отправка через SMTP вместо функции mail() хостинга:
    // 'smtp' => ['host' => 'smtp.yandex.ru', 'port' => 465, 'user' => 'noreply@carolino.by', 'pass' => '...', 'secure' => 'ssl'],
];
