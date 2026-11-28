'use strict';
(() => {
  const $ = (id) => document.getElementById(id);
  const clamp = (value, min, max) => Math.min(max, Math.max(min, value));

  // Mobile navigation is progressively enhanced; without JS it stays visible.
  document.documentElement.classList.add('js-ready');
  const navToggle = $('nav-toggle');
  const primaryNav = $('primary-nav');
  if (navToggle && primaryNav) {
    const closeNav = () => {
      primaryNav.classList.remove('nav--open');
      navToggle.setAttribute('aria-expanded', 'false');
      navToggle.querySelector('.nav-toggle__icon').textContent = '☰';
    };
    navToggle.addEventListener('click', () => {
      const open = primaryNav.classList.toggle('nav--open');
      navToggle.setAttribute('aria-expanded', String(open));
      navToggle.querySelector('.nav-toggle__icon').textContent = open ? '✕' : '☰';
    });
    primaryNav.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeNav();
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') closeNav();
    });
    window.matchMedia('(min-width: 1051px)').addEventListener('change', (event) => {
      if (event.matches) closeNav();
    });
  }

  // Persisted accessibility preferences.
  const root = document.documentElement;
  const storedSize = clamp(Number(localStorage.getItem('fontScale')) || 100, 85, 140);
  root.style.fontSize = `${storedSize}%`;
  if (localStorage.getItem('theme') === 'dark') document.body.classList.add('dark-theme');
  const changeSize = (delta) => {
    const size = clamp((Number.parseInt(root.style.fontSize, 10) || 100) + delta, 85, 140);
    root.style.fontSize = `${size}%`;
    localStorage.setItem('fontScale', String(size));
  };
  $('font-plus')?.addEventListener('click', () => changeSize(10));
  $('font-minus')?.addEventListener('click', () => changeSize(-10));
  $('theme-toggle')?.addEventListener('click', () => {
    document.body.classList.toggle('dark-theme');
    localStorage.setItem('theme', document.body.classList.contains('dark-theme') ? 'dark' : 'light');
  });

  // Persistent one-hour demonstration countdown (optional assignment item).
  const countdown = $('countdown-value');
  if (countdown) {
    const key = 'pizzeria-demo-deadline';
    let deadline = Number(localStorage.getItem(key));
    if (!Number.isFinite(deadline) || deadline <= 0) {
      deadline = Date.now() + 60 * 60 * 1000;
      localStorage.setItem(key, String(deadline));
    }
    const renderCountdown = () => {
      const seconds = Math.max(0, Math.ceil((deadline - Date.now()) / 1000));
      countdown.textContent = `${String(Math.floor(seconds / 60)).padStart(2, '0')}:${String(seconds % 60).padStart(2, '0')}`;
      if (seconds === 0) countdown.closest('.site-countdown')?.classList.add('is-finished');
    };
    renderCountdown();
    window.setInterval(renderCountdown, 1000);
  }

  // Scroll reveal and subtle 3D card movement.
  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add('visible');
        observer.unobserve(entry.target);
      }
    }), { threshold: 0.08 });
    reveals.forEach((element) => observer.observe(element));
  } else reveals.forEach((element) => element.classList.add('visible'));

  document.querySelectorAll('.tilt-card').forEach((card) => {
    card.addEventListener('pointermove', (event) => {
      const rect = card.getBoundingClientRect();
      const x = (event.clientX - rect.left) / rect.width;
      const y = (event.clientY - rect.top) / rect.height;
      card.style.transform = `perspective(900px) rotateX(${(0.5 - y) * 5}deg) rotateY(${(x - 0.5) * 7}deg) translateY(-3px)`;
    });
    card.addEventListener('pointerleave', () => { card.style.transform = ''; });
  });

  // Banner carousel: each slide is its own link. Rotation pauses without page focus.
  const banner = $('banner-rotator');
  if (banner) {
    const slides = [...banner.querySelectorAll('.banner-slide')];
    let index = Math.max(0, slides.findIndex((slide) => slide.classList.contains('is-active')));
    let timer = null;
    const show = (next) => {
      index = (next + slides.length) % slides.length;
      slides.forEach((slide, i) => {
        slide.classList.toggle('is-active', i === index);
        slide.setAttribute('aria-hidden', i === index ? 'false' : 'true');
        if (i !== index) slide.setAttribute('tabindex', '-1'); else slide.removeAttribute('tabindex');
      });
    };
    const stop = () => { if (timer) window.clearInterval(timer); timer = null; };
    const start = () => {
      stop();
      if (!document.hasFocus() || document.hidden || slides.length < 2) return;
      const interval = clamp(Number($('banner-interval')?.value) || 5, 2, 30) * 1000;
      timer = window.setInterval(() => show(index + 1), interval);
    };
    $('banner-prev')?.addEventListener('click', () => { show(index - 1); start(); });
    $('banner-next')?.addEventListener('click', () => { show(index + 1); start(); });
    $('banner-interval')?.addEventListener('change', start);
    window.addEventListener('focus', start);
    window.addEventListener('blur', stop);
    document.addEventListener('visibilitychange', () => document.hidden ? stop() : start());
    show(index);
    start();
  }

  // Promo validation also stores the valid promo in the server-side session.
  $('promo-form')?.addEventListener('submit', async (event) => {
    event.preventDefault();
    const output = $('promo-result');
    try {
      const response = await fetch(event.currentTarget.action, {
        method: 'POST',
        body: new FormData(event.currentTarget),
        headers: { 'X-Requested-With': 'XMLHttpRequest' }
      });
      const data = await response.json();
      output.textContent = data.valid ? `${data.message} Скидка ${data.discount}%. Код сохранён для корзины.` : (data.message || 'Промокод не принят.');
      output.classList.toggle('is-success', Boolean(data.valid));
      output.classList.toggle('is-error', !data.valid);
    } catch (error) {
      output.textContent = 'Не удалось связаться с сервером.';
      output.classList.add('is-error');
    }
  });
  document.querySelectorAll('[data-copy-code]').forEach((button) => button.addEventListener('click', async () => {
    const code = button.dataset.copyCode;
    try { await navigator.clipboard.writeText(code); button.textContent = 'Скопировано'; }
    catch { button.textContent = `Код: ${code}`; }
  }));

  // Birthday check with age and weekday output.
  $('birth-form')?.addEventListener('submit', (event) => {
    event.preventDefault();
    const input = $('birth-date')?.value;
    const output = $('age-result');
    if (!input) { output.textContent = 'Укажите дату рождения.'; return; }
    const birth = new Date(`${input}T12:00:00`);
    const now = new Date();
    if (Number.isNaN(birth.getTime()) || birth > now) { output.textContent = 'Укажите корректную дату, не находящуюся в будущем.'; return; }
    let age = now.getFullYear() - birth.getFullYear();
    if (now.getMonth() < birth.getMonth() || (now.getMonth() === birth.getMonth() && now.getDate() < birth.getDate())) age -= 1;
    const weekday = new Intl.DateTimeFormat('ru-RU', { weekday: 'long' }).format(birth);
    output.textContent = age >= 18
      ? `Возраст: ${age} лет. День недели рождения: ${weekday}.`
      : `Возраст: ${age} лет. День недели рождения: ${weekday}. Для несовершеннолетнего требуется разрешение родителей.`;
    if (age < 18) window.alert('Внимание: для использования сайта несовершеннолетним требуется разрешение родителей.');
  });

  // Demonstration form uses browser-native validation.
  $('sample-form')?.addEventListener('submit', (event) => {
    event.preventDefault();
    $('sample-form-result').textContent = event.currentTarget.reportValidity()
      ? 'Поля прошли встроенную проверку HTML5.'
      : 'Проверьте обязательные поля и формат значений.';
  });

  // Appearance controls are revealed only after the corresponding checkbox is selected.
  const appearance = {
    textToggle: $('enable-text-color'), textControl: $('text-color-control'), textColor: $('text-color'),
    bgToggle: $('enable-bg-color'), bgControl: $('bg-color-control'), bgColor: $('bg-color'),
    fontRange: $('font-range')
  };
  const applyAppearance = () => {
    if (appearance.textControl) appearance.textControl.hidden = !appearance.textToggle.checked;
    if (appearance.bgControl) appearance.bgControl.hidden = !appearance.bgToggle.checked;
    document.body.style.color = appearance.textToggle?.checked ? appearance.textColor.value : '';
    document.body.style.backgroundColor = appearance.bgToggle?.checked ? appearance.bgColor.value : '';
    if (appearance.fontRange) {
      root.style.fontSize = `${appearance.fontRange.value}%`;
      localStorage.setItem('fontScale', appearance.fontRange.value);
    }
  };
  appearance.textToggle?.addEventListener('change', applyAppearance);
  appearance.bgToggle?.addEventListener('change', applyAppearance);
  appearance.textColor?.addEventListener('input', applyAppearance);
  appearance.bgColor?.addEventListener('input', applyAppearance);
  appearance.fontRange?.addEventListener('input', applyAppearance);
  $('appearance-reset')?.addEventListener('click', () => {
    appearance.textToggle.checked = false;
    appearance.bgToggle.checked = false;
    appearance.fontRange.value = '100';
    document.body.style.color = '';
    document.body.style.backgroundColor = '';
    localStorage.setItem('fontScale', '100');
    applyAppearance();
  });

  // Random square matrix, parity colouring, transpose, optional row selection limit,
  // horizontal adjacency rule and add-row/add-column operations.
  let matrix = [];
  const selectedCells = new Set();
  const randomValue = () => Math.floor(Math.random() * 90) + 10;
  const cellKey = (row, column) => `${row}:${column}`;
  const renderMatrix = () => {
    const host = $('matrix-result');
    if (!host) return;
    const table = document.createElement('table');
    table.className = 'matrix-table';
    matrix.forEach((row, rowIndex) => {
      const tr = table.insertRow();
      row.forEach((value, columnIndex) => {
        const td = tr.insertCell();
        const button = document.createElement('button');
        const key = cellKey(rowIndex, columnIndex);
        button.type = 'button';
        button.textContent = String(value);
        button.className = `matrix-cell ${value % 2 === 0 ? 'even' : 'odd'}${selectedCells.has(key) ? ' is-selected' : ''}`;
        button.setAttribute('aria-pressed', selectedCells.has(key) ? 'true' : 'false');
        button.addEventListener('click', () => {
          if (selectedCells.has(key)) selectedCells.delete(key);
          else {
            const limit = clamp(Number($('matrix-max-selected')?.value) || 1, 1, 8);
            const rowCount = [...selectedCells].filter((item) => Number(item.split(':')[0]) === rowIndex).length;
            const left = selectedCells.has(cellKey(rowIndex, columnIndex - 1));
            const right = selectedCells.has(cellKey(rowIndex, columnIndex + 1));
            if (rowCount >= limit) { host.dataset.message = `В строке можно выделить не более ${limit} ячеек.`; renderMatrix(); return; }
            if (left || right) { host.dataset.message = 'Нельзя выделять соседние ячейки слева и справа.'; renderMatrix(); return; }
            selectedCells.add(key);
          }
          host.dataset.message = '';
          renderMatrix();
        });
        td.append(button);
      });
    });
    host.replaceChildren(table);
    if (host.dataset.message) {
      const note = document.createElement('p');
      note.className = 'matrix-message'; note.textContent = host.dataset.message; host.append(note);
    }
  };
  $('matrix-create')?.addEventListener('click', () => {
    const size = Number($('matrix-size').value);
    if (!Number.isInteger(size) || size < 2 || size > 8) { $('matrix-result').textContent = 'Размер должен быть от 2 до 8.'; return; }
    matrix = Array.from({ length: size }, () => Array.from({ length: size }, randomValue));
    selectedCells.clear(); $('matrix-result').dataset.message = ''; renderMatrix();
  });
  $('matrix-transpose')?.addEventListener('click', () => {
    if (!matrix.length) { $('matrix-result').textContent = 'Сначала создайте матрицу.'; return; }
    matrix = matrix[0].map((_, column) => matrix.map((row) => row[column]));
    selectedCells.clear(); $('matrix-result').dataset.message = ''; renderMatrix();
  });
  $('matrix-add-row')?.addEventListener('click', () => {
    if (!matrix.length) { $('matrix-result').textContent = 'Сначала создайте матрицу.'; return; }
    matrix.push(Array.from({ length: matrix[0].length }, randomValue));
    selectedCells.clear(); renderMatrix();
  });
  $('matrix-add-column')?.addEventListener('click', () => {
    if (!matrix.length) { $('matrix-result').textContent = 'Сначала создайте матрицу.'; return; }
    matrix.forEach((row) => row.push(randomValue()));
    selectedCells.clear(); renderMatrix();
  });

  // Variant 15: associative array of named dates, then latest date search.
  $('dates-form')?.addEventListener('submit', (event) => {
    event.preventDefault();
    const records = {};
    $('dates-input').value.split(/\r?\n/).forEach((line) => {
      const [name, date] = line.split('|').map((part) => part.trim());
      if (name && /^\d{4}-\d{2}-\d{2}$/.test(date || '')) {
        const [year, month, day] = date.split('-').map(Number);
        const parsed = new Date(year, month - 1, day);
        if (parsed.getFullYear() === year && parsed.getMonth() === month - 1 && parsed.getDate() === day) records[name] = date;
      }
    });
    $('dates-source').textContent = JSON.stringify(records, null, 2);
    const entries = Object.entries(records);
    if (!entries.length) { $('dates-result').textContent = 'Добавьте хотя бы одну корректную дату в формате Название|ГГГГ-ММ-ДД.'; return; }
    const latest = entries.reduce((best, current) => current[1] > best[1] ? current : best);
    $('dates-result').textContent = `Самая поздняя дата: ${latest[0]} — ${latest[1]}.`;
  });

  // OOP: prototype inheritance and class/extends, with getters/setters and a method decorator.
  $('oop-show')?.addEventListener('click', () => {
    function MenuItem(name, price) { this.name = name; this.price = price; }
    MenuItem.prototype.getName = function () { return this.name; };
    MenuItem.prototype.setName = function (value) { this.name = String(value); };
    MenuItem.prototype.getPrice = function () { return this.price; };
    MenuItem.prototype.setPrice = function (value) { this.price = Math.max(0, Number(value)); };
    MenuItem.prototype.describe = function () { return `${this.name}: ${this.price.toFixed(2)} BYN`; };
    function PizzaByPrototype(name, price, topping) { MenuItem.call(this, name, price); this.topping = topping; }
    PizzaByPrototype.prototype = Object.create(MenuItem.prototype);
    PizzaByPrototype.prototype.constructor = PizzaByPrototype;
    PizzaByPrototype.prototype.getTopping = function () { return this.topping; };
    PizzaByPrototype.prototype.setTopping = function (value) { this.topping = String(value); };
    const decorate = (method) => function (...args) { return `[Журнал вызова] ${method.apply(this, args)}`; };
    PizzaByPrototype.prototype.describe = decorate(PizzaByPrototype.prototype.describe);
    const oldStyle = new PizzaByPrototype('Маргарита', 18.9, 'базилик');
    oldStyle.setPrice(19.5);

    class MenuItemClass {
      constructor(name, price) { this._name = name; this._price = Number(price); }
      get name() { return this._name; }
      set name(value) { this._name = String(value); }
      get price() { return this._price; }
      set price(value) { this._price = Math.max(0, Number(value)); }
      getName() { return this.name; }
      setName(value) { this.name = value; }
      getPrice() { return this.price; }
      setPrice(value) { this.price = value; }
      describe() { return `${this.name}: ${this.price.toFixed(2)} BYN`; }
    }
    class PizzaByClass extends MenuItemClass {
      constructor(name, price, topping) { super(name, price); this.topping = topping; }
      getTopping() { return this.topping; }
      setTopping(value) { this.topping = String(value); }
      describe() { return `${super.describe()}, начинка: ${this.topping}`; }
    }
    const modern = new PizzaByClass('Четыре сыра', 27.5, 'моцарелла, чеддер, дорблю');
    modern.setName('Четыре сыра — обновлённая');
    $('oop-result').textContent = [
      '1) Prototype inheritance:',
      `getName(): ${oldStyle.getName()}`,
      `getPrice(): ${oldStyle.getPrice()}`,
      `getTopping(): ${oldStyle.getTopping()}`,
      `setTopping(): ${oldStyle.setTopping('базилик и томаты') || oldStyle.getTopping()}`,
      `decorated describe(): ${oldStyle.describe()}`,
      '',
      '2) class / extends:',
      `getter name: ${modern.name}`,
      `getter price: ${modern.price}`,
      `getTopping(): ${modern.getTopping()}`,
      `setPrice(28): ${modern.setPrice(28) || modern.getPrice()}`,
      `describe(): ${modern.describe()}`
    ].join('\n');
  });
})();
