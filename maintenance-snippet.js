// ==================================================================
// 設定
// ==================================================================
const config = {
  // メンテナンスモード: 'scheduled' | 'unknown' | 'urgent'
  mode: 'scheduled',

  // メンテナンス期間（タイムゾーン省略時は日本時間 +09:00 として扱います）
  // unknown / urgent では endTime は無視されます（null のままでOK）
  maintenance: {
    startTime: '2026-12-08T14:50:00',
    endTime: '2026-12-08T15:30:00',
  },

  // trueにすると期間に関係なく常にメンテナンス画面（テスト・緊急手動切替用）
  forceMaintenance: false,

  // 自動確認: 一定間隔でサーバーの復旧を確認し、復旧したら自動でリロードします
  autoRefresh: {
    enabled: true,
    seconds: 60,
    userControllable: true, // 訪問者がオン/オフを切り替え可能
  },

  // プレビュー: https://example.com/?preview=scheduled|unknown|urgent で
  // 期間に関係なく各モードの画面を確認できます（本番で不要なら false）
  preview: { enabled: true, param: 'preview' },

  serviceName: 'misskey.vip',

  // 作業内容（空配列なら非表示。urgent では常に非表示）
  workDetails: ['サーバーの物理メンテナンス'],
};

// ==================================================================
// モード別設定（primary: 塗り / accent: 文字・細線・スイープ帯 / graphic: トンボ・外枠専用）
// ==================================================================
const MODES = {
  scheduled: {
    code: 'SCHEDULED',
    badge: 'メンテナンス中',
    enLabel: 'SCHEDULED MAINTENANCE',
    title: '現在メンテナンス中です',
    description: 'サービス向上のための更新作業を行っています。<br>完了まで今しばらくお待ちください。',
    showCountdown: true,
    showTimeRange: true,
    primary: '252 159 168',  // #fc9fa8
    accent: '245 122 165',   // #f57aa5
    graphic: '224 86 127',   // #e0567f
  },
  unknown: {
    code: 'RECOVERY',
    badge: 'メンテナンス中',
    enLabel: 'SERVICE RECOVERY',
    title: '現在メンテナンス中です',
    description: 'サービスの復旧に向けて作業を行っています。<br>完了まで今しばらくお待ちください。',
    showCountdown: false,
    showTimeRange: false,
    primary: '168 203 198',  // #a8cbc6
    accent: '73 169 164',    // #49a9a4
    graphic: '0 146 153',    // #009299
  },
  urgent: {
    code: 'URGENT',
    badge: '緊急メンテナンス',
    enLabel: 'EMERGENCY MAINTENANCE',
    title: '緊急メンテナンス中',
    description: '問題を認識しており、復旧作業を進めています。<br>復旧まで今しばらくお待ちください。',
    showCountdown: false,
    showTimeRange: false,
    primary: '229 152 155',  // #e5989b
    accent: '194 97 126',    // #c2617e
    graphic: '185 68 82',    // #b94452
  },
};

// ==================================================================
// エントリーポイント
// ==================================================================
export default {
  async fetch(request) {
    const url = new URL(request.url);

    // プレビュー（status 200 で返すので、ダッシュボードやiframeでも表示可能）
    const previewMode = config.preview.enabled ? url.searchParams.get(config.preview.param) : null;
    if (previewMode && Object.hasOwn(MODES, previewMode)) {
      return maintenanceResponse(request, { ...config, mode: previewMode }, 200, true);
    }

    if (!config.forceMaintenance && !isMaintenanceTime(config)) {
      return fetch(request); // 期間外はオリジンへ素通し
    }
    return maintenanceResponse(request, config, 503, false);
  },
};

// ==================================================================
// 日時ユーティリティ・期間判定
// ==================================================================
const hasTz = (t) => /(?:Z|[+-]\d{2}:?\d{2})$/i.test(t);
const toJstIso = (t) => (t ? (hasTz(t) ? t : `${t}+09:00`) : '');
const toMs = (t) => (t ? Date.parse(toJstIso(t)) : NaN);

const jstFormatter = new Intl.DateTimeFormat('ja-JP', {
  timeZone: 'Asia/Tokyo',
  year: 'numeric',
  month: '2-digit',
  day: '2-digit',
  hour: '2-digit',
  minute: '2-digit',
  hour12: false,
});

const jstDateStamp = () => {
  const parts = new Intl.DateTimeFormat('ja-JP', {
    timeZone: 'Asia/Tokyo',
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
  }).formatToParts(new Date());
  const get = (type) => parts.find((p) => p.type === type)?.value || '';
  return `${get('year')}.${get('month')}.${get('day')}`;
};

const formatJst = (iso) => {
  const ms = Date.parse(iso);
  return Number.isNaN(ms) ? '' : jstFormatter.format(new Date(ms));
};

