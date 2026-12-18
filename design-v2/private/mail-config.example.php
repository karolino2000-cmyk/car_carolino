<?php
/*
  Это образец. На сервере скопируйте его в
  /www/carolino.by/private/mail-config.php
  — на уровень выше публичной папки /www/carolino.by/carolino-new/.

  В публичную папку и в Git этот файл с паролем класть нельзя.
  Проверка SSL-сертификата SMTP не отключается.
*/
return [
    'to'   => 'karolino2000@gmail.com',
    'from' => 'noreply@carolino.by',
    'smtp' => [
        'host'   => 'mail.carolino.by',
        'port'   => 465,
        'user'   => 'noreply@carolino.by',
        'pass'   => '',
        'secure' => 'ssl',
    ],
];
