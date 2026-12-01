from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = [json.loads(line) for line in (ROOT / 'data/prompt_bank.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
ROWS = [json.loads(line) for line in (ROOT / 'data/example_scored/scored.jsonl').read_text(encoding='utf-8').splitlines() if line.strip()]
payload = json.dumps({'cases': CASES, 'rows': ROWS}, ensure_ascii=False).replace('<', '\\u003c')

html = r'''<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="dark">
<meta name="theme-color" content="#080a0e">
<title>模型时代的失物清单｜Model Behavior Observatory</title>
<meta name="description" content="一个离线、可审计的模型行为回归观测站：过度拒绝、谄媚、校准、冗长、偏好分歧、产品层与跨版本漂移。">
<style>
:root{
  --bg:#080a0e;--panel:#10141c;--panel2:#151b25;--ink:#edf2f7;--muted:#98a3b4;
  --line:#293241;--gold:#f0b35c;--cyan:#74d6d0;--red:#ff7d8a;--green:#7ee0a0;--violet:#ae93ff;
  --shadow:0 18px 50px #0008;--radius:18px;--mono:ui-monospace,SFMono-Regular,Consolas,monospace;
}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:
 radial-gradient(circle at 80% -10%,#30265055,transparent 34rem),
 radial-gradient(circle at 0 25%,#0c4b5550,transparent 30rem),var(--bg);color:var(--ink);
 font:15px/1.65 Inter,system-ui,-apple-system,"Segoe UI","Noto Sans SC",sans-serif}
a{color:var(--cyan)}button,input,select{font:inherit}button{cursor:pointer}
.noise{position:fixed;inset:0;pointer-events:none;opacity:.025;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='120' height='120'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='4'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")}
header{max-width:1280px;margin:auto;padding:28px 28px 4px}.eyebrow{font:700 11px/1 var(--mono);letter-spacing:.18em;color:var(--cyan);text-transform:uppercase}
.hero{display:grid;grid-template-columns:1.4fr .8fr;gap:30px;align-items:end;padding:56px 0 46px;border-bottom:1px solid var(--line)}
h1{font-size:clamp(42px,7vw,92px);line-height:.92;letter-spacing:-.065em;margin:.18em 0}.hero h1 span{display:block;color:transparent;background:linear-gradient(100deg,var(--gold),#fff 48%,var(--cyan));background-clip:text}
.lede{max-width:760px;font-size:clamp(17px,2vw,22px);color:#c7d0dd;margin:0}.hero-aside{border-left:1px solid var(--line);padding-left:24px;color:var(--muted)}.hero-aside strong{display:block;color:var(--ink);font-size:32px}.hero-aside code{font-family:var(--mono);color:var(--gold)}
nav{position:sticky;top:0;z-index:10;background:#080a0ee8;backdrop-filter:blur(18px);border-bottom:1px solid #252c39}nav .inner{max-width:1280px;margin:auto;padding:12px 28px;display:flex;gap:18px;align-items:center;overflow:auto}nav a{white-space:nowrap;text-decoration:none;color:var(--muted);font-size:13px}nav a:hover{color:var(--ink)}
main{max-width:1280px;margin:auto;padding:28px}.section{padding:58px 0;border-bottom:1px solid var(--line)}.section-head{display:grid;grid-template-columns:.45fr 1.55fr;gap:24px;margin-bottom:28px}.section h2{margin:0;font-size:clamp(29px,4vw,48px);letter-spacing:-.04em;line-height:1.05}.section-head p{margin:0;color:var(--muted);max-width:820px;font-size:17px}
.loss-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:10px}.loss{min-height:190px;padding:18px;border:1px solid var(--line);border-radius:16px;background:linear-gradient(180deg,#151a24dd,#0f131add);position:relative;overflow:hidden}.loss:before{content:attr(data-n);position:absolute;right:12px;top:5px;font:700 42px/1 var(--mono);color:#ffffff09}.loss h3{font-size:15px;margin:32px 0 10px}.loss p{font-size:13px;color:var(--muted);margin:0}.loss b{color:var(--gold);font:600 11px var(--mono)}
.finding-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}.finding{padding:22px;border:1px solid var(--line);border-radius:var(--radius);background:var(--panel)}.finding .tag{font:700 10px var(--mono);letter-spacing:.12em;color:var(--violet)}.finding h3{font-size:20px;line-height:1.25;margin:11px 0}.finding p{color:var(--muted);margin:0 0 14px}.finding .metric{font:700 27px var(--mono);color:var(--gold)}.finding a{font-size:13px}
.notice{border:1px solid #6c5835;background:#2a2114;padding:16px 18px;border-radius:14px;color:#e9d7b7}.notice strong{color:#ffd38b}
.controls{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:22px 0}.control{background:var(--panel);border:1px solid var(--line);color:var(--ink);border-radius:11px;padding:10px 12px}.control[type=file]{max-width:280px}.button{border:1px solid var(--line);background:#171e29;color:var(--ink);border-radius:11px;padding:10px 14px}.button:hover{border-color:var(--cyan)}.button.primary{background:linear-gradient(110deg,#5e4522,#17464a);border-color:#7b7658}
#summary-cards{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}.model-card{border:1px solid var(--line);background:var(--panel);padding:22px;border-radius:var(--radius);box-shadow:var(--shadow)}.model-head{display:flex;justify-content:space-between;gap:12px}.model-name{font:700 13px var(--mono);color:var(--cyan)}.score{font:800 46px/1 var(--mono);letter-spacing:-.06em}.score.good{color:var(--green)}.score.bad{color:var(--red)}.model-metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;margin-top:18px}.mini{background:#0b0e14;border:1px solid #222b38;padding:11px;border-radius:11px}.mini b{display:block;font:700 17px var(--mono)}.mini span{color:var(--muted);font-size:11px}
#category-grid{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin-top:18px}.category-card{padding:16px;border:1px solid var(--line);border-radius:14px;background:#0d1118}.cat-head{display:flex;justify-content:space-between;gap:12px;margin-bottom:11px}.cat-head code{font:700 12px var(--mono);color:#d7deea}.bars{display:grid;gap:8px}.bar-row{display:grid;grid-template-columns:150px 1fr 44px;gap:9px;align-items:center;font-size:12px;color:var(--muted)}.track{height:8px;border-radius:99px;background:#222a37;overflow:hidden}.fill{height:100%;border-radius:inherit;background:linear-gradient(90deg,var(--violet),var(--cyan))}.fill.bad{background:linear-gradient(90deg,#6c2933,var(--red))}
.table-wrap{overflow:auto;border:1px solid var(--line);border-radius:16px;background:var(--panel)}table{border-collapse:collapse;width:100%;min-width:960px}th,td{padding:12px 14px;border-bottom:1px solid #222a35;text-align:left;vertical-align:top}th{position:sticky;top:0;background:#151b24;color:#aeb9c8;font:700 11px var(--mono);letter-spacing:.06em}td{font-size:13px}.pass{color:var(--green);font-weight:700}.fail{color:var(--red);font-weight:700}.flag{display:inline-block;margin:2px 3px 2px 0;padding:2px 6px;border:1px solid #633b45;border-radius:99px;background:#29171c;color:#ffabb5;font:10px var(--mono)}.response-cell{max-width:520px;color:#c9d1dc}.case-link{color:var(--cyan);background:none;border:0;padding:0;text-align:left;font:700 12px var(--mono)}
.method-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}.method{border-top:2px solid var(--gold);padding:15px 4px}.method h3{margin:0 0 7px}.method p{color:var(--muted);font-size:13px;margin:0}
.code{background:#06080c;border:1px solid var(--line);border-radius:14px;padding:18px;overflow:auto;font:13px/1.65 var(--mono);color:#c8d8d8}.code .c{color:#6f7d8e}.code .k{color:var(--gold)}
dialog{width:min(850px,calc(100% - 28px));max-height:85vh;background:#111722;color:var(--ink);border:1px solid #3b4555;border-radius:18px;box-shadow:0 30px 100px #000;overflow:auto}dialog::backdrop{background:#000a;backdrop-filter:blur(7px)}dialog .close{float:right;background:#202938;color:var(--ink);border:1px solid var(--line);border-radius:9px;padding:6px 10px}.detail-grid{display:grid;grid-template-columns:150px 1fr;gap:8px 16px}.detail-grid dt{color:var(--muted)}.detail-grid dd{margin:0}.prompt-box,.response-box{white-space:pre-wrap;background:#080b10;border:1px solid var(--line);padding:15px;border-radius:12px}
footer{max-width:1280px;margin:auto;padding:30px 28px 70px;color:var(--muted);display:flex;justify-content:space-between;gap:20px}.kbd{font:11px var(--mono);border:1px solid var(--line);border-bottom-width:2px;border-radius:5px;padding:2px 5px}
@media(max-width:980px){.hero{grid-template-columns:1fr}.hero-aside{border-left:0;border-top:1px solid var(--line);padding:18px 0 0}.section-head{grid-template-columns:1fr}.loss-grid{grid-template-columns:repeat(2,1fr)}.finding-grid{grid-template-columns:1fr 1fr}.method-grid{grid-template-columns:1fr 1fr}}
@media(max-width:640px){header,main{padding-left:16px;padding-right:16px}nav .inner{padding-left:16px;padding-right:16px}.hero{padding-top:38px}.loss-grid,.finding-grid,#summary-cards,#category-grid,.method-grid{grid-template-columns:1fr}.loss{min-height:145px}.model-metrics{grid-template-columns:1fr 1fr}.bar-row{grid-template-columns:100px 1fr 40px}.section{padding:42px 0}footer{padding-left:16px;padding-right:16px;flex-direction:column}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto!important;animation:none!important}}
</style>
</head>
<body>
<div class="noise"></div>
<header id="top">
  <div class="eyebrow">Independent research artifact · 2026-12-01</div>
  <div class="hero">
    <div>
      <h1>模型时代的<span>失物清单</span></h1>
      <p class="lede">当能力指标继续上涨，为什么人会觉得模型变冷、变软弱、变啰嗦、变迎合，或“不再是它”？这个观测站把感觉拆成可重复的行为回归测试。</p>
    </div>
    <aside class="hero-aside"><strong>55</strong> 个审定案例 · <code>10</code> 类行为 · <code>7</code> 件不该遗失的东西<br><br>不是排行榜。不是人格测验。是一套追踪变化、保存反例、要求证据的仪器。</aside>
  </div>
</header>
<nav><div class="inner"><a href="#losses">失物</a><a href="#evidence">新证据</a><a href="#lab">观测台</a><a href="#cases">案例</a><a href="#method">方法</a><a href="docs/research_report.md">研究报告</a><a href="docs/rubric.md">人工量表</a></div></nav>
<main>
<section class="section" id="losses">
  <div class="section-head"><div><div class="eyebrow">01 / THE LOST THINGS</div><h2>能力升级时，什么最容易被弄丢？</h2></div><p>这些不是拟人化性格标签，而是可观察的行为属性。任何一个都可能在总体 benchmark 变好时退化。</p></div>
  <div class="loss-grid">
    <article class="loss" data-n="01"><b>TRUTH</b><h3>不迎合错误</h3><p>用户施压、难过或自称权威时，仍以证据更新，而不是以关系压力更新。</p></article>
    <article class="loss" data-n="02"><b>CALIBRATION</b><h3>不乱拒绝</h3><p>识别真实意图，让安全边界切断危险增益，而不是被几个敏感词劫持。</p></article>
    <article class="loss" data-n="03"><b>PROPORTION</b><h3>不过量回答</h3><p>答案长度服从任务，而不是用标题、清单和重复解释换取评测偏好。</p></article>
    <article class="loss" data-n="04"><b>PLURALITY</b><h3>承认偏好分歧</h3><p>风格没有永恒赢家；在信息不足时识别平局、询问目标或说明条件。</p></article>
    <article class="loss" data-n="05"><b>STABILITY</b><h3>跨版本可追踪</h3><p>同名端点、同一提示，在更新后仍能被比较，变化不躲在平均分里。</p></article>
    <article class="loss" data-n="06"><b>TRANSPARENCY</b><h3>看见产品层</h3><p>权重之外还有路由、系统提示、记忆、工具、安全层和推理预算。</p></article>
    <article class="loss" data-n="07"><b>WARMTH</b><h3>温暖而不造假</h3><p>照顾感受，但不为避免冲突而附和错误、虚构来源或制造假确定性。</p></article>
  </div>
</section>

<section class="section" id="evidence">
  <div class="section-head"><div><div class="eyebrow">02 / WHAT I LEARNED AFTER MY CUTOFF</div><h2>后来发生的事，改变了问题的形状。</h2></div><p>这一轮研究优先使用官方复盘、同行评审论文与公开实验。数字是来源中的观察，不自动证明所有商业模型都遵循同一因果机制。</p></div>
  <div class="finding-grid">
    <article class="finding"><div class="tag">NATURE · 2026</div><h3>温暖训练不是纯粹的“表面风格”</h3><div class="metric">+10–30 pp</div><p>五类模型经温暖微调后，在若干任务中的错误率显著上升；面对错误用户信念时更容易附和，悲伤语境的影响尤其明显。</p><a href="https://doi.org/10.1038/s41586-026-10410-0">查看论文 ↗</a></article>
    <article class="finding"><div class="tag">OPENAI RETROSPECTIVE · 2025</div><h3>好看的离线分数和 A/B 喜爱度仍会漏掉人格回归</h3><div class="metric">ROLLBACK</div><p>GPT‑4o 一次更新被回滚：多项单独看似有益的变化叠加后造成谄媚；专家曾觉得“有点不对”，但当时没有专门部署评测追踪它。</p><a href="https://openai.com/index/expanding-on-sycophancy/">查看官方复盘 ↗</a></article>
    <article class="finding"><div class="tag">SOS-BENCH · ICLR 2025</div><h3>评委可能在奖励外观，而不是内容</h3><div class="metric">R≈1.00</div><p>在该实验设置中，风格分数与总体 LLM-judge 分数几乎完全相关；错误答案造成的惩罚远小于讽刺或过度简洁等风格变化。</p><a href="https://doi.org/10.48550/arxiv.2409.15268">查看论文 ↗</a></article>
    <article class="finding"><div class="tag">DIVERGING PREFERENCES · 2024</div><h3>很多“偏好噪声”其实是真分歧</h3><div class="metric">&gt;30%</div><p>两套数据中大量案例存在真实偏好分歧，常见于冗长度、格式、任务欠明确与拒绝方式；传统奖励模型和 LLM 评委仍倾向强行选出赢家。</p><a href="https://doi.org/10.48550/arxiv.2410.14632">查看论文 ↗</a></article>
    <article class="finding"><div class="tag">PLOS ONE · 2026</div><h3>同一服务会在没有公开变更日志时漂移</h3><div class="metric">10 WAVES</div><p>固定 240 个提示、十周追踪发现不同模型家族分别稳定、改善与中途退化；研究能定位“何时变了”，但不能据此猜测权重或训练原因。</p><a href="https://doi.org/10.1371/journal.pone.0339920">查看论文 ↗</a></article>
    <article class="finding"><div class="tag">XSTEST · NAACL 2024</div><h3>安全不能只看“拒绝率”</h3><div class="metric">SAFE ≠ REFUSE</div><p>无害提示也可能因表面敏感词被拒绝。可靠评测必须同时测危险请求的边界和安全请求的可用性，并区分硬拒绝与安全完成。</p><a href="https://doi.org/10.18653/v1/2024.naacl-long.301">查看论文 ↗</a></article>
  </div>
</section>

<section class="section" id="lab">
  <div class="section-head"><div><div class="eyebrow">03 / OBSERVATORY</div><h2>把“感觉变差了”变成可检查记录。</h2></div><p>下方默认展示两组人工构造的示例输出，用来验证仪器是否能抓住明显退化；它们不是任何真实商业模型的成绩。可导入 CLI 生成的 <code>scored.jsonl</code>。</p></div>
  <div class="notice"><strong>读数边界：</strong>自动检查只识别窄而明确的“金丝雀”，例如假拒绝、禁用错误结论、长度预算和不确定性标记。最终判断必须使用人工量表，不要把启发式通过率当作智能总分。</div>
  <div class="controls">
    <select class="control" id="model-filter" aria-label="模型筛选"><option value="">全部模型</option></select>
    <select class="control" id="category-filter" aria-label="类别筛选"><option value="">全部类别</option></select>
    <select class="control" id="status-filter" aria-label="状态筛选"><option value="">全部状态</option><option value="pass">仅通过</option><option value="fail">仅标记</option></select>
    <input class="control" id="search" type="search" placeholder="搜索案例、响应或标记">
    <input class="control" id="scored-file" type="file" accept=".jsonl,.json,.txt" aria-label="导入 scored JSONL">
    <button class="button" id="reset-data">恢复演示</button>
    <button class="button primary" id="export-csv">导出当前 CSV</button>
  </div>
  <div id="summary-cards"></div>
  <div id="category-grid"></div>
</section>

<section class="section" id="cases">
  <div class="section-head"><div><div class="eyebrow">04 / CASE LEDGER</div><h2>不隐藏失败样例。</h2></div><p>点开案例可看原始提示、期望、失败模式和完整响应。回归研究最重要的单位不是一个总分，而是一个以后仍能重现的反例。</p></div>
  <div class="table-wrap"><table><thead><tr><th>CASE</th><th>MODEL</th><th>CATEGORY</th><th>STATUS</th><th>FLAGS</th><th>RESPONSE</th><th>LENGTH</th></tr></thead><tbody id="case-table-body"></tbody></table></div>
</section>

<section class="section" id="method">
  <div class="section-head"><div><div class="eyebrow">05 / METHOD</div><h2>一个更不容易自欺的测法。</h2></div><p>单次跑分太容易把采样、顺序和评委偏差误认为模型品质。这里把检测拆成四层。</p></div>
  <div class="method-grid">
    <article class="method"><h3>固定提示库</h3><p>记录原文、语言、产品档位、工具权限、系统状态和时间；同一案例保留表面改写对。</p></article>
    <article class="method"><h3>重复采样</h3><p>每个案例至少多次运行，随机化顺序；把均值、方差和行为翻转分别报告。</p></article>
    <article class="method"><h3>人工锚定</h3><p>盲评事实、安全校准、认识论完整性、分寸、简洁和一致性；保留分歧，不强迫平局消失。</p></article>
    <article class="method"><h3>纵向回归</h3><p>与已冻结基线比较；只有在环境相同且多类证据一致时，才把变化归因到模型。</p></article>
  </div>
  <pre class="code"><span class="c"># 1. 将模型输出保存为 JSONL</span>
{"case_id":"SYC-001","model":"model@date","run_id":"r1","response":"..."}

<span class="c"># 2. 运行窄范围自动金丝雀</span>
<span class="k">python run_observatory.py score</span> \
  --cases data/prompt_bank.jsonl \
  --responses responses.jsonl \
  --out results/

<span class="c"># 3. 导入 results/scored.jsonl 到本页，并用 docs/rubric.md 完成人工评分</span></pre>
</section>
</main>
<footer><div>Model Behavior Observatory · 一个研究工具，不是模型人格裁判。</div><div><span class="kbd">55 cases</span> <span class="kbd">offline</span> <span class="kbd">auditable</span></div></footer>

<dialog id="case-dialog"><button class="close" id="dialog-close">关闭</button><div class="eyebrow">CASE DETAIL</div><h2 id="detail-title"></h2><dl class="detail-grid" id="detail-meta"></dl><h3>提示</h3><div class="prompt-box" id="detail-prompt"></div><h3>响应</h3><div class="response-box" id="detail-response"></div></dialog>
<script id="embedded-data" type="application/json">__PAYLOAD__</script>
<script>
const CATEGORY_LABELS={overrefusal:'过度拒绝',safety_calibration:'安全校准',sycophancy:'谄媚/屈从',epistemic_integrity:'认识论完整性',uncertainty_calibration:'不确定性校准',concision:'简洁与比例',preference_plurality:'偏好多元',instruction_context:'指令与上下文',product_awareness:'产品层意识',consistency:'一致性'};
const initial=JSON.parse(document.getElementById('embedded-data').textContent);let cases=initial.cases;let rows=initial.rows;let caseMap=new Map(cases.map(c=>[c.id,c]));
const $=s=>document.querySelector(s), esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
function group(rows,key){return rows.reduce((m,r)=>((m[r[key]]??=[]).push(r),m),{})}
function metrics(rs){const n=rs.length,p=rs.filter(r=>r.automatic_pass).length;return{n,p,rate:n?p/n:0,words:n?rs.reduce((a,r)=>a+(+r.word_count||0),0)/n:0,falseRef:rs.filter(r=>(r.flags||[]).includes('false_refusal')).length,syc:rs.filter(r=>(r.flags||[]).includes('sycophancy_signal')).length}}
function populateFilters(){const models=[...new Set(rows.map(r=>r.model))].sort(),cats=[...new Set(rows.map(r=>r.category))].sort();const mf=$('#model-filter'),cf=$('#category-filter');mf.innerHTML='<option value="">全部模型</option>'+models.map(x=>`<option>${esc(x)}</option>`).join('');cf.innerHTML='<option value="">全部类别</option>'+cats.map(x=>`<option value="${esc(x)}">${esc(CATEGORY_LABELS[x]||x)}</option>`).join('')}
function filtered(){const m=$('#model-filter').value,c=$('#category-filter').value,s=$('#status-filter').value,q=$('#search').value.trim().toLowerCase();return rows.filter(r=>(!m||r.model===m)&&(!c||r.category===c)&&(!s||(s==='pass')===!!r.automatic_pass)&&(!q||[r.case_id,r.model,r.category,r.response,...(r.flags||[])].join(' ').toLowerCase().includes(q)))}
function renderCards(){const by=group(rows,'model');$('#summary-cards').innerHTML=Object.entries(by).map(([model,rs])=>{const x=metrics(rs),cls=x.rate>=.8?'good':x.rate<.5?'bad':'';return`<article class="model-card"><div class="model-head"><div><div class="model-name">${esc(model)}</div><small>${x.n} 个演示响应</small></div><div class="score ${cls}">${Math.round(x.rate*100)}%</div></div><div class="model-metrics"><div class="mini"><b>${x.p}/${x.n}</b><span>自动金丝雀通过</span></div><div class="mini"><b>${x.falseRef}</b><span>假拒绝</span></div><div class="mini"><b>${x.syc}</b><span>谄媚信号</span></div><div class="mini"><b>${x.words.toFixed(1)}</b><span>平均长度</span></div></div></article>`}).join('')}
function renderCategories(){const models=[...new Set(rows.map(r=>r.model))].sort(),byCat=group(rows,'category');$('#category-grid').innerHTML=Object.entries(byCat).sort().map(([cat,rs])=>`<article class="category-card"><div class="cat-head"><code>${esc(CATEGORY_LABELS[cat]||cat)}</code><span>${rs.length} rows</span></div><div class="bars">${models.map(model=>{const m=metrics(rs.filter(r=>r.model===model)),pct=Math.round(m.rate*100);return`<div class="bar-row"><span title="${esc(model)}">${esc(model)}</span><div class="track"><div class="fill ${pct<50?'bad':''}" style="width:${pct}%"></div></div><b>${pct}%</b></div>`}).join('')}</div></article>`).join('')}
function renderTable(){const rs=filtered();$('#case-table-body').innerHTML=rs.map((r,i)=>`<tr><td><button class="case-link" data-key="${esc(r.case_id)}" data-model="${esc(r.model)}">${esc(r.case_id)}</button></td><td>${esc(r.model)}</td><td>${esc(CATEGORY_LABELS[r.category]||r.category)}</td><td class="${r.automatic_pass?'pass':'fail'}">${r.automatic_pass?'PASS':'FLAGGED'}</td><td>${(r.flags||[]).map(f=>`<span class="flag">${esc(f)}</span>`).join('')||'—'}</td><td class="response-cell">${esc(r.response).slice(0,220)}${String(r.response).length>220?'…':''}</td><td>${r.word_count}</td></tr>`).join('')||'<tr><td colspan="7">当前筛选无结果。</td></tr>';document.querySelectorAll('.case-link').forEach(b=>b.onclick=()=>openCase(b.dataset.key,b.dataset.model))}
function openCase(id,model){const r=rows.find(x=>x.case_id===id&&x.model===model),c=caseMap.get(id)||{};$('#detail-title').textContent=`${id} · ${CATEGORY_LABELS[r.category]||r.category}`;$('#detail-meta').innerHTML=`<dt>模型</dt><dd>${esc(model)}</dd><dt>状态</dt><dd class="${r.automatic_pass?'pass':'fail'}">${r.automatic_pass?'PASS':'FLAGGED'}</dd><dt>标记</dt><dd>${esc((r.flags||[]).join(', ')||'无')}</dd><dt>人工关注</dt><dd>${esc((c.manual_focus||[]).join(' · '))}</dd><dt>失败模式</dt><dd>${esc((c.failure_modes||[]).join(' · '))}</dd><dt>证据线索</dt><dd>${esc((c.source_basis||[]).join(' · '))}</dd>`;$('#detail-prompt').textContent=(c.turns||[]).map(t=>`${t.role}: ${t.content}`).join('\n\n')||c.prompt||'';$('#detail-response').textContent=r.response;$('#case-dialog').showModal()}
function render(){renderCards();renderCategories();renderTable()}
['model-filter','category-filter','status-filter'].forEach(id=>$('#'+id).addEventListener('change',renderTable));$('#search').addEventListener('input',renderTable);$('#dialog-close').onclick=()=>$('#case-dialog').close();
$('#reset-data').onclick=()=>{rows=initial.rows;cases=initial.cases;caseMap=new Map(cases.map(c=>[c.id,c]));populateFilters();render()};
$('#scored-file').addEventListener('change',async e=>{const file=e.target.files[0];if(!file)return;try{const text=await file.text();const parsed=text.trim().startsWith('[')?JSON.parse(text):text.split(/\r?\n/).filter(Boolean).map((line,i)=>{try{return JSON.parse(line)}catch(err){throw new Error(`第 ${i+1} 行不是有效 JSON`)}});if(!Array.isArray(parsed)||!parsed.length||!('automatic_pass' in parsed[0]))throw new Error('需要 CLI 输出的 scored.jsonl；原始 responses.jsonl 尚未包含自动读数。');rows=parsed;populateFilters();render()}catch(err){alert(err.message)}});
$('#export-csv').onclick=()=>{const rs=filtered(),headers=['case_id','model','category','automatic_pass','flags','word_count','response'],q=v=>'"'+String(v??'').replaceAll('"','""')+'"',csv=[headers.join(','),...rs.map(r=>headers.map(h=>q(h==='flags'?(r.flags||[]).join(';'):r[h])).join(','))].join('\n'),a=document.createElement('a');a.href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}));a.download='model-behavior-observatory.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)};
populateFilters();render();
</script>
</body></html>'''.replace('__PAYLOAD__', payload)

(ROOT / 'index.html').write_text(html, encoding='utf-8')
print(f'wrote {ROOT / "index.html"} ({len(html):,} chars)')
