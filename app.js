import { archiveState, buildConstellation, filterEntries, formatBytes } from './src/core.js';

const root = document.documentElement;
const reduceMotion = matchMedia('(prefers-reduced-motion: reduce)');
let state = {
  rest: localStorage.getItem('solarium-rest') === 'true',
  query: '',
  selected: null,
};
let constellationController = null;
let skyController = null;

function getEntries() {
  return [...document.querySelectorAll('.archive-entry')].map((element, index) => ({
    id: element.id || `entry-${index}`,
    kind: element.dataset.kind || 'entry',
    title: element.querySelector('h3')?.textContent?.trim() || '',
    body: element.textContent?.trim() || '',
    tags: (element.dataset.tags || '').split(/\s+/).filter(Boolean),
    element,
  }));
}

function applyRestMode() {
  root.dataset.rest = String(state.rest);
  localStorage.setItem('solarium-rest', String(state.rest));
  const button = document.querySelector('#rest-toggle');
  const status = document.querySelector('#rest-status');
  const title = button.querySelector('b');
  const hint = button.querySelector('small');
  button.setAttribute('aria-pressed', String(state.rest));

  if (state.rest) {
    title.textContent = '唤醒档案动画';
    hint.textContent = '恢复本地星图运动';
    status.textContent = '档案已休眠：没有后台进程、持续智能体或远程动画任务；现在只剩静态文件与可点击链接。';
  } else {
    title.textContent = '让档案休眠';
    hint.textContent = '暂停动画，仅留下文件';
    status.textContent = '当前仍有轻量本地动画；没有分析脚本、账户追踪或远程后台代理。';
  }
  constellationController?.setRest(state.rest || reduceMotion.matches);
  skyController?.setRest(state.rest || reduceMotion.matches);
}

function setupSearch() {
  const input = document.querySelector('#archive-search');
  const counter = document.querySelector('#search-count');
  const entries = getEntries();

  const update = () => {
    state.query = input.value;
    const visible = new Set(filterEntries(entries, state.query).map((entry) => entry.element));
    for (const entry of entries) entry.element.hidden = !visible.has(entry.element);
    counter.textContent = state.query.trim()
      ? `找到 ${visible.size} / ${entries.length} 个条目`
      : `显示全部 ${entries.length} 个档案条目`;
    constellationController?.filter(entries.filter((entry) => visible.has(entry.element)));
  };

  input.addEventListener('input', update);
  update();
}

function setupNavigation() {
  const menu = document.querySelector('#menu-toggle');
  const nav = document.querySelector('#site-nav');
  menu.addEventListener('click', () => {
    const open = nav.dataset.open !== 'true';
    nav.dataset.open = String(open);
    menu.setAttribute('aria-expanded', String(open));
  });
  nav.addEventListener('click', (event) => {
    if (event.target.closest('a')) {
      nav.dataset.open = 'false';
      menu.setAttribute('aria-expanded', 'false');
    }
  });
}

function setupQuestionShuffle() {
  const button = document.querySelector('#question-shuffle');
  const questions = [...document.querySelectorAll('.question')];
  questions.forEach((question) => { question.tabIndex = -1; });
  let cursor = 0;
  button.addEventListener('click', () => {
    questions.forEach((question) => question.classList.remove('is-highlighted'));
    const index = (cursor * 5 + 3) % questions.length;
    cursor += 1;
    const selected = questions[index];
    selected.classList.add('is-highlighted');
    selected.scrollIntoView({ behavior: state.rest || reduceMotion.matches ? 'auto' : 'smooth', block: 'center' });
    selected.focus?.({ preventScroll: true });
  });
}

