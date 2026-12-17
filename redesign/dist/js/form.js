/*
  Форма заявки. Работает с прежним mail.php: те же поля (name, phone, message,
  car_brand, pos-name, check_val, upload) и тот же ответ «1» при успехе.
  mail.php принимает один файл, поэтому несколько фото собираются в один JPEG.
*/
(function () {
  'use strict';
  var MAX_FILES = 6;
  var MAX_BYTES = 10 * 1024 * 1024;
  var MAX_MESSAGE = 1000;
  var TYPES = /^image\/(jpeg|png|webp)$/;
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

  function toJpeg(canvas) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (blob) {
        if (blob) resolve(new File([blob], 'foto-povrezhdeniy.jpg', { type: 'image/jpeg' }));
        else reject(new Error('Не удалось подготовить фото. Отправьте заявку без них или позвоните нам.'));
      }, 'image/jpeg', 0.85);
    });
  }

  function buildSheet(images) {
    var single = images.length === 1;
    var columns = single ? 1 : 2;
    var width = single ? 2000 : 1200;
    var height = single ? Math.round(2000 * images[0].naturalHeight / images[0].naturalWidth) : 900;
    var canvas = document.createElement('canvas');
    canvas.width = width * columns;
    canvas.height = height * Math.ceil(images.length / columns);
    var context = canvas.getContext('2d');
    context.fillStyle = '#fff';
    context.fillRect(0, 0, canvas.width, canvas.height);
    images.forEach(function (image, index) {
      var scale = Math.min(width / image.naturalWidth, height / image.naturalHeight);
      var w = image.naturalWidth * scale;
      var h = image.naturalHeight * scale;
      context.drawImage(image, (index % columns) * width + (width - w) / 2, Math.floor(index / columns) * height + (height - h) / 2, w, h);
    });
    return toJpeg(canvas);
  }

  function preparePhotos(files) {
    if (!files.length) return Promise.resolve(null);
    if (files.length === 1 && files[0].size <= MAX_BYTES) return Promise.resolve(files[0]);
    return Promise.all(files.map(loadImage)).then(buildSheet);
  }

  function phoneIsValid(value) {
    var digits = value.replace(/\D/g, '');
    if (digits.indexOf('375') === 0) return /^375(15|16|17|21|22|23|24|25|29|33|44)\d{7}$/.test(digits);
    return digits.length >= 10 && digits.length <= 15;
  }

  function text(form) { return form.elements.message ? form.elements.message.value.trim() : ''; }

  function buildMessage(form, count) {
    var extra = [];
    var insurance = form.elements.insurance;
    if (insurance && insurance.value) extra.push('Страховой случай: ' + insurance.value + '.');
    if (count > 1) extra.push('Фото: ' + count + ' шт. в одном файле.');
    return [text(form) || (count ? '' : form.dataset.default || '')].concat(extra).filter(Boolean).join('\n').slice(0, MAX_MESSAGE);
  }

  function send(form, photo, count) {
    var data = new FormData();
    ['name', 'phone', 'car_brand', 'pos-name', 'check_val'].forEach(function (name) {
      if (form.elements[name]) data.append(name, form.elements[name].value.trim());
    });
    data.append('message', buildMessage(form, count));
    if (photo) data.append('upload', photo, photo.name);
    var abort = new AbortController();
    var timer = setTimeout(function () { abort.abort(); }, 90000);
    return fetch('mail.php', { method: 'POST', body: data, signal: abort.signal, headers: { 'X-Requested-With': 'XMLHttpRequest' } })
      .then(function (response) {
        return response.text().then(function (text) {
          if (response.ok && text.trim() === '1') return;
          var explained = [422, 429, 502, 503].indexOf(response.status) !== -1 && text && text.length < 300;
          throw new Error(explained ? text : 'Заявка не отправлена. Попробуйте ещё раз или позвоните: +375 33 622-52-22.');
        });
      })
      .catch(function (error) {
        if (error.name === 'AbortError' || error instanceof TypeError) throw new Error('Нет связи с сервером. Проверьте интернет или позвоните: +375 33 622-52-22.');
        throw error;
      })
      .finally(function () { clearTimeout(timer); });
  }

  function setup(form) {
    var input = form.querySelector('input[type=file]');
    var drop = form.querySelector('.drop');
    var list = form.querySelector('.thumbs');
    var status = form.querySelector('.form__status');
    var button = form.querySelector('[type=submit]');
    var files = [];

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
      if (button.disabled || form.elements.check_val.value) return;
      if (!phoneIsValid(form.elements.phone.value)) {
        say('Введите телефон с кодом, например +375 29 123-45-67.', 'error');
        form.elements.phone.focus();
        return;
      }
      if (!files.length && !text(form) && !form.dataset.default) {
        say('Опишите повреждения или приложите фото.', 'error');
        form.elements.message.focus();
        return;
      }
      button.disabled = true;
      say('Отправляем заявку…');
      preparePhotos(files)
        .then(function (photo) {
          if (photo && photo.size > MAX_BYTES) throw new Error('Фото слишком большие. Уберите часть и отправьте ещё раз.');
          return send(form, photo, files.length);
        })
        .then(function () {
          form.reset();
          files = [];
          draw();
          say('Заявка отправлена. Мы перезвоним по указанному номеру в рабочее время.', 'ok');
          track('generate_lead');
        })
        .catch(function (error) { say(error.message, 'error'); })
        .finally(function () { button.disabled = false; });
    });
  }

  document.querySelectorAll('form[data-lead]').forEach(setup);
})();
