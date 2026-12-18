<?php
/*
  Скопируйте этот файл на сервере в send-config.php рядом с send.php
  и впишите ящик и пароль. send-config.php не коммитится и не должен лежать в GitHub.

  Hoster.by, ISPmanager, каталог сайта /www/carolino.by/carolino-new/ :
  1. В разделе «Почта» создайте ящик noreply@carolino.by.
  2. SMTP-сервер обычно mail.carolino.by. Порт 465 и шифрование ssl,
     либо порт 587 и шифрование tls. Логин — полный адрес ящика.
  3. В PHP-настройках сайта: upload_max_filesize не меньше 12M, post_max_size не меньше 48M.
  4. Залейте содержимое design-v2/dist в /www/carolino.by/carolino-new/.
  5. Создайте send-config.php уже на сервере, не в репозитории.

  Пока smtp не указан, PHPMailer пробует почту самого хостинга. До Gmail она часто не доходит,
  поэтому для рабочей отправки нужен SMTP ящика на домене.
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
