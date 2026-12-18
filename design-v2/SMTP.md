# Почта заявок

Сайт остаётся на HTML. Заявку принимает `mail.php`, спам отсекает `lead-guard.php`, письмо собирает официальный PHPMailer 7.5.0 из `vendor/phpmailer/phpmailer`. Composer на Hoster.by не нужен: библиотека уже лежит в `design-v2/dist`.

PHPMailer 7.5.0 объявляет требование `php >= 5.5.0`. PHP 8.5.14 это требование выполняет. Исходники библиотеки проверены синтаксически, проверка SSL-сертификата в коде не отключается.

## Куда заливать

Содержимое `design-v2/dist` копируется в публичную папку `/www/carolino.by/carolino-new/`.

Пароль кладётся отдельно, вне этой папки:

`/www/carolino.by/private/mail-config.php`

Локальный файл с паролем: `design-v2/private/mail-config.php`. Он не попадает в `dist` и в Git. Образец без пароля: `design-v2/private/mail-config.example.php`.

Отправка идёт так же, как на текущем сайте: Gmail SMTP `smtp.gmail.com`, порт `587`, `secure` = `tls`, ящик `Karolino3000@gmail.com`. Письмо приходит на `karolino2000@gmail.com`. Тема письма: «Клиент хочет:» и название формы. Фотографии уходят вложениями.

На хостинге должны быть включены расширения PHP `openssl`, `mbstring`, `ctype`, `filter` и `hash`. `upload_max_filesize` не меньше 12M, `post_max_size` не меньше 48M.

## Письмо

Получатель: karolino2000@gmail.com. Тема: «Клиент хочет:» и название формы. В письме форма, имя, телефон, марка, страховая и сообщение, если они заполнены. Фотографии приложены отдельными файлами.