const jstYear = () =>
  new Intl.DateTimeFormat('en-US', { timeZone: 'Asia/Tokyo', year: 'numeric' }).format(new Date());

function isMaintenanceTime(cfg) {
  const now = Date.now();
  const start = toMs(cfg.maintenance.startTime);
  const end = cfg.mode === 'scheduled' ? toMs(cfg.maintenance.endTime) : NaN;
  if (Number.isNaN(start)) return false;
  return now >= start && (Number.isNaN(end) || now < end);
}

// ==================================================================
// レスポンス生成
// ==================================================================
function maintenanceResponse(request, cfg, status, isPreview) {
  const end = cfg.mode === 'scheduled' ? toMs(cfg.maintenance.endTime) : NaN;
  let retry = cfg.mode === 'urgent' ? 300 : 3600;
  if (!Number.isNaN(end)) {
    retry = Math.min(Math.max(Math.ceil((end - Date.now()) / 1000), 60), 3600);
  }

  const headers = {
    'Cache-Control': 'no-store',
    'X-Maintenance': '1', // クライアント側の復旧確認に使う目印
    'X-Content-Type-Options': 'nosniff',
    'X-Robots-Tag': 'noindex, nofollow',
    'Vary': 'Accept',
  };
  if (!isPreview) headers['Retry-After'] = String(retry);

  // GET / HEAD 以外、または HTML を求めていないリクエスト（API・画像・WebSocket等）には JSON を返す
  const isGetOrHead = request.method === 'GET' || request.method === 'HEAD';
  const wantsHtml = isPreview || (isGetOrHead && (request.headers.get('Accept') || '').includes('text/html'));

  if (!wantsHtml) {
    const body = request.method === 'HEAD'
      ? null
      : JSON.stringify({
          error: {
            code: 'MAINTENANCE',
            message: 'Service is under maintenance.',
          },
        });
    return new Response(body, {
      status,
      headers: { ...headers, 'Content-Type': 'application/json; charset=utf-8' },
    });
  }

  const body = request.method === 'HEAD' ? null : renderPage(cfg, isPreview);
  // Misskey の Service Worker は 5xx レスポンスを独自の offline page に置き換える。
  // ブラウザへ返す HTML だけ 200 にして、Worker のメンテナンス画面を優先表示させる。
  const htmlStatus = request.method === 'GET' ? 200 : status;
  return new Response(body, {
    status: htmlStatus,
    headers: { ...headers, 'Content-Type': 'text/html; charset=utf-8' },
  });
}

const esc = (s) =>
  String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

// 12ペア二重歯（0,10,30,40...330,340度）のSVG歯車リングを生成
function buildGearSvg() {
  const teeth = [];
  for (let i = 0; i < 12; i++) {
    for (const offset of [0, 10]) {
      const deg = i * 30 + offset;
      teeth.push(`<polygon points="200,14 195,28 205,28" transform="rotate(${deg} 200 200)"/>`);
    }
  }
  return `<svg class="ambient-gear" viewBox="0 0 400 400" aria-hidden="true">
    <circle cx="200" cy="200" r="164" fill="none" stroke="currentColor" stroke-width="1" stroke-dasharray="4 6" opacity="0.55"/>
    <circle cx="200" cy="200" r="142" fill="none" stroke="currentColor" stroke-width="0.8" opacity="0.35"/>
    <g fill="currentColor" opacity="0.45">${teeth.join('')}</g>
  </svg>`;
}

// 不揃いな上昇パーティクル（親: 上昇 / 子: 揺れ のラッパー分離）
function buildParticlesHtml() {
  const specs = [
    { left: 8,  size: 10, dur: 11, delay: -2.4, sway: 2.2, shape: 'sq' },
    { left: 19, size: 6,  dur: 8,  delay: -5.1, sway: 1.7, shape: 'dot' },
    { left: 31, size: 12, dur: 14, delay: -8.6, sway: 2.6, shape: 'sq' },
    { left: 46, size: 7,  dur: 9,  delay: -1.3, sway: 1.9, shape: 'dot' },
    { left: 62, size: 11, dur: 13, delay: -6.8, sway: 2.4, shape: 'sq' },
    { left: 74, size: 6,  dur: 7,  delay: -3.2, sway: 1.6, shape: 'dot' },
    { left: 86, size: 13, dur: 15, delay: -9.5, sway: 2.8, shape: 'sq' },
    { left: 93, size: 8,  dur: 10, delay: -4.4, sway: 2.0, shape: 'dot' },
  ];
  return specs
    .map(
      (p) =>
        `<span class="particle" style="--x:${p.left}%;--sz:${p.size}px;--dur:${p.dur}s;--del:${p.delay}s;--sway:${p.sway}s"><i class="particle__inner particle__inner--${p.shape}"></i></span>`
    )
    .join('');
}

