/*
  Маска белорусского номера для полей с data-mask: +375 (29) 123-45-67.
  Номер, набранный через 80, переводится в +375. Курсор остаётся после той же цифры.
*/
(function () {
  'use strict';
  var PREFIX = '375';
  var LENGTH = 12;

  function digitsOf(value) {
    var digits = value.replace(/\D/g, '');
    if (!digits) return '';
    if (digits.indexOf('80') === 0) return (PREFIX + digits.slice(2)).slice(0, LENGTH);
    // В поле уже стоит +375, а номер вставили целиком: код страны пришёл дважды.
    if (digits.indexOf(PREFIX + PREFIX) === 0 && digits.length > LENGTH) digits = digits.slice(3);
    // В поле уже стоит +375, а человек набирает номер через 80: 37580… превращаем в 375…
    if (digits.indexOf(PREFIX + '80') === 0) return (PREFIX + digits.slice(5)).slice(0, LENGTH);
    if (digits.indexOf(PREFIX) === 0 || PREFIX.indexOf(digits) === 0) return digits.slice(0, LENGTH);
    return (PREFIX + digits).slice(0, LENGTH);
  }

  // Разделитель добавляется только перед следующей цифрой, поэтому Backspace не застревает на скобке или дефисе.
  function format(digits) {
    if (!digits) return '';
    var out = '+' + digits.slice(0, 3);
    if (digits.length > 3) out += ' (' + digits.slice(3, 5);
    if (digits.length > 5) out += ') ' + digits.slice(5, 8);
    if (digits.length > 8) out += '-' + digits.slice(8, 10);
    if (digits.length > 10) out += '-' + digits.slice(10, 12);
    return out;
  }

  function caretAfter(value, count) {
    if (!count) return 0;
    for (var i = 0, seen = 0; i < value.length; i++) {
      if (/\d/.test(value[i]) && ++seen === count) return i + 1;
    }
    return value.length;
  }

  function apply(input) {
    var before = input.value.slice(0, input.selectionStart || 0).replace(/\D/g, '').length;
    var raw = input.value.replace(/\D/g, '');
    var digits = digitsOf(input.value);
    var shift = digits.length - Math.min(raw.length, LENGTH);
    input.value = format(digits);
    if (document.activeElement === input) {
      var position = caretAfter(input.value, Math.max(0, before + shift));
      input.setSelectionRange(position, position);
    }
  }

  document.querySelectorAll('input[data-mask]').forEach(function (input) {
    input.addEventListener('input', function () { apply(input); input.removeAttribute('aria-invalid'); });
    input.addEventListener('focus', function () { if (!input.value) input.value = '+375 ('; });
    input.addEventListener('blur', function () { if (input.value.replace(/\D/g, '') === PREFIX) input.value = ''; });
  });
})();
