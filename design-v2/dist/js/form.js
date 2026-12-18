/*
  Заявка уходит письмом на karolino2000@gmail.com: телефон, текст и фото.
  Сервер сайта не нужен: браузер отправляет форму через FormSubmit.
  Телефон принимается только как белорусский номер с кодом +375.
*/
(function () {
  'use strict';
  var MAX_FILES = 6;
  var MAX_BYTES = 10 * 1024 * 1024;
  var MAX_MESSAGE = 1000;
  var TYPES = /^image\/(jpeg|png|webp)$/;
  var MAX_SIDE = 1600;
  var MAIL = 'karolino2000@gmail.com';
  var ENDPOINT = 'https://formsubmit.co/ajax/' + MAIL;
  var CODES = /^(15|16|17|21|22|23|24|25|29|33|44)$/;
  var track = window.ACG_TRACK || function () {};

  function loadImage(file) {
    return new Promise(function (resolve, reject) {
      var image = new Image();
      var url = URL.createObjectURL(file);
      image.onload = function () { URL.revokeObjectURL(url); resolve(image); };
      image.onerror = function () { URL.revokeObjectURL(url); reject(new Error('Не удалось открыть фото «' + file.name + '». Выберите другое.')); };
      image.src = url;
    });
  }

  function shrink(file, index) {
    return loadImage(file).then(function (image) {
      var scale = Math.min(1, MAX_SIDE / Math.max(image.naturalWidth, image.naturalHeight));
      if (scale === 1 && file.type === 'image/jpeg' && file.size <= 2 * 1024 * 1024) return file;
      var canvas = document.createElement('canvas');
      canvas.width = Math.round(image.naturalWidth * scale);
      canvas.height = Math.round(image.naturalHeight * scale);
      canvas.getContext('2d').drawImage(image, 0, 0, canvas.width, canvas.height);
      return new Promise(function (resolve, reject) {
        canvas.toBlob(function (blob) {
          if (blob) resolve(new File([blob], 'foto-' + (index + 1) + '.jpg', { type: 'image/jpeg' }));
          else reject(new Error('Не удалось подготовить фото «' + file.name + '». Уберите его и отправьте ещё раз.'));
        }, 'image/jpeg', 0.82);
      });
    });
  }

  function phoneDigits(value) {
    return String(value || '').replace(/\D/g, '');
  }

  function phoneIsValid(value) {
    var digits = phoneDigits(value);
    return digits.length === 12 && digits.indexOf('375') === 0 && CODES.test(digits.slice(3, 5));
  }

  function text(form) { return form.elements.message ? form.elements.message.value.trim() : ''; }

  function field(form, name) {
    return form.elements[name] ? form.elements[name].value.trim() : '';
  }

  function parseJson(value) {
    try { return JSON.parse(value); } catch (error) { return null; }
  }

  function sendError(message) {
    if (/activat/i.test(message || '')) {
      return 'Чтобы письма начали приходить, откройте письмо на ' + MAIL + ' и нажмите Activate Form. Затем отправьте заявку ещё раз.';
    }
    return message || 'Письмо не отправилось. Попробуйте ещё раз или позвоните: +375 33 622-52-22.';
  }

  function send(form, files) {
    return Promise.all(files.map(shrink)).then(function (photos) {
      var total = photos.reduce(function (sum, photo) { return sum + photo.size; }, 0);
      if (total > MAX_BYTES) throw new Error('Фото слишком большие. Уберите часть и отправьте ещё раз.');
      var phone = field(form, 'phone');
      var message = [text(form) || form.dataset.default || 'Нужна оценка ремонта.'];
      if (field(form, 'name')) message.push('Имя: ' + field(form, 'name'));
      if (field(form, 'car_brand')) message.push('Марка и модель: ' + field(form, 'car_brand'));
      if (field(form, 'insurance')) message.push('Страховой случай: ' + field(form, 'insurance'));
      if (field(form, 'pos-name')) message.push('Форма: ' + field(form, 'pos-name'));
      message.push('Страница: ' + location.href);
      var data = new FormData();
      data.append('_subject', 'Заявка с сайта ACG: ' + phone);
      data.append('_template', 'table');
      data.append('_captcha', 'false');
      data.append('phone', phone);
      data.append('message', message.join('\n').slice(0, MAX_MESSAGE + 400));
      data.append('page', location.href);
      photos.forEach(function (photo) { data.append('attachment', photo, photo.name); });
      var abort = new AbortController();
      var timer = setTimeout(function () { abort.abort(); }, 180000);
      return fetch(ENDPOINT, { method: 'POST', body: data, signal: abort.signal, headers: { Accept: 'application/json' } })
        .catch(function () { throw new Error('Нет связи. Проверьте интернет или позвоните: +375 33 622-52-22.'); })
        .finally(function () { clearTimeout(timer); })
        .then(function (response) {
          return response.text().then(function (body) {
            var json = parseJson(body) || {};
            if (response.ok && (json.success === true || json.success === 'true')) return;
            throw new Error(sendError(json.message));
          });
        });
    });
  }

  function setup(form) {
    var input = form.querySelector('input[type=file]');
    var drop = form.querySelector('.drop, .quick__drop');
    var list = form.querySelector('.thumbs');
    var status = form.querySelector('.form__status');
    var button = form.querySelector('[type=submit]');
    var phone = form.elements.phone;
    var files = [];
    var busy = false;
    var buttonText = button.querySelector('.btn__text') || button;
    var idleText = buttonText.textContent;
    phone.setAttribute('data-mask', '');
    phone.setAttribute('inputmode', 'numeric');

    function setBusy(on) {
      busy = on;
      button.disabled = on;
      form.setAttribute('aria-busy', String(on));
      buttonText.textContent = on ? 'Отправляем…' : idleText;
    }

    function say(text, kind) { status.textContent = text; status.dataset.kind = kind || ''; }

    function draw() {
      list.textContent = '';
      files.forEach(function (file, index) {
        var item = document.createElement('li');
        var image = document.createElement('img');
        var remove = document.createElement('button');
        image.src = URL.createObjectURL(file);
        image.alt = 'Фото ' + (index + 1);
        image.onload = function () { URL.revokeObjectURL(image.src); };
        remove.type = 'button';
        remove.textContent = '×';
        remove.setAttribute('aria-label', 'Убрать фото ' + (index + 1));
        remove.addEventListener('click', function () { files.splice(index, 1); draw(); });
        item.append(image, remove);
        list.append(item);
      });
    }

    function add(selected) {
      var good = selected.filter(function (file) { return TYPES.test(file.type); });
      var total = files.length + good.length;
      files = files.concat(good).slice(0, MAX_FILES);
      if (good.length < selected.length) say('Подходят только фото JPG, PNG и WebP.', 'error');
      else if (total > MAX_FILES) say('Можно приложить до ' + MAX_FILES + ' фото, лишние не добавлены.', 'error');
      else say('');
      if (good.length) track('photo_attach');
      draw();
    }

    input.addEventListener('change', function () { add(Array.from(input.files)); input.value = ''; });
    ['dragover', 'dragleave', 'drop'].forEach(function (type) {
      drop.addEventListener(type, function (event) {
        event.preventDefault();
        drop.classList.toggle('is-over', type === 'dragover');
        if (type === 'drop') add(Array.from(event.dataTransfer.files));
      });
    });

    form.addEventListener('submit', function (event) {
      event.preventDefault();
      if (busy || form.elements.check_val.value) return;
      if (!phoneIsValid(phone.value)) {
        say('Введите номер цифрами: код +375 и 9 цифр, например +375 (29) 123-45-67.', 'error');
        phone.setAttribute('aria-invalid', 'true');
        phone.focus();
        return;
      }
      phone.removeAttribute('aria-invalid');
      if (!files.length && !text(form) && !form.dataset.default) {
        say('Опишите повреждения или приложите фото.', 'error');
        form.elements.message.focus();
        return;
      }
      setBusy(true);
      say(files.length ? 'Отправляем письмо с текстом и фото на ' + MAIL + '…' : 'Отправляем письмо на ' + MAIL + '…');
      send(form, files)
        .then(function () {
          form.reset();
          files = [];
          draw();
          say('Заявка отправлена на ' + MAIL + '. Мы перезвоним по указанному номеру.', 'ok');
          track('generate_lead');
        })
        .catch(function (error) { say(error.message, 'error'); })
        .finally(function () { setBusy(false); });
    });
  }

  document.querySelectorAll('form[data-lead]').forEach(setup);
})();
