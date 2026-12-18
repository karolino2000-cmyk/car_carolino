/*
  Заявка уходит через рабочую почту сайта: телефон, текст и фото.
  Телефон принимается только как белорусский номер с кодом +375.
*/
(function () {
  'use strict';
  var MAX_FILES = 6;
  var MAX_BYTES = 10 * 1024 * 1024;
  var MAX_MESSAGE = 1000;
  var TYPES = /^image\/(jpeg|png|webp)$/;
  var MAX_SIDE = 1600;
  var ENDPOINT = 'https://carolino.by/mail.php';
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

  function toJpeg(canvas, name) {
    return new Promise(function (resolve, reject) {
      canvas.toBlob(function (blob) {
        if (blob) resolve(new File([blob], name, { type: 'image/jpeg' }));
        else reject(new Error('Не удалось подготовить фото. Уберите его и отправьте ещё раз.'));
      }, 'image/jpeg', 0.82);
    });
  }

  function prepareUpload(files) {
    if (!files.length) return Promise.resolve(null);
    return Promise.all(files.map(loadImage)).then(function (images) {
      var columns = images.length === 1 ? 1 : 2;
      var cellWidth = images.length === 1 ? MAX_SIDE : 900;
      var cellHeight = images.length === 1
        ? Math.max(1, Math.round(MAX_SIDE * images[0].naturalHeight / images[0].naturalWidth))
        : 700;
      var canvas = document.createElement('canvas');
      canvas.width = cellWidth * columns;
      canvas.height = cellHeight * Math.ceil(images.length / columns);
      var context = canvas.getContext('2d');
      context.fillStyle = '#fff';
      context.fillRect(0, 0, canvas.width, canvas.height);
      images.forEach(function (image, index) {
        var scale = Math.min(cellWidth / image.naturalWidth, cellHeight / image.naturalHeight, 1);
        var width = image.naturalWidth * scale;
        var height = image.naturalHeight * scale;
        context.drawImage(
          image,
          (index % columns) * cellWidth + (cellWidth - width) / 2,
          Math.floor(index / columns) * cellHeight + (cellHeight - height) / 2,
          width,
          height
        );
      });
      return toJpeg(canvas, 'foto.jpg');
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

  function hidden(form, name, value) {
    var input = document.createElement('input');
    input.type = 'hidden';
    input.name = name;
    input.value = value;
    form.appendChild(input);
  }

  function send(form, files) {
    return prepareUpload(files).then(function (photo) {
      if (photo && photo.size > MAX_BYTES) throw new Error('Фото слишком большие. Уберите часть и отправьте ещё раз.');
      var phone = field(form, 'phone');
      var message = [text(form) || form.dataset.default || 'Нужна оценка ремонта.'];
      if (field(form, 'name')) message.push('Имя: ' + field(form, 'name'));
      if (field(form, 'car_brand')) message.push('Марка и модель: ' + field(form, 'car_brand'));
      if (field(form, 'insurance')) message.push('Страховой случай: ' + field(form, 'insurance'));
      if (field(form, 'pos-name')) message.push('Форма: ' + field(form, 'pos-name'));
      message.push('Страница: ' + location.href);
      var frame = document.createElement('iframe');
      var post = document.createElement('form');
      frame.name = 'lead-frame-' + Date.now();
      frame.hidden = true;
      post.method = 'post';
      post.action = ENDPOINT;
      post.target = frame.name;
      post.enctype = 'multipart/form-data';
      post.acceptCharset = 'UTF-8';
      post.setAttribute('aria-hidden', 'true');
      hidden(post, 'check_val', '');
      hidden(post, 'phone', phone);
      hidden(post, 'name', field(form, 'name'));
      hidden(post, 'car_brand', field(form, 'car_brand'));
      hidden(post, 'pos-name', field(form, 'pos-name'));
      hidden(post, 'message', message.join('\n').slice(0, MAX_MESSAGE));
      if (photo) {
        var input = document.createElement('input');
        var transfer = new DataTransfer();
        input.type = 'file';
        input.name = 'upload';
        transfer.items.add(photo);
        input.files = transfer.files;
        post.appendChild(input);
      }
      document.body.appendChild(post);
      return new Promise(function (resolve, reject) {
        var started = false;
        var timer = setTimeout(function () {
          reject(new Error('Заявка не отправилась. Попробуйте ещё раз или позвоните: +375 33 622-52-22.'));
        }, 25000);
        frame.addEventListener('load', function () {
          if (!started) {
            started = true;
            post.submit();
            return;
          }
          clearTimeout(timer);
          resolve();
        });
        document.body.appendChild(frame);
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
      buttonText.textContent = on ? 'Заявка отправляется' : idleText;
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
      say('Заявка отправляется');
      send(form, files)
        .then(function () {
          form.reset();
          files = [];
          draw();
          say('Заявка отправлена. Мы перезвоним по указанному номеру.', 'ok');
          track('generate_lead');
        })
        .catch(function (error) { say(error.message, 'error'); })
        .finally(function () { setBusy(false); });
    });
  }

  document.querySelectorAll('form[data-lead]').forEach(setup);
  if (new URLSearchParams(location.search).get('sent') === '1') {
    document.querySelectorAll('form[data-lead] .form__status').forEach(function (status) {
      status.textContent = 'Заявка отправлена. Мы перезвоним по указанному номеру.';
      status.dataset.kind = 'ok';
    });
  }
})();
