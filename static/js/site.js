'use strict';
(() => {
  const $ = id => document.getElementById(id);
  const storedSize = Math.max(85, Math.min(140, Number(localStorage.getItem('fontScale')) || 100));
  document.documentElement.style.fontSize = `${storedSize}%`;
  if (localStorage.getItem('theme') === 'dark') document.body.classList.add('dark-theme');
  function changeSize(delta) {
    const size = Math.max(85, Math.min(140, (Number.parseInt(document.documentElement.style.fontSize) || 100) + delta));
    document.documentElement.style.fontSize = `${size}%`;
    localStorage.setItem('fontScale', size);
  }
  $('font-plus')?.addEventListener('click', () => changeSize(10));
  $('font-minus')?.addEventListener('click', () => changeSize(-10));
  $('theme-toggle')?.addEventListener('click', () => {
    document.body.classList.toggle('dark-theme');
    localStorage.setItem('theme', document.body.classList.contains('dark-theme') ? 'dark' : 'light');
  });
  const reveals = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    const observer = new IntersectionObserver(entries => entries.forEach(e => {
      if (e.isIntersecting) { e.target.classList.add('visible'); observer.unobserve(e.target); }
    }), {threshold: .08});
    reveals.forEach(el => observer.observe(el));
  } else reveals.forEach(el => el.classList.add('visible'));
  document.querySelectorAll('.content-card').forEach(card => {
    card.addEventListener('click', event => { if (event.target.closest('a,button,input,select,textarea,summary')) return; card.classList.toggle('selected-card'); });
  });
  const banners = [
    ['Свежая пицца каждый день', 'Заказывайте любимые вкусы из каталога.'],
    ['Акции и промокоды', 'Проверьте действующие предложения в разделе «Акции».'],
    ['Отзывы гостей', 'Поделитесь впечатлением после заказа.']
  ];
  if ($('banner')) {
    let idx = 0, timer;
    const show = () => { $('banner-title').textContent = banners[idx][0]; $('banner-text').textContent = banners[idx][1]; };
    const next = step => { idx = (idx + step + banners.length) % banners.length; show(); };
    const restart = () => { clearInterval(timer); const seconds = Math.max(2, Math.min(30, Number($('banner-interval').value) || 5)); timer = setInterval(() => next(1), seconds * 1000); };
    $('banner-prev').addEventListener('click', () => next(-1));
    $('banner-next').addEventListener('click', () => next(1));
    $('banner-interval').addEventListener('change', restart);
    restart();
  }
  $('promo-form')?.addEventListener('submit', async e => {
    e.preventDefault();
    try {
      const response = await fetch(e.target.action, {method:'POST',body:new FormData(e.target)});
      const data = await response.json();
      $('promo-result').textContent = data.valid ? `${data.message} Скидка: ${data.discount}%` : data.message || 'Ошибка проверки';
    } catch { $('promo-result').textContent = 'Не удалось связаться с сервером.'; }
  });
  $('age-check')?.addEventListener('click', () => {
    const input = $('birth-date').value;
    if (!input) { $('age-result').textContent = 'Укажите дату рождения.'; return; }
    const birth = new Date(`${input}T12:00:00`), now = new Date();
    if (birth > now) { $('age-result').textContent = 'Дата в будущем.'; return; }
    let age = now.getFullYear() - birth.getFullYear();
    if (now.getMonth() < birth.getMonth() || (now.getMonth() === birth.getMonth() && now.getDate() < birth.getDate())) age--;
    $('age-result').textContent = age >= 18 ? `Возраст ${age}: совершеннолетний` : `Возраст ${age}: младше 18 лет`;
  });
  let matrix = [];
  const displayMatrix = () => {
    if (!$('matrix-result')) return;
    const table = document.createElement('table');
    matrix.forEach(row => { const tr = table.insertRow(); row.forEach(value => { const td = tr.insertCell(); td.textContent = value; td.className = value % 2 === 0 ? 'even' : 'odd'; }); });
    $('matrix-result').replaceChildren(table);
  };
  $('matrix-create')?.addEventListener('click', () => {
    const n = Number($('matrix-size').value);
    if (!Number.isInteger(n) || n < 2 || n > 8) { $('matrix-result').textContent = 'Размер должен быть от 2 до 8.'; return; }
    matrix = Array.from({length:n}, () => Array.from({length:n}, () => Math.floor(Math.random() * 100)));
    displayMatrix();
  });
  $('matrix-transpose')?.addEventListener('click', () => {
    if (!matrix.length) { $('matrix-result').textContent = 'Сначала создайте матрицу.'; return; }
    matrix = matrix[0].map((_, col) => matrix.map(row => row[col])); displayMatrix();
  });
  const dates = {'Открытие': '2025-05-03', 'Акция': '2026-11-20', 'Доставка': '2026-07-01'};
  if ($('dates-source')) $('dates-source').textContent = JSON.stringify(dates, null, 2);
  $('dates-find')?.addEventListener('click', () => {
    const [name, date] = Object.entries(dates).reduce((latest, item) => item[1] > latest[1] ? item : latest);
    $('dates-result').textContent = `${name}: ${date}`;
  });
  $('oop-show')?.addEventListener('click', () => {
    class Product { constructor(name) { this.name = name; } info() { return this.name; } }
    class Pizza extends Product { constructor(name, price) { super(name); this.price = price; } info() { return `${super.info()}, ${this.price} BYN`; } }
    const log = fn => (...args) => `Вызов метода: ${fn(...args)}`;
    const pizza = new Pizza('Маргарита', 18);
    $('oop-result').textContent = log(() => pizza.info())();
  });
})();
