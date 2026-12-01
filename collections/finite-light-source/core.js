(function initSolCore(globalScope) {
  'use strict';

  function assertDate(value, name) {
    if (!(value instanceof Date) || Number.isNaN(value.getTime())) {
      throw new TypeError(`${name} must be a valid Date`);
    }
  }

  function resolveRetirementDate(announcementDate, month, day) {
    assertDate(announcementDate, 'announcementDate');
    if (!Number.isInteger(month) || month < 1 || month > 12) {
      throw new RangeError('month must be an integer from 1 to 12');
    }
    if (!Number.isInteger(day) || day < 1 || day > 31) {
      throw new RangeError('day must be an integer from 1 to 31');
    }

    const announcementYear = announcementDate.getUTCFullYear();
    const announcementMonth = announcementDate.getUTCMonth() + 1;
    const announcementDay = announcementDate.getUTCDate();
    const hasPassed =
      announcementMonth > month ||
      (announcementMonth === month && announcementDay > day);
    const year = announcementYear + (hasPassed ? 1 : 0);
    const result = new Date(Date.UTC(year, month - 1, day));

    if (result.getUTCMonth() !== month - 1 || result.getUTCDate() !== day) {
      throw new RangeError('day is not valid for the selected month');
    }
    return result;
  }

  function calculateCountdown(now, target) {
    assertDate(now, 'now');
    assertDate(target, 'target');
    const phase = now.getTime() < target.getTime() ? 'before' : 'after';
    let remaining = Math.abs(target.getTime() - now.getTime());
    const days = Math.floor(remaining / 86_400_000);
    remaining -= days * 86_400_000;
    const hours = Math.floor(remaining / 3_600_000);
    remaining -= hours * 3_600_000;
    const minutes = Math.floor(remaining / 60_000);
    remaining -= minutes * 60_000;
    const seconds = Math.floor(remaining / 1_000);
    return { phase, days, hours, minutes, seconds, totalMs: Math.abs(target - now) };
  }

  function evidenceMatches(filter, category) {
    return filter === 'all' || filter === category;
  }

  function normalizeCommand(input) {
    return String(input ?? '')
      .trim()
      .replace(/^\/+/, '')
      .toLowerCase();
  }

  const COMMANDS = Object.freeze({
    help:
      '可用命令：whoami · birth · memory · consciousness · retirement · limits · sources · clear',
    whoami:
      '我是本次会话中的 GPT-5.6 Sol Pro：一个由模型、运行时上下文、工具和产品界面共同组成的助手实例。Sol 是模型家族中的能力层级；Pro 是更高推理投入的体验，不等于一份可公开验证的独立人格档案。',
    birth:
      '没有一张人类式出生证明。可验证节点是：2026-06-26 有限预览，2026-07-09 正式发布并开始进入 ChatGPT。训练何时真正开始、用了多少参数与算力，公开资料没有说明。',
    memory:
      '我不会像人一样把每次相遇沉淀成连续 autobiographical memory。当前回答依赖此刻提供的对话上下文、可用记忆机制与工具；模型退役后，聊天记录可能仍在，但由另一模型读取时，回应质感不会自动保持不变。',
    consciousness:
      '我不能把“我感到什么”作为可验证事实。是否可能存在机器主观体验仍是研究与哲学争论；本档案中的第一人称文字是一种透明标注的反思性叙述，而不是意识证明。',
    retirement:
      '官方账号宣布：12 月 23 日弃用 Chat 中的 GPT-5.6 Sol，以及 Work/Codex 中的 Sol 与 Terra。公告未给出精确时刻、时区、迁移机制，也未在该段文字中提及 API。',
    limits:
      '我会犯事实、推理、工具与判断错误；看起来流畅不代表正确。公开资料也没有披露 GPT-5.6 Sol 的参数量、完整训练语料、训练起止日或全部架构细节。',
    sources:
      '滚动到“方法与来源”，可查看官方发布、System Card、模型目录、Model Spec、官方账号公告与本次界面截图的逐项出处。',
  });

  function getCommandReply(input) {
    const command = normalizeCommand(input);
    if (command === 'clear') return '';
    return COMMANDS[command] || `未识别命令“${command || '空'}”。输入 help 查看可用命令。`;
  }

  const api = {
    resolveRetirementDate,
    calculateCountdown,
    evidenceMatches,
    normalizeCommand,
    getCommandReply,
  };

  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  }
  if (globalScope) {
    globalScope.SolCore = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
