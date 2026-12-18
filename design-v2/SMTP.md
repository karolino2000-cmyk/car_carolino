# Почта заявок

Сайт остаётся на HTML. Заявку принимает `mail.php`, спам отсекает `lead-guard.php`, письмо собирает официальный PHPMailer 7.5.0 из `vendor/phpmailer/phpmailer`. Composer на Hoster.by не нужен: библиотека уже лежит в `design-v2/dist`.

PHPMailer 7.5.0 объявляет требование `php >= 5.5.0`. PHP 8.5.14 это требование выполняет. Исходники библиотеки проверены синтаксически, проверка SSL-сертификата в коде не отключается.

## Куда заливать

Содержимое `design-v2/dist` копируется в публичную папку `/www/carolino.by/carolino-new/`.

Пароль кладётся отдельно, вне этой папки:

`/www/carolino.by/private/mail-config.php`

Образец без пароля: `design-v2/private/mail-config.example.php`. В `pass` впишите пароль ящика `noreply@carolino.by`. Если панель показывает другой SMTP-сервер, укажите его. Порт 465 и `secure` = `ssl`, либо порт 587 и `secure` = `tls`.

На хостинге должны быть включены расширения PHP `openssl`, `mbstring`, `ctype`, `filter` и `hash`. `upload_max_filesize` не меньше 12M, `post_max_size` не меньше 48M.

## Письмо

Получатель: karolino2000@gmail.com. Тема: «Новая заявка на оценку ремонта — ACG». В письме телефон, имя и комментарий, если они есть в форме, дата и время, а фотографии приложены отдельными файлами.