// ==================================================================
// ページHTML
// ==================================================================
function renderPage(cfg, isPreview) {
  const m = MODES[cfg.mode] || MODES.scheduled;
  const { maintenance, autoRefresh: ar } = cfg;
  const name = esc(cfg.serviceName);
  const start = toJstIso(maintenance.startTime);
  const end = cfg.mode === 'scheduled' ? toJstIso(maintenance.endTime) : '';
  const hasEnd = Boolean(end && !Number.isNaN(Date.parse(end)));
  const pollable = ar.enabled && ar.seconds > 0 && !isPreview;
  const marqueeUnit = `${m.enLabel} / ${cfg.serviceName.toUpperCase()} / HTTP 503`;

  const data = JSON.stringify({
    start,
    end,
    sec: ar.seconds,
    auto: pollable,
    userCtl: ar.userControllable && ar.seconds > 0 && !isPreview,
    preview: isPreview,
    cd: m.showCountdown && hasEnd,
  }).replace(/</g, '\\u003c');

  const rows = [];
  if (m.showTimeRange && hasEnd) {
    rows.push(
      `<div><dt>PERIOD</dt><dd>${esc(formatJst(start))} 〜 ${esc(formatJst(end))} <small>JST</small></dd></div>`
    );
  } else if (cfg.mode !== 'scheduled') {
    rows.push(`<div><dt>RECOVERY</dt><dd>未定</dd></div>`);
  }
  if (cfg.mode !== 'urgent' && cfg.workDetails?.length) {
    rows.push(`<div><dt>DETAILS</dt><dd>${cfg.workDetails.map(esc).join('<br>')}</dd></div>`);
  }

  const clock = m.showCountdown && hasEnd
    ? `<section class="clock-wrap" aria-label="再開までの時間">
         <div class="clock-head">
           <span class="micro-label">ESTIMATED RESUME</span>
           <span class="clock-pct" id="pct">0%</span>
         </div>
         <div class="fill-in" style="--d:.34s">
           <div class="fill-in__body">
             <p class="clock" id="clock" role="timer">--:--:--</p>
             <p class="soon" id="soon" hidden>まもなく再開します。復旧を確認しています…</p>
           </div>
           <span class="fill-in__band" aria-hidden="true"></span>
         </div>
         <div class="bar" role="progressbar" aria-label="メンテナンスの進行" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" id="bar"><i id="fill"></i></div>
       </section>`
    : '';

  const controls = ar.seconds > 0 && !isPreview
    ? `<div class="controls">
         ${ar.userControllable ? `<button type="button" class="switch" id="auto" role="switch" aria-checked="${pollable}"><span class="knob"></span><span>復旧を自動で確認する</span></button>` : ''}
         <button type="button" class="ghost" id="check"><span class="ghost__bg" aria-hidden="true"></span><span class="ghost__label">今すぐ確認</span></button>
       </div>`
    : '';

  return `<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<title>${esc(m.badge)} | ${name}</title>
${pollable ? `<noscript><meta http-equiv="refresh" content="${ar.seconds}"></noscript>` : ''}
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;500&family=Inter:wght@400;600&family=Jost:wght@400;600;700&family=M+PLUS+1p:wght@400;500;700&display=swap" rel="stylesheet">
<style>
:root{
  --color-surface:245 243 243;
  --color-surface-elevated:255 255 255;
  --color-surface-muted:249 250 251;
  --color-fg:71 85 105;
  --color-fg-muted:107 114 128;
  --color-border-subtle:231 229 228;
  --color-primary:${m.primary};
  --color-accent:${m.accent};
  --color-graphic:${m.graphic};
  --font-display:"Jost","Inter",sans-serif;
  --font-body:"Inter","M PLUS 1p","Hiragino Kaku Gothic ProN","Noto Sans JP",sans-serif;
  --font-mono:"Fira Code",ui-monospace,SFMono-Regular,monospace;
  --mq-notch:polygon(0 0,calc(100% - 12px) 0,100% 12px,100% 100%,12px 100%,0 calc(100% - 12px));
  --mq-notch-sm:polygon(0 0,calc(100% - 8px) 0,100% 8px,100% 100%,8px 100%,0 calc(100% - 8px));
  --ease-sweep:cubic-bezier(.77,0,.18,1);
  --ease-slide:cubic-bezier(.87,.05,.02,.97);
  --ease-whip:cubic-bezier(.91,.02,.12,.99);
}
@media(prefers-color-scheme:dark){
  :root{
    --color-surface:15 17 21;
    --color-surface-elevated:26 29 36;
    --color-surface-muted:34 37 46;
    --color-fg:226 232 240;
    --color-fg-muted:156 163 175;
    --color-border-subtle:51 65 85;
  }
}
[hidden]{display:none!important}
*{box-sizing:border-box;margin:0;padding:0}
html{-webkit-text-size-adjust:100%;scrollbar-gutter:stable}
body{
  min-height:100vh;min-height:100dvh;
  background-color:rgb(var(--color-surface));
  background-image:radial-gradient(rgb(var(--color-fg-muted) / .14) 1px,transparent 1px);
  background-size:15px 15px;
  color:rgb(var(--color-fg));
  font-family:var(--font-body);
  font-size:.925rem;
  line-height:1.9;
  letter-spacing:.025em;
  display:flex;align-items:center;justify-content:center;
  padding:clamp(2rem,6vw,4.5rem) clamp(1.25rem,5vw,3rem);
  overflow-x:hidden;
  position:relative;
}

/* 開幕カーテン（一回きり・終了後にDOM破棄） */
.curtain{
  position:fixed;inset:0;z-index:50;pointer-events:none;
  background:rgb(var(--color-primary));
  transform:translateX(0);
  animation:curtain-out .62s var(--ease-whip) .08s forwards;
}

/* 環境モーション層（無限ループ・本文の邪魔をしない背景装飾） */
.ambient{position:fixed;inset:0;z-index:0;pointer-events:none;overflow:hidden}
.ambient-gear-wrap{
  position:absolute;top:-110px;right:-110px;
  width:clamp(260px,42vmin,440px);height:clamp(260px,42vmin,440px);
  color:rgb(var(--color-graphic));
  opacity:.35;
}
.ambient-gear{
  width:100%;height:100%;
  animation:turn1 150s linear 0s infinite;
  transform-origin:center;
}
.ambient-particles{position:absolute;inset:0;perspective:800px}
.particle{
  position:absolute;left:var(--x);bottom:-30px;
  animation:rise var(--dur) linear var(--del) infinite;
}
.particle__inner{
  display:block;width:var(--sz);height:var(--sz);
  animation:sway var(--sway) ease-in-out alternate infinite;
}
.particle__inner--sq{
  border:1px solid rgb(var(--color-accent) / .45);
  background:rgb(var(--color-primary) / .14);
  clip-path:polygon(0 0,calc(100% - 3px) 0,100% 3px,100% 100%,3px 100%,0 calc(100% - 3px));
}
.particle__inner--dot{
  border-radius:9999px;
  background:rgb(var(--color-graphic) / .35);
}
.ambient-marquee{
  position:fixed;left:0;right:0;bottom:18px;z-index:0;
  pointer-events:none;overflow:hidden;white-space:nowrap;
  font-family:var(--font-display);
  font-size:clamp(3.2rem,9vw,6.5rem);
  font-weight:700;line-height:1;
  letter-spacing:10px;
  color:rgb(var(--color-fg) / .045);
  user-select:none;
}
.ambient-marquee__track{
  display:inline-flex;gap:4rem;
  animation:marquee 200s linear infinite;
}
body[data-paused="true"] .ambient-gear,
body[data-paused="true"] .particle,
body[data-paused="true"] .particle__inner,
body[data-paused="true"] .ambient-marquee__track,
body[data-paused="true"] .badge__dot{
  animation-play-state:paused;
}

/* メインステージ & 印刷物カード（影なし・多層オフセット枠・12px面取り・トンボ・角ドット・縦書きラベル） */
main{
  position:relative;z-index:2;
  width:100%;max-width:40rem;
}
.mq-card{
  position:relative;
  margin-left:1.35rem;
}
.mq-card__vlabel{
  position:absolute;left:-1.35rem;top:2px;
  font-family:var(--font-display);
  font-size:8px;font-weight:600;line-height:1;
  letter-spacing:.25em;text-transform:uppercase;
  writing-mode:vertical-rl;
  color:rgb(var(--color-fg-muted) / .75);
  user-select:none;
}
.mq-card__stack{
  position:absolute;inset:0;
  clip-path:var(--mq-notch);
  pointer-events:none;
  opacity:0;
}
.mq-card__stack--back{
  border:1px solid rgb(var(--color-accent) / .30);
  background:rgb(var(--color-accent) / .10);
  animation:stack-back .65s var(--ease-slide) .28s forwards;
}
.mq-card__stack--mid{
  border:1px solid rgb(var(--color-accent) / .42);
  background:rgb(var(--color-accent) / .18);
  animation:stack-mid .55s var(--ease-slide) .22s forwards;
}
.mq-card__body{
  position:relative;
  background:rgb(var(--color-surface-elevated));
  border:1px solid rgb(var(--color-border-subtle));
  clip-path:var(--mq-notch);
  padding:clamp(1.5rem,4.5vw,2.75rem);
}
.mq-card__frame{position:absolute;inset:-7px;pointer-events:none}
.mq-card__frame::before,.mq-card__frame::after{
  content:"";position:absolute;width:13px;height:13px;
}
.mq-card__frame::before{
  left:0;top:0;
  border-left:1px solid rgb(var(--color-graphic) / .45);
  border-top:1px solid rgb(var(--color-graphic) / .45);
}
.mq-card__frame::after{
  right:0;bottom:0;
  border-right:1px solid rgb(var(--color-graphic) / .45);
  border-bottom:1px solid rgb(var(--color-graphic) / .45);
}
.mq-card__dot{
  position:absolute;width:4px;height:4px;border-radius:9999px;
  background:rgb(var(--color-graphic) / .75);
  pointer-events:none;
  animation:spring-pop .55s ease .45s both;
}
.mq-card__dot--tr{right:-6px;top:-6px}
.mq-card__dot--bl{left:-6px;bottom:-6px}

/* セクションヘッダー3点セット（罫線 + 極小ラベル + 見出し） */
.head{
  display:flex;align-items:flex-end;justify-content:space-between;gap:1rem;
  padding-bottom:1rem;margin-bottom:1.75rem;
  position:relative;
}
.head::after{
  content:"";position:absolute;left:0;right:0;bottom:0;height:1px;
  background:rgb(var(--color-border-subtle));
  transform-origin:left center;
  animation:rule-grow .6s var(--ease-slide) .18s both;
}
.micro-label{
  display:inline-flex;align-items:center;gap:.45rem;
  font-family:var(--font-display);
  font-size:10px;font-weight:600;line-height:1;
  letter-spacing:.25em;text-transform:uppercase;
  color:rgb(var(--color-fg-muted));
}
.site{
  font-family:var(--font-display);
  font-size:1.15rem;font-weight:700;line-height:1.2;
  letter-spacing:-.02em;
  color:rgb(var(--color-fg));
  margin-top:.35rem;
}
.badge{
  display:inline-flex;align-items:center;gap:.5rem;
  padding:.3rem .75rem;
  background:rgb(var(--color-primary) / .22);
  border:1px solid rgb(var(--color-accent) / .45);
  clip-path:var(--mq-notch-sm);
  font-size:.75rem;font-weight:600;line-height:1;
  letter-spacing:.08em;
  color:rgb(var(--color-accent));
  white-space:nowrap;
}
.badge__dot-wrap{display:inline-flex;animation:spring-pop .5s ease .38s both}
.badge__dot{
  width:6px;height:6px;border-radius:9999px;
  background:rgb(var(--color-accent));
  animation:idle-pyon 3.2s ease-in-out 1.1s infinite;
}

/* スイープ出現演出（data-fill-in 相当・純CSSで0.45s×2再現） */
.fill-in{
  position:relative;display:inline-block;max-width:100%;
  overflow:hidden;vertical-align:top;
}
.fill-in__body{
  opacity:0;
  animation:reveal-now .01s linear calc(var(--d,.15s) + .46s) forwards;
}
.fill-in__band{
  position:absolute;inset:0;z-index:2;pointer-events:none;
  background:rgb(var(--color-accent));
  transform:translateX(-101%);
  animation:
    sweep-in .45s var(--ease-sweep) var(--d,.15s) both,
    sweep-out .45s var(--ease-sweep) calc(var(--d,.15s) + .52s) forwards;
}

h1{
  font-family:var(--font-display),var(--font-body);
  font-size:clamp(1.55rem,4.8vw,2.25rem);
  font-weight:700;line-height:1.35;
  letter-spacing:-.02em;
  font-feature-settings:"palt";
  color:rgb(var(--color-fg));
}
.title-wrap{margin-bottom:.9rem}
.lead{
  color:rgb(var(--color-fg-muted));
  font-size:.925rem;line-height:1.9;
  margin-bottom:2rem;
  animation:fade-up .6s ease-out .42s both;
}

/* カウントダウン & 進捗バー */
.clock-wrap{
  margin-bottom:2rem;
  padding:1.15rem 1.25rem;
  background:rgb(var(--color-surface-muted));
  border:1px solid rgb(var(--color-border-subtle));
  clip-path:var(--mq-notch-sm);
}
.clock-head{
  display:flex;align-items:center;justify-content:space-between;
  margin-bottom:.35rem;
}
.clock-pct{
  font-family:var(--font-mono);font-size:.75rem;
  letter-spacing:.1em;color:rgb(var(--color-accent));
}
.clock{
  font-family:var(--font-display);
  font-size:clamp(2.3rem,10vw,3.5rem);
  font-weight:700;line-height:1.15;
  font-variant-numeric:tabular-nums;
  letter-spacing:-.05em;
  color:rgb(var(--color-fg));
  margin:.1rem 0 .75rem;
}
.soon{
  font-size:.9rem;font-weight:600;
  color:rgb(var(--color-accent));
  margin:.35rem 0 .75rem;
}
.bar{
  height:3px;width:100%;
  background:rgb(var(--color-border-subtle));
  overflow:hidden;
}
.bar i{
  display:block;height:100%;width:0;
  background:rgb(var(--color-primary));
  transition:width 1s linear;
}

/* 情報リスト（点線区切り） */
dl{
  border-top:1px solid rgb(var(--color-border-subtle));
  margin-bottom:1.75rem;
  animation:fade-up .6s ease-out .52s both;
}
dl div{
  display:grid;grid-template-columns:6.5rem 1fr;gap:.75rem 1rem;
  align-items:baseline;
  padding:.75rem 0;
  border-bottom:1px dotted rgb(var(--color-border-subtle));
}
dt{
  font-family:var(--font-display);
  font-size:10px;font-weight:600;
  letter-spacing:.25em;text-transform:uppercase;
  color:rgb(var(--color-fg-muted));
}
dd{
  font-size:.9rem;font-variant-numeric:tabular-nums;
  color:rgb(var(--color-fg));
}
dd small{
  font-family:var(--font-display);font-size:10px;
  letter-spacing:.15em;color:rgb(var(--color-fg-muted));
}

/* コントロール（塗りが広がるホバー・フォーカスリング） */
.controls{
  display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;
  gap:.75rem 1.25rem;margin-bottom:.65rem;
  animation:fade-up .6s ease-out .6s both;
}
button{font:inherit;color:inherit;cursor:pointer;background:none;border:0}
button:focus-visible{
  outline:2px solid rgb(var(--color-primary));
  outline-offset:3px;
}
.switch{
  display:inline-flex;align-items:center;gap:.65rem;
  font-size:.82rem;color:rgb(var(--color-fg));
  padding:.2rem 0;
}
.knob{
  width:2.3rem;height:1.3rem;border-radius:9999px;
  background:rgb(var(--color-border-subtle));
  position:relative;transition:background .2s cubic-bezier(.4,0,.2,1);
}
.knob::after{
  content:"";position:absolute;top:3px;left:3px;
  width:calc(1.3rem - 6px);height:calc(1.3rem - 6px);
  border-radius:9999px;
  background:rgb(var(--color-surface-elevated));
  transition:transform .2s cubic-bezier(.4,0,.2,1);
}
.switch[aria-checked="true"] .knob{background:rgb(var(--color-primary))}
.switch[aria-checked="true"] .knob::after{transform:translateX(1rem)}

.ghost{
  position:relative;overflow:hidden;
  padding:.48rem 1.15rem;
  border:1px solid rgb(var(--color-accent) / .6);
  clip-path:var(--mq-notch-sm);
  font-size:.8rem;font-weight:600;letter-spacing:.08em;
  color:rgb(var(--color-accent));
  transition:color .22s ease;
}
.ghost__bg{
  position:absolute;inset:0;z-index:0;
  background:rgb(var(--color-primary));
  transform:translateX(-101%);
  transition:transform .26s var(--ease-sweep);
}
.ghost__label{position:relative;z-index:1}
@media(hover:hover){
  .ghost:hover:not([disabled]){color:#fff}
  .ghost:hover:not([disabled]) .ghost__bg{transform:translateX(0)}
}
.ghost[disabled]{opacity:.45;cursor:default}

#status{
  font-family:var(--font-mono);
  font-size:.75rem;letter-spacing:.02em;
  color:rgb(var(--color-fg-muted));
  min-height:1.4em;
}
.pv{
  display:inline-block;margin-bottom:.85rem;
  font-family:var(--font-display);font-size:10px;font-weight:600;
  letter-spacing:.2em;text-transform:uppercase;
  padding:.2rem .6rem;
  border:1px dashed rgb(var(--color-graphic) / .65);
  color:rgb(var(--color-graphic));
}
.foot{
  display:flex;align-items:center;justify-content:space-between;gap:1rem;
  margin-top:1.75rem;padding-left:1.35rem;
  font-family:var(--font-display);
  font-size:10px;letter-spacing:.2em;text-transform:uppercase;
  color:rgb(var(--color-fg-muted));
}

/* Keyframes */
@keyframes curtain-out{from{transform:translateX(0)}to{transform:translateX(101%)}}
@keyframes sweep-in{from{transform:translateX(-101%)}to{transform:translateX(0)}}
@keyframes sweep-out{from{transform:translateX(0)}to{transform:translateX(101%)}}
@keyframes reveal-now{to{opacity:1}}
@keyframes rule-grow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes fade-up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:translateY(0)}}
@keyframes stack-back{from{opacity:0;transform:translate(0,0)}to{opacity:1;transform:translate(6px,-6px)}}
@keyframes stack-mid{from{opacity:0;transform:translate(0,0)}to{opacity:1;transform:translate(3px,-3px)}}
@keyframes spring-pop{
  0%{transform:scale(0);opacity:0}
  55%{transform:scale(1.22);opacity:1}
  78%{transform:scale(.92)}
  100%{transform:scale(1);opacity:1}
}
@keyframes turn1{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
@keyframes rise{
  from{transform:translateY(0) rotateX(0deg) rotateY(0deg);opacity:0}
  10%{opacity:1}
  90%{opacity:1}
  to{transform:translateY(calc(-100vh - 20vmin)) rotateX(220deg) rotateY(60deg);opacity:0}
}
@keyframes sway{from{transform:translateX(-8px)}to{transform:translateX(8px)}}
@keyframes marquee{from{transform:translateX(0)}to{transform:translateX(-50%)}}
@keyframes idle-pyon{
  0%,82%{transform:translateY(0)}
  90%{transform:translateY(-3.5px)}
  100%{transform:translateY(0)}
}

/* レスポンシブ（chanmai-style 800px 境界） */
@media(max-width:800px){
  .head{flex-direction:column;align-items:flex-start}
  dl div{grid-template-columns:1fr;gap:.15rem}
  .mq-card{margin-left:1rem}
  .mq-card__vlabel{left:-1rem}
  .foot{padding-left:1rem;flex-direction:column;align-items:flex-start;gap:.25rem}
}

/* アクセシビリティ必須: 動きの軽減設定で全アニメ停止・即表示 */
@media(prefers-reduced-motion:reduce){
  .curtain,.fill-in__band{display:none!important}
  .fill-in__body{opacity:1!important;animation:none!important}
  .mq-card__stack--back{opacity:1!important;transform:translate(6px,-6px)!important;animation:none!important}
  .mq-card__stack--mid{opacity:1!important;transform:translate(3px,-3px)!important;animation:none!important}
  .ambient-gear,.particle,.particle__inner,.ambient-marquee__track,
  .badge__dot,.badge__dot-wrap,.mq-card__dot,.lead,dl,.controls,.head::after{
    animation:none!important;
  }
  .bar i,.knob,.knob::after,.ghost,.ghost__bg{transition:none!important}
}
</style>
</head>
<body>
<div class="curtain" id="curtain" aria-hidden="true"></div>
<div class="ambient" aria-hidden="true">
  <div class="ambient-gear-wrap">${buildGearSvg()}</div>
  <div class="ambient-particles">${buildParticlesHtml()}</div>
</div>
<div class="ambient-marquee" aria-hidden="true">
  <div class="ambient-marquee__track">
    <span>${esc(marqueeUnit)}</span><span>${esc(marqueeUnit)}</span><span>${esc(marqueeUnit)}</span><span>${esc(marqueeUnit)}</span>
  </div>
</div>
<main>
  <article class="mq-card">
    <span class="mq-card__vlabel" aria-hidden="true">${jstDateStamp()} / ${m.code} / 503</span>
    <div class="mq-card__stack mq-card__stack--back" aria-hidden="true"></div>
    <div class="mq-card__stack mq-card__stack--mid" aria-hidden="true"></div>
    <div class="mq-card__body">
      ${isPreview ? `<p class="pv">PREVIEW MODE / AUTO-CHECK DISABLED</p>` : ''}
      <header class="head">
        <div>
          <p class="micro-label"><span>//</span><span>${m.enLabel}</span></p>
          <p class="site">${name}</p>
        </div>
        <p class="badge"><span class="badge__dot-wrap" aria-hidden="true"><i class="badge__dot"></i></span><span>${esc(m.badge)}</span></p>
      </header>
      <div class="title-wrap">
        <div class="fill-in" style="--d:.16s">
          <div class="fill-in__body"><h1>${m.title}</h1></div>
          <span class="fill-in__band" aria-hidden="true"></span>
        </div>
      </div>
      <p class="lead">${m.description}</p>
      ${clock}
      ${rows.length ? `<dl>${rows.join('')}</dl>` : ''}
      ${controls}
      <p id="status" role="status" aria-live="polite"></p>
    </div>
    <span class="mq-card__frame" aria-hidden="true"></span>
    <span class="mq-card__dot mq-card__dot--tr" aria-hidden="true"></span>
    <span class="mq-card__dot mq-card__dot--bl" aria-hidden="true"></span>
  </article>
  <footer class="foot">
    <span>&copy; ${jstYear()} ${name}</span>
    <span>HTTP 503 SERVICE UNAVAILABLE</span>
  </footer>
</main>
<script>
(() => {
  // 開幕カーテンを終了後にDOM破棄（yui540-style）
  const curtain = document.getElementById('curtain');
  if (curtain) curtain.addEventListener('animationend', () => curtain.remove(), { once: true });

  const D = ${data};
  const $ = (id) => document.getElementById(id);
  const pad = (n) => String(n).padStart(2, '0');
  const store = {
    get: (k) => { try { return sessionStorage.getItem(k); } catch { return null; } },
    set: (k, v) => { try { sessionStorage.setItem(k, v); } catch {} },
  };

  const start = Date.parse(D.start);
  const end = Date.parse(D.end);
  const sw = $('auto');
  const btn = $('check');
  const st = $('status');

  let auto = D.auto;
  const saved = store.get('mt-auto');
  if (D.userCtl && saved !== null) auto = saved === '1';

  let checking = false;
  let lastChecked = 0;
  let errorMsg = '';
  let nextCheck = Date.now() + D.sec * 1000;

  const setSwitch = () => { if (sw) sw.setAttribute('aria-checked', String(auto)); };
  setSwitch();

  async function check() {
    if (D.preview || checking) return;
    checking = true;
    errorMsg = '';
    if (btn) btn.disabled = true;
    st.textContent = '復旧を確認しています…';

    const ac = new AbortController();
    const timer = setTimeout(() => ac.abort(), 10000);
    try {
      // ルートへのHEADはMisskeyのService Workerに横取りされることがあるため、
      // HTML扱いされない専用パス + JSON Acceptで確認する。
      const checkUrl = new URL('/__maintenance_check', location.origin);
      checkUrl.searchParams.set('t', String(Date.now()));
      const res = await fetch(checkUrl, {
        method: 'HEAD',
        cache: 'no-store',
        credentials: 'same-origin',
        redirect: 'manual',
        signal: ac.signal,
        headers: { Accept: 'application/json' },
      });
      if (res.type === 'opaqueredirect' || (!res.headers.has('x-maintenance') && res.status < 500)) {
        location.reload();
        return;
      }
      if (!res.headers.has('x-maintenance') && res.status >= 500) {
        finish('サーバー起動中です。しばらくお待ちください。');
        return;
      }
      finish('');
    } catch {
      finish('通信できませんでした。');
    } finally {
      clearTimeout(timer);
    }
  }

  function finish(msg) {
    checking = false;
    lastChecked = Date.now();
    errorMsg = msg;
    const isOverdue = D.cd && !Number.isNaN(end) && lastChecked >= end;
    const intervalSec = isOverdue ? Math.min(D.sec, 15) : D.sec;
    nextCheck = lastChecked + intervalSec * 1000;
    if (btn) btn.disabled = false;
    renderStatus();
  }

  function renderStatus() {
    if (D.preview || checking || D.sec <= 0) return;
    const now = Date.now();
    let text = '';
    if (auto) {
      const r = Math.max(0, Math.ceil((nextCheck - now) / 1000));
      text = 'NEXT CHECK ' + Math.floor(r / 60) + ':' + pad(r % 60);
      if (lastChecked) {
        const d = new Date(lastChecked);
        text += ' (LAST ' + pad(d.getHours()) + ':' + pad(d.getMinutes()) + ')';
      }
    } else {
      text = 'AUTO-CHECK OFF';
    }
    st.textContent = errorMsg ? errorMsg + ' / ' + text : text;
  }

  if (sw) {
    sw.addEventListener('click', () => {
      auto = !auto;
      store.set('mt-auto', auto ? '1' : '0');
      nextCheck = Date.now() + D.sec * 1000;
      setSwitch();
      renderStatus();
    });
  }
  if (btn) btn.addEventListener('click', check);

  document.addEventListener('visibilitychange', () => {
    document.body.dataset.paused = document.hidden ? 'true' : 'false';
    if (!document.hidden && auto && !checking && D.sec > 0 && Date.now() >= nextCheck) {
      check();
    }
  });

  function tick() {
    const now = Date.now();
    if (D.cd && !Number.isNaN(end)) {
      const left = end - now;
      const clock = $('clock');
      const soon = $('soon');
      if (left <= 0) {
        clock.hidden = true;
        soon.hidden = false;
        if (auto && !checking && nextCheck - now > 15000) {
          nextCheck = now + 15000;
        }
      } else {
        const s = Math.floor(left / 1000);
        const d = Math.floor(s / 86400);
        clock.textContent =
          (d > 0 ? d + 'D ' : '') +
          pad(Math.floor((s % 86400) / 3600)) + ':' +
          pad(Math.floor((s % 3600) / 60)) + ':' +
          pad(s % 60);
      }
      if (!Number.isNaN(start) && end > start) {
        const p = Math.min(100, Math.max(0, ((now - start) / (end - start)) * 100));
        $('fill').style.width = p + '%';
        $('bar').setAttribute('aria-valuenow', String(Math.round(p)));
        const pct = $('pct');
        if (pct) pct.textContent = Math.round(p) + '%';
      }
    }
    renderStatus();
    if (auto && !checking && !document.hidden && D.sec > 0 && now >= nextCheck) {
      check();
    }
  }

  tick();
  setInterval(tick, 1000);
})();
</script>
</body>
</html>`;
}
