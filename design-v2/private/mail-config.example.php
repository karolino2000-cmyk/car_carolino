<?php
/*
  Это образец. На сервере скопируйте его в
  /www/carolino.by/private/mail-config.php
  — на уровень выше публичной папки /www/carolino.by/carolino-new/.

  В публичную папку и в Git этот файл с паролем класть нельзя.
  Проверка SSL-сертификата SMTP не отключается.
*/
return [
    'to'        => 'karolino2000@gmail.com',
    'from'      => 'Karolino3000@gmail.com',
    'from_name' => 'carolino.by',
    'smtp'      => [
        'host'   => 'smtp.gmail.com',
        'port'   => 587,
        'user'   => 'Karolino3000@gmail.com',
        'pass'   => '',
        'secure' => 'tls',
    ],
];