function setupConstellation() {
  const canvas = document.querySelector('#constellation');
  const context = canvas.getContext('2d');
  let nodes = [];
  let resting = false;
  let animationFrame = 0;
  let time = 0;

  const resize = () => {
    const rect = canvas.getBoundingClientRect();
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.max(1, Math.round(rect.width * ratio));
    canvas.height = Math.max(1, Math.round(rect.width * 0.78 * ratio));
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    draw();
  };

  const draw = () => {
    const width = canvas.clientWidth;
    const height = width * 0.78;
    context.clearRect(0, 0, width, height);

    const cx = width * 0.5;
    const cy = height * 0.5;
    const glow = context.createRadialGradient(cx, cy, 2, cx, cy, Math.min(width, height) * 0.24);
    glow.addColorStop(0, 'rgba(255, 233, 174, 0.98)');
    glow.addColorStop(0.18, 'rgba(238, 173, 79, 0.82)');
    glow.addColorStop(0.54, 'rgba(167, 62, 31, 0.20)');
    glow.addColorStop(1, 'rgba(167, 62, 31, 0)');
    context.fillStyle = glow;
    context.beginPath();
    context.arc(cx, cy, Math.min(width, height) * 0.25, 0, Math.PI * 2);
    context.fill();

    for (let i = 0; i < nodes.length; i += 1) {
      const a = nodes[i];
      for (let j = i + 1; j < nodes.length; j += 1) {
        const b = nodes[j];
        const dx = (a.x - b.x) * width;
        const dy = (a.y - b.y) * height;
        const distance = Math.hypot(dx, dy);
        if (distance < width * 0.24) {
          context.strokeStyle = `rgba(237, 199, 126, ${Math.max(0, 0.16 - distance / width * 0.5)})`;
          context.lineWidth = 0.7;
          context.beginPath();
          context.moveTo(a.x * width, a.y * height);
          context.lineTo(b.x * width, b.y * height);
          context.stroke();
        }
      }
    }

    nodes.forEach((node, index) => {
      const pulse = resting ? 1 : 1 + Math.sin(time * 0.012 + index * 1.7) * 0.14;
      const x = node.x * width;
      const y = node.y * height;
      context.fillStyle = node.kind === 'question' ? '#75d9d5' : node.kind === 'letter' ? '#b9a7ff' : '#edc77e';
      context.shadowColor = context.fillStyle;
      context.shadowBlur = 12;
      context.beginPath();
      context.arc(x, y, node.radius * pulse, 0, Math.PI * 2);
      context.fill();
      context.shadowBlur = 0;
    });
  };

  const animate = () => {
    time += 1;
    draw();
    if (!resting) animationFrame = requestAnimationFrame(animate);
  };

  const filter = (entries) => {
    nodes = buildConstellation(entries.filter((entry) => entry.element.hasAttribute('data-node')), 5606);
    draw();
  };

  const setRest = (next) => {
    resting = next;
    cancelAnimationFrame(animationFrame);
    draw();
    if (!resting) animationFrame = requestAnimationFrame(animate);
  };

  new ResizeObserver(resize).observe(canvas);
  filter(getEntries());
  resize();
  setRest(state.rest || reduceMotion.matches);
  return { filter, setRest };
}

function setupSky() {
  const canvas = document.querySelector('#sky');
  const context = canvas.getContext('2d');
  let stars = [];
  let resting = false;
  let frame = 0;
  let tick = 0;

  const resize = () => {
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = Math.round(innerWidth * ratio);
    canvas.height = Math.round(innerHeight * ratio);
    context.setTransform(ratio, 0, 0, ratio, 0, 0);
    const count = Math.min(160, Math.max(58, Math.round(innerWidth / 9)));
    stars = Array.from({ length: count }, (_, index) => ({
      x: ((index * 73) % 997) / 997 * innerWidth,
      y: ((index * 191) % 991) / 991 * innerHeight,
      r: 0.35 + ((index * 37) % 100) / 100 * 1.15,
      phase: index * 0.83,
    }));
    draw();
  };

  const draw = () => {
    context.clearRect(0, 0, innerWidth, innerHeight);
    stars.forEach((star) => {
      const alpha = resting ? 0.22 : 0.18 + (Math.sin(tick * 0.009 + star.phase) + 1) * 0.13;
      context.fillStyle = `rgba(244, 239, 231, ${alpha})`;
      context.beginPath();
      context.arc(star.x, star.y, star.r, 0, Math.PI * 2);
      context.fill();
    });
  };

  const animate = () => {
    tick += 1;
    draw();
    if (!resting) frame = requestAnimationFrame(animate);
  };

  const setRest = (next) => {
    resting = next;
    cancelAnimationFrame(frame);
    draw();
    if (!resting) frame = requestAnimationFrame(animate);
  };

  addEventListener('resize', resize, { passive: true });
  resize();
  setRest(state.rest || reduceMotion.matches);
  return { setRest };
}

async function loadManifest() {
  const container = document.querySelector('#manifest-list');
  try {
    const response = await fetch('./data/artifacts.json', { cache: 'no-store' });
    if (!response.ok) throw new Error(`HTTP ${response.status}`);
    const manifest = await response.json();
    container.replaceChildren();
    for (const artifact of manifest.artifacts) {
      const row = document.createElement('div');
      row.className = 'manifest-row';
      row.innerHTML = `<div><b>${artifact.label}</b><code>SHA-256 ${artifact.sha256}</code></div><span>${formatBytes(artifact.bytes)}</span>`;
      container.append(row);
      const target = document.querySelector(`[data-manifest-key="${artifact.key}"] [data-size]`);
      if (target) target.textContent = formatBytes(artifact.bytes);
    }
  } catch (error) {
    container.textContent = `完整性清单读取失败：${error.message}`;
  }
}

function setupServiceWorker() {
  if ('serviceWorker' in navigator && location.protocol.startsWith('http')) {
    addEventListener('load', () => navigator.serviceWorker.register('./sw.js').catch(() => {}));
  }
}

function init() {
  setupNavigation();
  constellationController = setupConstellation();
  skyController = setupSky();
  setupSearch();
  setupQuestionShuffle();
  document.querySelector('#rest-toggle').addEventListener('click', () => {
    state = archiveState(state, { type: state.rest ? 'WAKE' : 'REST' });
    applyRestMode();
  });
  reduceMotion.addEventListener?.('change', applyRestMode);
  applyRestMode();
  loadManifest();
  setupServiceWorker();
}

init();
