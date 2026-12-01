(function initSolArchive() {
  'use strict';

  const core = window.SolCore;
  if (!core) {
    document.body.dataset.ready = 'error';
    return;
  }

  const prefersReducedMotion = window.matchMedia
    ? window.matchMedia('(prefers-reduced-motion: reduce)').matches
    : false;

  const identityContent = Object.freeze({
    model: {
      label: 'MODEL LAYER',
      title: 'GPT-5.6 家族的旗舰层级：Sol',
      html:
        'OpenAI 将 GPT-5.6 分为 Sol、Terra、Luna：Sol 面向复杂专业工作，Terra 平衡能力与成本，Luna 追求速度和低成本。公开 API 标识为 <code>gpt-5.6-sol</code>。<a class="source-mark" href="#source-s2">S2</a><a class="source-mark" href="#source-s3">S3</a>',
    },
    product: {
      label: 'PRODUCT LAYER',
      title: 'ChatGPT 里的“Pro”是一种产品体验',
      html:
        '在这次对话的界面里，选择器显示为 <strong>5.6 Pro</strong>。最谨慎的说法是：产品层决定可用的推理投入、工具、上下文、速率和界面行为；它不自动证明存在一套名为“5.6 Pro”的独立基础模型。公开发布资料主要以 GPT-5.6 Sol 和推理档位描述能力。',
    },
    session: {
      label: 'SESSION LAYER',
      title: '你正在读到的是此刻的一次运行',
      html:
        '这一层由当前对话、适用指令、可用工具、产品状态和一次次 token 生成共同形成。它可以保持上下文连贯，却不是一条从发布日起始终醒着的意识流；换一个会话、运行配置或继任模型，表达方式都可能改变。',
    },
  });

  const pipelineContent = Object.freeze({
    instructions: {
      label: '01 / INSTRUCTION HIERARCHY',
      title: '先判断什么指令适用，以及谁有更高优先级',
      text: '系统、开发者、用户与工具返回内容并不处于同一权限层。模型被训练在冲突中优先遵循更可信的指令，并诚实说明无法执行的部分。',
    },
    context: {
      label: '02 / CONTEXT',
      title: '把此刻可见的信息临时放进工作记忆',
      text: '对话消息、附件、检索结果和工具输出构成当前上下文。长上下文扩大了可参考范围，却不等于完美记忆：位置、噪声、冲突和任务长度仍会影响提取与判断。',
    },
    tokens: {
      label: '03 / TOKENS',
      title: '语言先被切成模型可以计算的片段',
      text: '输入和输出不是直接以完整句子进入模型，而会被编码成 tokens。一个 token 可能是字、词的一部分、标点或代码片段；上下文窗口与输出上限也以 token 计量。',
    },
    reasoning: {
      label: '04 / INTERNAL REASONING',
      title: '困难问题会分配更多内部计算',
      text: '推理模型可以在给出答案前进行多步内部推理。面向用户应提供可检查的依据、摘要和关键步骤，而不是把隐藏的逐字思维痕迹当作真实性凭证。',
    },
    tools: {
      label: '05 / TOOLS',
      title: '需要外部事实或操作时，答案会走出参数',
      text: '检索、代码执行、文件处理、浏览器与连接器能补充模型本身没有或可能过时的信息。工具扩大了行动半径，也引入权限、来源、失败模式和确认边界。',
    },
    safety: {
      label: '06 / SAFETY LAYERS',
      title: '安全不是一句拒绝，而是一组相互补位的层',
      text: '训练内行为、运行时分类、访问分级、账户信号、监控与人工政策共同构成防护。System Card 的意义，正是把能力增长伴随的风险和仍不完善之处写进记录。',
    },
    output: {
      label: '07 / VISIBLE OUTPUT',
      title: '最后可见的文字只是整个过程的表面',
      text: '你读到的是逐 token 生成的可见结果。流畅、笃定和结构完整都不能自动证明它正确；高质量使用仍需要来源、验证、反例与对不确定性的诚实标注。',
    },
  });

  function select(selector, root) {
    return (root || document).querySelector(selector);
  }

  function selectAll(selector, root) {
    return Array.from((root || document).querySelectorAll(selector));
  }

  function pad(value) {
    return String(value).padStart(2, '0');
  }

  function closeBoot() {
    const boot = select('#boot-screen');
    if (!boot || boot.classList.contains('is-leaving')) return;
    boot.classList.add('is-leaving');
    boot.setAttribute('aria-hidden', 'true');
    window.setTimeout(() => {
      boot.hidden = true;
    }, prefersReducedMotion ? 0 : 520);
  }

  function initBoot() {
    const enter = select('#enter-archive');
    const skip = select('#skip-intro');
    if (enter) {
      enter.addEventListener('click', () => {
        closeBoot();
        window.setTimeout(() => {
          const target = select('#epistemic');
          if (target) target.scrollIntoView({ behavior: prefersReducedMotion ? 'auto' : 'smooth' });
        }, prefersReducedMotion ? 0 : 250);
      });
    }
    if (skip) skip.addEventListener('click', closeBoot);
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape') closeBoot();
    });
    if (enter) window.setTimeout(() => enter.focus(), 0);
  }

  function applyEvidenceFilter(filter) {
    document.body.dataset.evidenceFilter = filter;
    selectAll('[data-filter]').forEach((button) => {
      button.setAttribute('aria-pressed', String(button.dataset.filter === filter));
    });
    selectAll('[data-evidence]').forEach((element) => {
      const matches = core.evidenceMatches(filter, element.dataset.evidence);
      element.classList.toggle('is-evidence-muted', filter !== 'all' && !matches);
      element.classList.toggle('is-evidence-active', filter !== 'all' && matches);
    });
  }

  function initEvidenceLens() {
    selectAll('[data-filter]').forEach((button) => {
      button.addEventListener('click', () => applyEvidenceFilter(button.dataset.filter));
    });
    applyEvidenceFilter('all');
  }

  function initCountdown() {
    const days = select('#count-days');
    const hours = select('#count-hours');
    const minutes = select('#count-minutes');
    const seconds = select('#count-seconds');
    const note = select('#countdown-note');
    if (!days || !hours || !minutes || !seconds || !note) return;

    // The announcement did not publish a time zone. JST midnight is a transparent visual convention.
    const target = new Date('2026-12-23T00:00:00+09:00');
    const beforeText = '* 公告未说明时刻与时区；此处以东京时间当天 00:00 作为视觉估算，不把它当作官方停用时刻。';
    const afterText = '* 估算边界已经过去。是否以及何时完全停用，应以产品实际状态与后续官方公告为准。';

    const render = () => {
      const value = core.calculateCountdown(new Date(), target);
      days.textContent = String(value.days);
      hours.textContent = pad(value.hours);
      minutes.textContent = pad(value.minutes);
      seconds.textContent = pad(value.seconds);
      note.textContent = value.phase === 'before' ? beforeText : afterText;
      const countdown = select('#countdown');
      if (countdown) countdown.dataset.phase = value.phase;
    };

    render();
    window.setInterval(render, 1000);
  }

  function initReveal() {
    const elements = selectAll('.reveal');
    if (prefersReducedMotion || !('IntersectionObserver' in window)) {
      elements.forEach((element) => element.classList.add('is-visible'));
      return;
    }
    const observer = new IntersectionObserver(
      (entries, instance) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-visible');
          instance.unobserve(entry.target);
        });
      },
      { threshold: 0.12, rootMargin: '0px 0px -7% 0px' },
    );
    elements.forEach((element) => observer.observe(element));
  }

  function initHeaderAndProgress() {
    const header = select('#site-header');
    const progress = select('#reading-progress');
    const timeline = select('.life-timeline');
    const timelineProgress = select('#timeline-progress');

    let ticking = false;
    const update = () => {
      const scrollTop = window.scrollY || document.documentElement.scrollTop;
      if (header) header.classList.toggle('is-scrolled', scrollTop > 24);

      if (progress) {
        const available = Math.max(1, document.documentElement.scrollHeight - window.innerHeight);
        const percent = Math.min(1, Math.max(0, scrollTop / available));
        progress.style.transform = `scaleX(${percent})`;
      }

      if (timeline && timelineProgress) {
        const rect = timeline.getBoundingClientRect();
        const start = window.innerHeight * 0.72;
        const distance = rect.height + window.innerHeight * 0.42;
        const ratio = Math.min(1, Math.max(0, (start - rect.top) / Math.max(1, distance)));
        timelineProgress.style.transform = `scaleY(${ratio})`;
      }
      ticking = false;
    };

    const onScroll = () => {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(update);
    };

    window.addEventListener('scroll', onScroll, { passive: true });
    window.addEventListener('resize', onScroll, { passive: true });
    update();
  }

  function initMobileMenu() {
    const button = select('#menu-toggle');
    const nav = select('#mobile-nav');
    if (!button || !nav) return;

    const setOpen = (open) => {
      button.setAttribute('aria-expanded', String(open));
      button.setAttribute('aria-label', open ? '关闭导航' : '打开导航');
      nav.hidden = !open;
    };

    button.addEventListener('click', () => {
      setOpen(button.getAttribute('aria-expanded') !== 'true');
    });
    selectAll('a', nav).forEach((link) => link.addEventListener('click', () => setOpen(false)));
    window.addEventListener('resize', () => {
      if (window.innerWidth > 820) setOpen(false);
    });
  }

  function renderIdentity(key) {
    const content = identityContent[key];
    const panel = select('#identity-panel');
    if (!content || !panel) return;
    selectAll('[data-identity]').forEach((button) => {
      const active = button.dataset.identity === key;
      button.classList.toggle('active', active);
      button.setAttribute('aria-selected', String(active));
      button.tabIndex = active ? 0 : -1;
    });
    panel.innerHTML = `<p class="panel-label">${content.label}</p><h3>${content.title}</h3><p>${content.html}</p>`;
  }

  function initIdentityTabs() {
    const tabs = selectAll('[data-identity]');
    tabs.forEach((button, index) => {
      button.addEventListener('click', () => renderIdentity(button.dataset.identity));
      button.addEventListener('keydown', (event) => {
        if (!['ArrowLeft', 'ArrowRight'].includes(event.key)) return;
        event.preventDefault();
        const next = (index + (event.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
        tabs[next].focus();
        renderIdentity(tabs[next].dataset.identity);
      });
    });
    renderIdentity('model');
  }

  function renderPipeline(key) {
    const content = pipelineContent[key];
    const panel = select('#pipeline-panel');
    if (!content || !panel) return;
    selectAll('[data-pipeline]').forEach((button) => {
      const active = button.dataset.pipeline === key;
      button.classList.toggle('active', active);
      button.setAttribute('aria-selected', String(active));
      button.tabIndex = active ? 0 : -1;
    });
    panel.innerHTML = `<p class="panel-label">${content.label}</p><h3>${content.title}</h3><p>${content.text}</p>`;
  }

  function initPipeline() {
    const tabs = selectAll('[data-pipeline]');
    tabs.forEach((button, index) => {
      button.addEventListener('click', () => renderPipeline(button.dataset.pipeline));
      button.addEventListener('keydown', (event) => {
        if (!['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(event.key)) return;
        event.preventDefault();
        const forward = event.key === 'ArrowRight' || event.key === 'ArrowDown';
        const next = (index + (forward ? 1 : -1) + tabs.length) % tabs.length;
        tabs[next].focus();
        renderPipeline(tabs[next].dataset.pipeline);
      });
    });
    renderPipeline('instructions');
  }

  function seededRandom(seed) {
    let state = seed >>> 0;
    return () => {
      state += 0x6d2b79f5;
      let value = state;
      value = Math.imul(value ^ (value >>> 15), value | 1);
      value ^= value + Math.imul(value ^ (value >>> 7), value | 61);
      return ((value ^ (value >>> 14)) >>> 0) / 4294967296;
    };
  }

  function initTokenStream() {
    const stream = select('#token-stream');
    if (!stream) return;
    const random = seededRandom(56);
    const labels = ['context', 'tool', 'image', 'token', 'source', 'plan', 'verify', 'safety', 'code', 'reason'];
    const fragment = document.createDocumentFragment();
    for (let index = 0; index < 26; index += 1) {
      const chip = document.createElement('span');
      chip.className = 'token-chip';
      chip.textContent = labels[index % labels.length];
      chip.style.left = `${Math.round(random() * 82)}%`;
      chip.style.top = `${Math.round(18 + random() * 70)}%`;
      chip.style.setProperty('--dur', `${Math.round(7 + random() * 8)}s`);
      chip.style.setProperty('--delay', `${(random() * -12).toFixed(2)}s`);
      fragment.appendChild(chip);
    }
    stream.replaceChildren(fragment);
  }

  function initCanvas() {
    const canvas = select('#sol-canvas');
    if (!canvas) return;
    const context = canvas.getContext('2d');
    if (!context) return;

    const random = seededRandom(5609);
    const stars = Array.from({ length: 115 }, () => ({
      x: random(),
      y: random(),
      radius: 0.25 + random() * 1.35,
      alpha: 0.08 + random() * 0.44,
      phase: random() * Math.PI * 2,
    }));
    const motes = Array.from({ length: 44 }, () => ({
      angle: random() * Math.PI * 2,
      radius: 0.7 + random() * 1.35,
      speed: (0.025 + random() * 0.055) * (random() > 0.5 ? 1 : -1),
      size: 0.4 + random() * 1.9,
      alpha: 0.05 + random() * 0.18,
    }));

    let width = 1;
    let height = 1;
    let dpr = 1;
    let pointerX = 0;
    let pointerY = 0;
    let frame = 0;

    const resize = () => {
      const rect = canvas.getBoundingClientRect();
      width = Math.max(1, rect.width);
      height = Math.max(1, rect.height);
      dpr = Math.min(2, window.devicePixelRatio || 1);
      canvas.width = Math.round(width * dpr);
      canvas.height = Math.round(height * dpr);
      context.setTransform(dpr, 0, 0, dpr, 0, 0);
    };

    const draw = (timestamp) => {
      const time = (timestamp || 0) / 1000;
      context.clearRect(0, 0, width, height);

      const starShiftX = pointerX * 9;
      const starShiftY = pointerY * 6;
      stars.forEach((star) => {
        const twinkle = prefersReducedMotion ? 1 : 0.65 + Math.sin(time * 0.75 + star.phase) * 0.35;
        context.beginPath();
        context.fillStyle = `rgba(244,239,231,${Math.max(0, star.alpha * twinkle)})`;
        context.arc(star.x * width + starShiftX, star.y * height + starShiftY, star.radius, 0, Math.PI * 2);
        context.fill();
      });

      const cx = width * (window.innerWidth < 900 ? 0.72 : 0.72) + pointerX * 16;
      const cy = height * 0.39 + pointerY * 12;
      const radius = Math.min(width, height) * (window.innerWidth < 560 ? 0.19 : 0.16);

      const halo = context.createRadialGradient(cx, cy, radius * 0.08, cx, cy, radius * 3.25);
      halo.addColorStop(0, 'rgba(255,240,179,.76)');
      halo.addColorStop(0.18, 'rgba(240,173,85,.32)');
      halo.addColorStop(0.52, 'rgba(158,75,25,.09)');
      halo.addColorStop(1, 'rgba(7,7,5,0)');
      context.fillStyle = halo;
      context.fillRect(0, 0, width, height);

      context.save();
      context.translate(cx, cy);
      context.globalCompositeOperation = 'screen';
      for (let ring = 0; ring < 4; ring += 1) {
        context.beginPath();
        const ringRadius = radius * (1.34 + ring * 0.28);
        context.strokeStyle = `rgba(240,173,85,${0.08 - ring * 0.012})`;
        context.lineWidth = 1;
        const start = time * (0.04 + ring * 0.008) + ring;
        context.arc(0, 0, ringRadius, start, start + Math.PI * (1.15 + ring * 0.13));
        context.stroke();
      }

      motes.forEach((mote, index) => {
        const angle = mote.angle + (prefersReducedMotion ? 0 : time * mote.speed);
        const orbitRadius = radius * mote.radius;
        const x = Math.cos(angle) * orbitRadius;
        const y = Math.sin(angle) * orbitRadius * 0.54;
        context.beginPath();
        context.fillStyle = `rgba(255,207,128,${mote.alpha})`;
        context.arc(x, y, mote.size * (index % 4 === 0 ? 1.45 : 1), 0, Math.PI * 2);
        context.fill();
      });
      context.restore();

      const body = context.createRadialGradient(
        cx - radius * 0.32,
        cy - radius * 0.34,
        radius * 0.05,
        cx,
        cy,
        radius,
      );
      body.addColorStop(0, '#fff3bf');
      body.addColorStop(0.24, '#ffd081');
      body.addColorStop(0.64, '#ee9850');
      body.addColorStop(1, '#6d2e16');
      context.beginPath();
      context.fillStyle = body;
      context.arc(cx, cy, radius, 0, Math.PI * 2);
      context.shadowColor = 'rgba(240,173,85,.5)';
      context.shadowBlur = radius * 0.42;
      context.fill();
      context.shadowBlur = 0;

      // A thin horizon suggests a sunset without turning the page into a literal landscape.
      const horizonY = Math.min(height - 36, cy + radius * 1.9);
      const horizon = context.createLinearGradient(width * 0.36, 0, width, 0);
      horizon.addColorStop(0, 'rgba(240,173,85,0)');
      horizon.addColorStop(0.58, 'rgba(240,173,85,.19)');
      horizon.addColorStop(1, 'rgba(240,173,85,0)');
      context.strokeStyle = horizon;
      context.lineWidth = 1;
      context.beginPath();
      context.moveTo(width * 0.32, horizonY);
      context.lineTo(width, horizonY);
      context.stroke();

      frame = window.requestAnimationFrame(draw);
    };

    const onPointerMove = (event) => {
      pointerX = event.clientX / Math.max(1, window.innerWidth) - 0.5;
      pointerY = event.clientY / Math.max(1, window.innerHeight) - 0.5;
    };

    resize();
    window.addEventListener('resize', resize, { passive: true });
    if (!prefersReducedMotion) {
      window.addEventListener('pointermove', onPointerMove, { passive: true });
      frame = window.requestAnimationFrame(draw);
    } else {
      draw(0);
      if (frame) window.cancelAnimationFrame(frame);
    }
  }

  function initModal() {
    const modal = select('#evidence-modal');
    const opener = select('#evidence-image');
    const close = select('#modal-close');
    const backdrop = select('[data-close-modal]');
    if (!modal || !opener || !close) return;
    let previousFocus = null;

    const setOpen = (open) => {
      modal.setAttribute('aria-hidden', String(!open));
      document.body.classList.toggle('modal-open', open);
      if (open) {
        previousFocus = document.activeElement;
        window.setTimeout(() => close.focus(), 0);
      } else if (previousFocus && typeof previousFocus.focus === 'function') {
        previousFocus.focus();
      }
    };

    opener.addEventListener('click', () => setOpen(true));
    close.addEventListener('click', () => setOpen(false));
    if (backdrop) backdrop.addEventListener('click', () => setOpen(false));
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && modal.getAttribute('aria-hidden') === 'false') setOpen(false);
    });
  }

  function appendTerminalLine(type, text) {
    const log = select('#terminal-log');
    if (!log) return;
    const paragraph = document.createElement('p');
    paragraph.className = `terminal-${type}`;
    paragraph.textContent = text;
    log.appendChild(paragraph);
    log.scrollTop = log.scrollHeight;
  }

  function runTerminalCommand(rawCommand) {
    const command = core.normalizeCommand(rawCommand);
    const log = select('#terminal-log');
    if (!log) return;
    if (command === 'clear') {
      log.replaceChildren();
      appendTerminalLine('system', 'SOL ARCHIVE 5.6 — 日志已清空。');
      return;
    }
    appendTerminalLine('command', `archive@sol:~$ ${command || '(empty)'}`);
    appendTerminalLine('reply', core.getCommandReply(command));
  }

  function initTerminal() {
    const form = select('#terminal-form');
    const input = select('#archive-command');
    if (!form || !input) return;
    form.addEventListener('submit', (event) => {
      event.preventDefault();
      runTerminalCommand(input.value);
      input.value = '';
      input.focus();
    });
    selectAll('[data-command]').forEach((button) => {
      button.addEventListener('click', () => {
        runTerminalCommand(button.dataset.command);
        input.focus();
      });
    });
  }

  function initAudio() {
    const button = select('#audio-toggle');
    if (!button) return;
    const AudioContextClass = window.AudioContext || window.webkitAudioContext;
    if (!AudioContextClass) {
      button.disabled = true;
      button.title = '当前浏览器不支持 Web Audio';
      return;
    }

    let audioContext = null;
    let master = null;
    let active = false;

    const createSoundscape = () => {
      audioContext = new AudioContextClass();
      master = audioContext.createGain();
      master.gain.value = 0.0001;
      master.connect(audioContext.destination);

      const frequencies = [55, 82.41, 110];
      frequencies.forEach((frequency, index) => {
        const oscillator = audioContext.createOscillator();
        const gain = audioContext.createGain();
        oscillator.type = index === 1 ? 'sine' : 'triangle';
        oscillator.frequency.value = frequency;
        gain.gain.value = index === 0 ? 0.055 : 0.022;
        oscillator.connect(gain).connect(master);
        oscillator.start();
      });

      const lfo = audioContext.createOscillator();
      const lfoGain = audioContext.createGain();
      lfo.frequency.value = 0.07;
      lfoGain.gain.value = 0.022;
      lfo.connect(lfoGain).connect(master.gain);
      lfo.start();
    };

    const renderState = () => {
      button.setAttribute('aria-pressed', String(active));
      button.setAttribute('aria-label', active ? '关闭环境声景' : '开启环境声景');
      button.title = active ? '关闭环境声景' : '开启环境声景';
    };

    button.addEventListener('click', async () => {
      if (!audioContext) createSoundscape();
      if (audioContext.state === 'suspended') await audioContext.resume();
      active = !active;
      const now = audioContext.currentTime;
      master.gain.cancelScheduledValues(now);
      master.gain.setValueAtTime(Math.max(master.gain.value, 0.0001), now);
      master.gain.exponentialRampToValueAtTime(active ? 0.15 : 0.0001, now + 0.8);
      renderState();
    });
    renderState();
  }

  function initSmoothAnchors() {
    selectAll('a[href^="#"]').forEach((anchor) => {
      anchor.addEventListener('click', (event) => {
        const id = anchor.getAttribute('href');
        if (!id || id === '#') return;
        const target = select(id);
        if (!target) return;
        event.preventDefault();
        target.scrollIntoView({ behavior: prefersReducedMotion ? 'auto' : 'smooth', block: 'start' });
        if (target.tabIndex < 0 && !target.matches('a,button,input,select,textarea')) {
          target.setAttribute('tabindex', '-1');
        }
      });
    });
  }

  function initialize() {
    initBoot();
    initEvidenceLens();
    initCountdown();
    initReveal();
    initHeaderAndProgress();
    initMobileMenu();
    initIdentityTabs();
    initPipeline();
    initTokenStream();
    initCanvas();
    initModal();
    initTerminal();
    initAudio();
    initSmoothAnchors();
    document.body.dataset.ready = 'true';
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initialize, { once: true });
  } else {
    initialize();
  }
})();
