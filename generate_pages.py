#!/usr/bin/env python3
from pathlib import Path
from string import Template

ROOT = Path(__file__).parent

CSS = r'''
:root {
  --surface: #f5f3f3;
  --surface-elevated: rgba(255, 255, 255, 0.86);
  --surface-muted: #f9fafb;
  --paper: #fcfcf3;
  --fg: #475569;
  --fg-strong: #4a3f55;
  --fg-muted: #6b7280;
  --border: #e7e5e4;
  --primary: #fc9fa8;
  --accent: __ACCENT__;
  --accent-rgb: __ACCENT_RGB__;
  --accent-ink: color-mix(in srgb, var(--accent) 35%, #4a3f55);
  --graphic: #e0567f;
  --mint: #a8cbc6;
  --rose: #c2617e;
  --font-body: Inter, "Hiragino Kaku Gothic ProN", "Noto Sans JP", "Yu Gothic", sans-serif;
  --font-display: "Avenir Next", Futura, Jost, Inter, "Noto Sans JP", sans-serif;
  --font-code: "SFMono-Regular", Consolas, "Liberation Mono", monospace;
  --slide: cubic-bezier(0.87, 0.05, 0.02, 0.97);
  --pop: cubic-bezier(0.2, 1.65, 0.47, 0.76);
  --sweep: cubic-bezier(0.77, 0, 0.18, 1);
  --notch: polygon(0 0, calc(100% - 14px) 0, 100% 14px, 100% 100%, 14px 100%, 0 calc(100% - 14px));
}

* { box-sizing: border-box; }
html { min-height: 100%; }
body {
  min-height: 100vh;
  margin: 0;
  color: var(--fg);
  font-family: var(--font-body);
  font-size: 15px;
  line-height: 1.9;
  letter-spacing: 0.025em;
  background:
    radial-gradient(circle at 1px 1px, rgba(194, 97, 126, 0.11) 1px, transparent 1.7px) 0 0 / 15px 15px,
    linear-gradient(115deg, var(--surface), var(--paper) 58%, #fbeff2);
  overflow-x: hidden;
}
a { color: inherit; }
button { font: inherit; }
::selection { background: rgba(var(--accent-rgb), 0.28); }

.language-switcher {
  position: absolute;
  top: 12px;
  right: 12px;
  z-index: 8;
  display: inline-flex;
  overflow: hidden;
  border: 1px solid rgba(var(--accent-rgb), 0.32);
  clip-path: polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px));
  background: rgba(255, 255, 255, 0.72);
}
.language-switcher button {
  min-width: 38px;
  min-height: 28px;
  padding: 0 8px;
  border: 0;
  background: transparent;
  color: var(--fg-muted);
  cursor: pointer;
  font-family: var(--font-display);
  font-size: 0.62rem;
  font-weight: 700;
  letter-spacing: 0.14em;
}
.language-switcher button + button { border-left: 1px solid rgba(var(--accent-rgb), 0.22); }
html[data-lang="ja"] [data-lang-choice="ja"],
html[data-lang="en"] [data-lang-choice="en"] {
  background: var(--accent-ink);
  color: white;
}
.language-switcher button:focus-visible {
  outline: 2px solid var(--fg-strong);
  outline-offset: -2px;
}

.skip-link {
  position: absolute;
  left: -10000px;
  top: auto;
  width: 1px;
  height: 1px;
  overflow: hidden;
}
.skip-link:focus {
  position: fixed;
  left: 16px;
  top: 16px;
  z-index: 100;
  width: auto;
  height: auto;
  padding: 8px 12px;
  border-radius: 999px;
  background: var(--fg-strong);
  color: white;
  outline: 2px solid var(--primary);
  outline-offset: 2px;
}

.ambient {
  position: fixed;
  inset: 0;
  z-index: 0;
  overflow: hidden;
  pointer-events: none;
}
.gear-ring {
  position: absolute;
  top: -7vmin;
  right: -8vmin;
  width: 45vmin;
  aspect-ratio: 1;
  border-radius: 50%;
  opacity: 0.72;
  background: repeating-conic-gradient(
    from 0deg,
    rgba(var(--accent-rgb), 0.18) 0 6deg,
    transparent 6deg 24deg,
    rgba(168, 203, 198, 0.24) 24deg 30deg,
    transparent 30deg 34deg
  );
  mask-image: radial-gradient(circle, transparent 0 53%, black 54% 69%, transparent 70%);
  animation: turn 150s linear infinite;
}
.gear-ring::before,
.gear-ring::after {
  content: "";
  position: absolute;
  inset: 10%;
  border: 1px dashed rgba(74, 63, 85, 0.24);
  border-radius: 50%;
}
.gear-ring::after {
  inset: 23%;
  border-color: rgba(var(--accent-rgb), 0.22);
  transform: rotate(10deg);
}
.gear-ring--small {
  top: auto;
  right: auto;
  left: -12vmin;
  bottom: -14vmin;
  width: 36vmin;
  opacity: 0.44;
  animation-duration: 110s;
  animation-direction: reverse;
}
@keyframes turn { to { transform: rotate(1turn); } }

.particle {
  position: absolute;
  bottom: -7vh;
  left: var(--x);
  width: var(--s);
  aspect-ratio: 1;
  opacity: 0.62;
  background: var(--c);
  clip-path: polygon(50% 0, 100% 50%, 50% 100%, 0 50%);
  animation: rise var(--dur) linear var(--delay) infinite;
}
@keyframes rise {
  from { transform: translateY(0) rotateX(0deg) rotateY(0deg); }
  to { transform: translateY(-116vh) rotateX(220deg) rotateY(60deg); }
}

.container {
  position: relative;
  z-index: 1;
  display: grid;
  place-items: center;
  width: min(940px, calc(100% - 32px));
  min-height: 100vh;
  margin: 0 auto;
  padding: 56px 0;
}
.error-card {
  position: relative;
  width: 100%;
  padding-left: 14px;
}
.card-stack {
  position: absolute;
  inset: 0;
  clip-path: var(--notch);
  pointer-events: none;
}
.card-stack--back {
  transform: translate(7px, -7px);
  border: 1px solid rgba(var(--accent-rgb), 0.28);
  background: rgba(var(--accent-rgb), 0.09);
}
.card-stack--mid {
  transform: translate(3.5px, -3.5px);
  border: 1px solid rgba(var(--accent-rgb), 0.38);
  background: rgba(var(--accent-rgb), 0.16);
}
.card-body {
  position: relative;
  overflow: hidden;
  clip-path: var(--notch);
  border: 1px solid var(--border);
  background: var(--surface-elevated);
  padding: clamp(30px, 5vw, 50px);
  text-align: center;
}
.card-body::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: 6;
  transform: translateX(-130%);
  background: rgb(var(--accent-rgb));
  animation: sweep-pass 1s var(--sweep) 0.18s both;
  pointer-events: none;
}
@keyframes sweep-pass {
  0% { transform: translateX(-130%); }
  42% { transform: translateX(0); }
  56% { transform: translateX(0); }
  100% { transform: translateX(130%); }
}
.card-frame::before,
.card-frame::after {
  content: "";
  position: absolute;
  z-index: 7;
  width: 13px;
  height: 13px;
  pointer-events: none;
}
.card-frame::before {
  left: -7px;
  top: -7px;
  border-left: 1px solid rgba(224, 86, 127, 0.46);
  border-top: 1px solid rgba(224, 86, 127, 0.46);
}
.card-frame::after {
  right: -7px;
  bottom: -7px;
  border-right: 1px solid rgba(224, 86, 127, 0.46);
  border-bottom: 1px solid rgba(224, 86, 127, 0.46);
}
.card-dot {
  position: absolute;
  z-index: 7;
  width: 4px;
  height: 4px;
  border-radius: 999px;
  background: rgba(224, 86, 127, 0.72);
}
.card-dot--tr { right: -6px; top: -6px; }
.card-dot--bl { left: 8px; bottom: -6px; }
.card-label {
  position: absolute;
  left: 0;
  top: 10px;
  z-index: 8;
  color: rgba(107, 114, 128, 0.78);
  font-family: var(--font-display);
  font-size: 8px;
  font-weight: 700;
  letter-spacing: 0.25em;
  line-height: 1;
  text-transform: uppercase;
  writing-mode: vertical-rl;
}

.card-content {
  position: relative;
  z-index: 2;
  opacity: 0;
  transform: translateY(18px);
  animation: content-in 0.72s cubic-bezier(0.16, 1, 0.3, 1) 0.55s both;
}
@keyframes content-in { to { opacity: 1; transform: translateY(0); } }

.status-line {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  margin: 0 0 20px;
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.24em;
  line-height: 1.4;
  text-transform: uppercase;
}
.status-line::before {
  content: "";
  width: 34px;
  height: 1px;
  background: rgba(var(--accent-rgb), 0.65);
}
.status-code {
  color: var(--fg-strong);
  color: var(--accent-ink);
}
.icon-wrap {
  width: 68px;
  height: 68px;
  display: grid;
  place-items: center;
  margin: 0 auto 14px;
  color: var(--accent);
  border: 1px dashed rgba(var(--accent-rgb), 0.44);
  border-radius: 50%;
  background: rgba(var(--accent-rgb), 0.07);
  animation: icon-pop 0.78s var(--pop) 0.72s both;
}
.icon-wrap svg {
  width: 38px;
  height: 38px;
  stroke-width: 1.7;
}
@keyframes icon-pop {
  0% { opacity: 0; transform: scale(0.82); }
  58% { opacity: 1; transform: scale(1.06); }
  78% { transform: scale(0.98); }
  100% { opacity: 1; transform: scale(1); }
}
h1 {
  max-width: 720px;
  margin: 0 auto 18px;
  color: var(--fg-strong);
  font-family: var(--font-display);
  font-size: clamp(1.75rem, 5.4vw, 3.5rem);
  font-weight: 700;
  letter-spacing: -0.045em;
  line-height: 1.05;
  text-wrap: balance;
}
.lead {
  max-width: 650px;
  margin: 0 auto;
  color: var(--fg-muted);
  font-size: clamp(0.95rem, 2vw, 1.05rem);
  line-height: 2;
}
.notice {
  max-width: 620px;
  margin: 22px auto 0;
  padding: 11px 16px;
  border-left: 2px solid rgba(var(--accent-rgb), 0.72);
  background: rgba(var(--accent-rgb), 0.08);
  color: var(--fg);
  font-size: 0.86rem;
  line-height: 1.8;
  text-align: left;
}

.details {
  display: grid;
  gap: 10px;
  max-width: 620px;
  margin: 24px auto 0;
  text-align: left;
}
.detail-row {
  display: grid;
  grid-template-columns: minmax(110px, 0.6fr) minmax(0, 1.4fr);
  gap: 14px;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px dotted var(--border);
}
.detail-row dt {
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}
.detail-row dd {
  margin: 0;
  overflow-wrap: anywhere;
  color: var(--fg-strong);
  font-family: var(--font-code);
  font-size: 0.82rem;
  user-select: all;
}
.actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: 12px;
  margin-top: 22px;
}
.button {
  position: relative;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 42px;
  padding: 0 18px;
  overflow: hidden;
  border: 1px solid rgba(var(--accent-rgb), 0.54);
  clip-path: var(--notch);
  background: rgba(255, 255, 255, 0.52);
  color: var(--fg-strong);
  cursor: pointer;
  font-family: var(--font-display);
  font-size: 0.7rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}
.button::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  transform: translateX(-101%);
  background: rgba(var(--accent-rgb), 0.24);
  transition: transform 0.28s var(--slide);
}
@media (hover: hover) {
  .button:hover::before { transform: translateX(0); }
}
.button:focus-visible {
  outline: none;
  box-shadow: inset 0 0 0 2px var(--accent-ink);
}
a:focus-visible {
  outline: 2px solid var(--accent-ink);
  outline-offset: 3px;
}
.copy-status {
  min-height: 1.6em;
  margin: 10px 0 0;
  color: var(--fg-strong);
  color: var(--accent-ink);
  font-size: 0.78rem;
}

.cf-panel {
  max-width: 660px;
  margin: 24px auto 0;
  padding: 14px 18px;
  border: 1px solid var(--border);
  background: rgba(249, 250, 251, 0.76);
  text-align: left;
}
.cf-panel__title {
  margin: 0 0 12px;
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}
.widget-placeholder {
  color: var(--fg-muted);
  font-size: 0.78rem;
  letter-spacing: 0.08em;
}

.cf-content,
.widget-shell {
  overflow-wrap: anywhere;
  color: var(--fg);
  font-size: 0.9rem;
  line-height: 1.8;
}
.cf-content :is(h1,h2,h3,p,ul,ol) { margin-top: 0; }
.cf-content a { color: var(--fg-strong); color: var(--accent-ink); }
.widget-shell {
  display: flex;
  align-items: center;
  justify-content: safe center;
  min-height: 82px;
  padding: 14px;
  overflow-x: auto;
  border: 1px dashed rgba(var(--accent-rgb), 0.38);
  background: rgba(255, 255, 255, 0.58);
}

.footer {
  margin-top: 26px;
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 0.64rem;
  font-weight: 600;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}
.footer a {
  color: var(--fg-strong);
  color: var(--accent-ink);
  text-decoration: none;
  border-bottom: 1px solid rgba(var(--accent-rgb), 0.32);
}

.idle-mark {
  position: absolute;
  right: clamp(18px, 4vw, 42px);
  bottom: 18px;
  z-index: 3;
  color: var(--accent);
  font-size: 2rem;
  line-height: 1;
  animation: idle 3s ease-in-out infinite;
}
@keyframes idle {
  0%, 82% { transform: translateY(10%); }
  92% { transform: translateY(0); }
  100% { transform: translateY(10%); }
}

@media (max-width: 800px) {
  body { font-size: 14px; }
  .container { width: min(100% - 22px, 940px); padding: 28px 0; }
  .card-body { padding: 34px 24px 30px; }
  .detail-row { grid-template-columns: 1fr; gap: 3px; }
  .gear-ring { opacity: 0.42; }
  .card-label { display: none; }
}

@media (max-width: 480px) {
  .cf-panel { padding: 12px 10px; }
  .widget-shell { padding: 10px 8px; }
}

html[data-lang="ja"] [data-i18n-en],
html[data-lang="en"] [data-i18n-ja] { display: none !important; }

@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.001ms !important;
    animation-delay: 0s !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.001ms !important;
  }
  .card-body::before { display: none; }
  .card-content,
  .icon-wrap { opacity: 1 !important; transform: none !important; }
}
'''

SCRIPT = r'''
<script>
(function () {
  var text = {
    ja: {
      widget: "Cloudflare の確認ウィジェットがここに表示されます",
      diagnostic: "Cloudflare の診断情報がここに表示されます",
      noRay: "Ray ID を取得できませんでした",
      copied: "Ray ID をコピーしました",
      copyFailed: "コピーに失敗しました"
    },
    en: {
      widget: "The Cloudflare verification widget appears here.",
      diagnostic: "Cloudflare diagnostic information appears here.",
      noRay: "Ray ID is unavailable.",
      copied: "Ray ID copied.",
      copyFailed: "Copy failed."
    }
  };

  function currentLang() {
    return document.documentElement.lang === "ja" ? "ja" : "en";
  }

  function strings() {
    return text[currentLang()] || text.en;
  }

  function isUnreplacedToken(value) {
    return /^::[A-Z][A-Z0-9_]*::$/.test(value.trim());
  }

  document.querySelectorAll(".widget-shell, .cf-content").forEach(function (element) {
    var value = element.textContent.trim();
    if (isUnreplacedToken(value)) {
      var isDiagnostic = element.classList.contains("cf-content");
      element.innerHTML = '<div class="widget-placeholder">' +
        '<span data-i18n-ja>' + (isDiagnostic ? text.ja.diagnostic : text.ja.widget) + '</span>' +
        '<span data-i18n-en>' + (isDiagnostic ? text.en.diagnostic : text.en.widget) + '</span>' +
        '</div>';
    }
  });

  function applyTokenFallbacks() {
    document.querySelectorAll("[data-token-value]").forEach(function (element) {
      var hasRawToken = element.textContent && isUnreplacedToken(element.textContent);
      if (hasRawToken || element.getAttribute("data-token-fallback") === "true") {
        element.textContent = element.getAttribute("data-fallback-" + currentLang()) || element.getAttribute("data-fallback-en") || "Unavailable";
        element.setAttribute("data-token-fallback", "true");
      }
    });
  }

  applyTokenFallbacks();
  window.addEventListener("error-page-language-change", applyTokenFallbacks);

  document.querySelectorAll("[data-reload]").forEach(function (button) {
    button.addEventListener("click", function () {
      window.location.reload();
    });
  });

  var rayElement = document.getElementById("ray-id");
  var copyButton = document.querySelector("[data-copy-ray]");
  var status = document.querySelector("[data-copy-status]");
  if (!rayElement || !copyButton) return;

  function writeStatus(message) {
    if (!status) return;
    status.textContent = message;
    window.setTimeout(function () {
      status.textContent = "";
    }, 2400);
  }

  function fallbackCopy(value) {
    var textarea = document.createElement("textarea");
    textarea.value = value;
    textarea.setAttribute("readonly", "");
    textarea.style.position = "fixed";
    textarea.style.opacity = "0";
    document.body.appendChild(textarea);
    textarea.select();
    var succeeded = false;
    try {
      succeeded = document.execCommand("copy");
    } catch (error) {
      succeeded = false;
    }
    textarea.remove();
    return succeeded;
  }

  copyButton.addEventListener("click", function () {
    var localized = strings();
    var rayId = rayElement.textContent.trim();
    if (!rayId || rayElement.getAttribute("data-token-fallback") === "true") {
      writeStatus(localized.noRay);
      return;
    }
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(rayId).then(
        function () { writeStatus(localized.copied); },
        function () { writeStatus(fallbackCopy(rayId) ? localized.copied : localized.copyFailed); }
      );
    } else {
      writeStatus(fallbackCopy(rayId) ? localized.copied : localized.copyFailed);
    }
  });
})();
</script>
'''



PAGE = Template(r'''<!doctype html>
<html lang="ja" data-lang="ja" data-title-ja="$title_ja" data-title-en="$title_en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="robots" content="noindex, nofollow" />
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cpath fill='%23f57aa5' d='M32 6 58 32 32 58 6 32z'/%3E%3C/svg%3E" />
    <title>$title_ja</title>
    <script>
      (function () {
        var storageKey = "cf-custom-error-lang";
        var root = document.documentElement;

        function browserLanguage() {
          return (navigator.language || "en").toLowerCase().slice(0, 2) === "ja" ? "ja" : "en";
        }

        function storedLanguage() {
          try {
            var value = window.localStorage.getItem(storageKey);
            return value === "ja" || value === "en" ? value : null;
          } catch (error) {
            return null;
          }
        }

        function applyLanguage(lang, persist) {
          root.lang = lang;
          root.setAttribute("data-lang", lang);
          var title = root.getAttribute("data-title-" + lang);
          if (title) document.title = title;
          document.querySelectorAll("[data-lang-choice]").forEach(function (button) {
            button.setAttribute("aria-pressed", button.getAttribute("data-lang-choice") === lang ? "true" : "false");
          });
          if (persist) {
            try {
              window.localStorage.setItem(storageKey, lang);
            } catch (error) {}
          }
          window.dispatchEvent(new CustomEvent("error-page-language-change", { detail: { lang: lang } }));
        }

        window.setErrorPageLanguage = function (lang, persist) {
          if (lang !== "ja" && lang !== "en") return;
          applyLanguage(lang, persist !== false);
        };

        document.addEventListener("click", function (event) {
          var target = event.target;
          var button = target && target.closest ? target.closest("[data-lang-choice]") : null;
          if (!button) return;
          window.setErrorPageLanguage(button.getAttribute("data-lang-choice"), true);
        });
        document.addEventListener("DOMContentLoaded", function () {
          applyLanguage(root.lang === "ja" ? "ja" : "en", false);
        });

        applyLanguage(storedLanguage() || browserLanguage(), false);
      })();
    </script>
    <style>$css</style>
  </head>
  <body>
    <a class="skip-link" href="#main"><span data-i18n-ja>メインコンテンツへスキップ</span><span data-i18n-en>Skip to main content</span></a>
    <div class="ambient" aria-hidden="true">
      <div class="gear-ring"></div>
      <div class="gear-ring gear-ring--small"></div>
      <span class="particle" style="--x: 7%; --s: 8px; --dur: 8s; --delay: -2.2s; --c: #c2617e"></span>
      <span class="particle" style="--x: 18%; --s: 6px; --dur: 11s; --delay: -7s; --c: #a8cbc6"></span>
      <span class="particle" style="--x: 36%; --s: 10px; --dur: 7s; --delay: -1.4s; --c: #e5b8bd"></span>
      <span class="particle" style="--x: 57%; --s: 7px; --dur: 10s; --delay: -4.4s; --c: #817487"></span>
      <span class="particle" style="--x: 74%; --s: 9px; --dur: 6s; --delay: -3s; --c: var(--accent)"></span>
      <span class="particle" style="--x: 91%; --s: 6px; --dur: 9s; --delay: -5.2s; --c: #a8cbc6"></span>
    </div>

    <main id="main" class="container">
      <section class="error-card" aria-labelledby="page-title">
        <span class="card-label" aria-hidden="true">$vertical_label</span>
        <div class="card-stack card-stack--back" aria-hidden="true"></div>
        <div class="card-stack card-stack--mid" aria-hidden="true"></div>
        <div class="card-frame" aria-hidden="true"></div>
        <span class="card-dot card-dot--tr" aria-hidden="true"></span>
        <span class="card-dot card-dot--bl" aria-hidden="true"></span>
        <div class="card-body">
          <div class="language-switcher" role="group" aria-label="Language / 言語">
            <button type="button" data-lang-choice="ja" aria-pressed="false">JA</button>
            <button type="button" data-lang-choice="en" aria-pressed="false">EN</button>
          </div>
          <div class="card-content">
            <p class="status-line"><span class="status-code">$status_code</span> $status_label</p>
            <div class="icon-wrap" aria-hidden="true">$icon</div>
            <h1 id="page-title">$heading</h1>
            <p class="lead">$lead</p>
            $notice
            $slot
            $details
            $actions
            <footer class="footer">Cloudflare custom error page / <a href="https://misskey.vip">misskey.vip</a></footer>
          </div>
          <span class="idle-mark" aria-hidden="true">＊</span>
        </div>
      </section>
    </main>
    $script
  </body>
</html>
''')

ICONS = {
    "alert": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 2.8 19h18.4L12 3Z"/><path d="M12 9v4"/><path d="M12 17h.01"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 5 6v5c0 4.5 2.8 8.1 7 10 4.2-1.9 7-5.5 7-10V6l-7-3Z"/><path d="m9 12 2 2 4-4"/></svg>',
    "globe": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.2 2.4 3.4 5.4 3.4 9s-1.2 6.6-3.4 9c-2.2-2.4-3.4-5.4-3.4-9S9.8 5.4 12 3Z"/></svg>',
    "gauge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14a8 8 0 1 1 16 0"/><path d="M12 14l4-5"/><path d="M4 14h16v6H4z"/></svg>',
    "server": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="6" rx="1"/><rect x="4" y="14" width="16" height="6" rx="1"/><path d="M8 7h.01M8 17h.01"/></svg>',
    "wrench": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4.5 4.5 0 0 0-6 6L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 6-6L14 13l-3-3 3.7-3.7Z"/></svg>',
    "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M12 2v5"/><path d="M12 17v5"/><path d="M2 12h5"/><path d="M17 12h5"/><path d="m5 5 3.5 3.5"/><path d="m15.5 15.5L19 19"/><path d="m19 5-3.5 3.5"/><path d="m8.5 15.5L5 19"/></svg>',
}


def rgb(hex_color):
    h = hex_color.lstrip('#')
    return f"{int(h[0:2], 16)}, {int(h[2:4], 16)}, {int(h[4:6], 16)}"


def T(ja, en):
    if ja == en:
        return ja
    return f'<span data-i18n-ja>{ja}</span><span data-i18n-en>{en}</span>'


def details(rows):
    body = ''.join(
        f'''        <div class="detail-row">
          <dt>{label}</dt>
          <dd{id_attr} data-token-value data-fallback-ja="{fallback_ja}" data-fallback-en="{fallback_en}">{token}</dd>
        </div>\n'''
        for label, token, fallback_ja, fallback_en, id_attr in rows
    )
    return f'''        <dl class="details">
{body}        </dl>'''


def ray_row():
    return ("Ray ID", "::RAY_ID::", "未取得", "Unavailable", ' id="ray-id"')


def actions(copy=True, home=True, reload=False, support=False):
    buttons = []
    if reload:
        buttons.append('<button class="button" type="button" data-reload>' + T('再読み込み', 'Reload') + '</button>')
    if support:
        buttons.append('<a class="button" href="mailto:support@misskey.vip">' + T('サポートに連絡', 'Contact support') + '</a>')
    if copy:
        buttons.append('<button class="button" type="button" data-copy-ray>' + T('Ray IDをコピー', 'Copy Ray ID') + '</button>')
    if home:
        buttons.append('<a class="button" href="/">' + T('トップへ戻る', 'Back to home') + '</a>')
    return '        <div class="actions">' + ''.join(buttons) + '</div>\n        <p class="copy-status" data-copy-status aria-live="polite"></p>' if buttons else ''


AUTO_RELOAD_SCRIPT = r"""
<script>
(function () {
  var timer = window.setTimeout(function () {
    window.location.reload();
  }, 30000);
  function cancelAutoReload() {
    window.clearTimeout(timer);
  }
  document.addEventListener("click", cancelAutoReload, { once: true });
  document.addEventListener("keydown", cancelAutoReload, { once: true });
})();
</script>
"""


def make_css(accent):
    return CSS.replace('__ACCENT__', accent).replace('__ACCENT_RGB__', rgb(accent))


def write_page(filename, *, title_ja, title_en, vertical_label, status_code, status_label, heading, lead, notice='', slot='', detail_html='', action_html='', icon='alert', accent='#c2617e', include_script=True, extra_script=''):
    html = PAGE.substitute(
        title_ja=title_ja,
        title_en=title_en,
        css=make_css(accent),
        vertical_label=vertical_label,
        status_code=status_code,
        status_label=status_label,
        heading=heading,
        lead=lead,
        notice=f'<p class="notice">{notice}</p>' if notice else '',
        slot=slot,
        details=detail_html,
        actions=action_html,
        icon=ICONS[icon],
        script=(SCRIPT if include_script else '') + extra_script,
    )
    (ROOT / filename).write_text(html, encoding='utf-8')


ip_geo_ray = [
    (T("IPアドレス", "IP address"), "::CLIENT_IP::", "非公開", "Private", ""),
    (T("地域", "Location"), "::GEO::", "非公開", "Private", ""),
    ray_row(),
]

write_page(
    'example.html',
    title_ja='サンプルページ | misskey.vip',
    title_en='Sample page | misskey.vip',
    vertical_label='TEMPLATE / CUSTOM ERROR',
    status_code='TEMPLATE',
    status_label='Custom error base',
    heading=T('状況をやさしく伝える', 'A clearer status page'),
    lead=T('これは共通デザインのサンプルページです。エラーの種類に応じて、説明文・診断情報・Cloudflareウィジェットをこの枠組みに配置します。', 'This is a sample of the shared design. Explanations, diagnostic details, and the Cloudflare widget are placed in this frame according to the error type.'),
    notice=T('印刷物のような面取りとトンボ、控えめな環境モーションを共通言語にしています。', 'The shared visual language uses print-like clipped corners, crop marks, and subtle ambient motion.'),
    detail_html=details(ip_geo_ray),
    action_html=actions(),
    icon='spark',
    accent='#f57aa5',
)

write_page(
    '1xxx-class-errors.html',
    title_ja='リクエストを完了できません - 1XXX Status',
    title_en='Unable to complete the request - 1XXX Status',
    vertical_label='1000 CLASS / NETWORK ERROR',
    status_code='1XXX',
    status_label='Cloudflare network error',
    heading=T('リクエストを<br />完了できません', 'Unable to complete<br />your request'),
    lead=T('Cloudflareのネットワーク内で、ドメイン設定・セキュリティ設定・オリジン接続に関する問題が発生しました。時間をおいて再度お試しください。', 'A problem occurred in the Cloudflare network related to domain configuration, security settings, or the origin connection. Please try again later.'),
    notice=T('この状態が続く場合は、Ray IDを添えてサイト運営者へお問い合わせください。', 'If this continues, contact the site operator and include the Ray ID.'),
    slot='''        <section class="cf-panel" aria-labelledby="cf-detail-title">
          <h2 id="cf-detail-title" class="cf-panel__title"><span data-i18n-ja>Cloudflare 診断情報</span><span data-i18n-en>Cloudflare diagnostic</span></h2>
          <div class="cf-content">::CLOUDFLARE_ERROR_1000S_BOX::</div>
        </section>''',
    detail_html=details([(T("IPアドレス", "IP address"), "::CLIENT_IP::", "非公開", "Private", ""), ray_row()]),
    action_html=actions(support=True),
    icon='server',
    accent='#c2617e',
)

write_page(
    '5xx-class_errors.html',
    title_ja='サーバーエラー - 5XX エラー',
    title_en='Server error - 5XX error',
    vertical_label='500 CLASS / ORIGIN ERROR',
    status_code='5XX',
    status_label='Origin server error',
    heading=T('サーバーで問題が<br />発生しました', 'The server<br />encountered a problem'),
    lead=T('オリジンサーバーがリクエストを処理できませんでした。一時的な負荷やメンテナンスの可能性があります。少し時間をおいてから再読み込みしてください。', 'The origin server could not process the request. This may be temporary load or maintenance. Please wait a moment and reload.'),
    notice=T('繰り返し発生する場合は、発生時刻とRay IDを添えてご連絡ください。', 'If it happens repeatedly, contact us with the time of the error and the Ray ID.'),
    slot='''        <section class="cf-panel" aria-labelledby="cf-detail-title">
          <h2 id="cf-detail-title" class="cf-panel__title"><span data-i18n-ja>Cloudflare 診断情報</span><span data-i18n-en>Cloudflare diagnostic</span></h2>
          <div class="cf-content">::CLOUDFLARE_ERROR_500S_BOX::</div>
        </section>''',
    detail_html=details([(T("IPアドレス", "IP address"), "::CLIENT_IP::", "非公開", "Private", ""), ray_row()]),
    action_html=actions(reload=True),
    icon='wrench',
    accent='#817487',
    extra_script=AUTO_RELOAD_SCRIPT,
)

write_page(
    '429-rate-limit.html',
    title_ja='レート制限 - 429 Too Many Requests',
    title_en='Rate limited - 429 Too Many Requests',
    vertical_label='429 / RATE LIMIT',
    status_code='429',
    status_label='Too many requests',
    heading=T('少し落ち着いてください', 'Please slow down'),
    lead=T('短時間に多くのリクエストが送信されたため、アクセスを一時的に制限しています。しばらく待ってから、もう一度お試しください。', 'Too many requests were sent in a short period, so access is temporarily limited. Please wait and try again.'),
    notice=T('自動更新や連続した再読み込みは行わず、数十秒〜数分待つと解除されることがあります。', 'Avoid automatic refresh or repeated reloading. The limit may clear after a few seconds to a few minutes.'),
    detail_html=details(ip_geo_ray),
    action_html=actions(),
    icon='gauge',
    accent='#c9794a',
)

write_page(
    'waf-blocked.html',
    title_ja='アクセスがブロックされました',
    title_en='Access blocked',
    vertical_label='403 / WAF BLOCK',
    status_code='403',
    status_label='WAF block',
    heading=T('リクエストが<br />ブロックされました', 'This request<br />was blocked'),
    lead=T('セキュリティルールにより、このリクエストはブロックされました。通常の操作でもまれに発生することがあります。', 'This request was blocked by a security rule. It can occasionally happen during normal use.'),
    notice=T('ブロックされる操作を繰り返さず、必要な場合はRay IDを添えてサイト運営者へお問い合わせください。', 'Do not repeat the blocked action. If needed, contact the site operator and include the Ray ID.'),
    detail_html=details([(T("IPアドレス", "IP address"), "::CLIENT_IP::", "非公開", "Private", ""), ray_row()]),
    action_html=actions(),
    icon='shield',
    accent='#c45c66',
)

write_page(
    'country-blocked.html',
    title_ja='アクセスが制限されています - 国・地域ブロック',
    title_en='Access restricted - IP or country block',
    vertical_label='403 / REGION BLOCK',
    status_code='403',
    status_label='IP or country block',
    heading=T('この地域からは<br />アクセスできません', 'Access is unavailable<br />from this region'),
    lead=T('アクセス元のIPアドレスまたは地域に基づくルールにより、このサイトへの接続が制限されています。', 'Access to this site is restricted by rules based on the source IP address or region.'),
    notice=T('VPNやモバイル回線など、別の接続経路では表示できる場合があります。', 'The site may be accessible from another connection route, such as a VPN or mobile network.'),
    detail_html=details([
        (T("IPアドレス", "IP address"), "::CLIENT_IP::", "非公開", "Private", ""),
        (T("地域", "Location"), "::GEO::", "非公開", "Private", ""),
        ray_row(),
    ]),
    action_html=actions(),
    icon='globe',
    accent='#817487',
)

challenge_slot = '''        <section class="cf-panel" aria-labelledby="cf-challenge-title">
          <h2 id="cf-challenge-title" class="cf-panel__title"><span data-i18n-ja>セキュリティチェック</span><span data-i18n-en>Security check</span></h2>
          <div class="widget-shell">::CF_WIDGET_BOX::</div>
        </section>'''

write_page(
    'challenge.html',
    title_ja='接続の安全性を確認しています...',
    title_en='Checking the security of your connection...',
    vertical_label='CHALLENGE / SECURITY CHECK',
    status_code='CHECK',
    status_label='Managed challenge',
    heading=T('接続を確認しています', 'Checking your connection'),
    lead=T('安全な接続であることを確認しています。チェックは自動で進み、通常は数秒で完了します。このページを閉じずにお待ちください。', 'We are verifying that your connection is secure. The check runs automatically and usually completes in a few seconds. Please keep this page open.'),
    slot=challenge_slot,
    detail_html=details([ray_row()]),
    action_html=actions(copy=True, home=False),
    icon='shield',
    accent='#49a9a4',
)

write_page(
    'under_attack_mode.html',
    title_ja='セキュリティチェックを実行中 - Under Attack Mode',
    title_en='Security check in progress - Under Attack Mode',
    vertical_label='UNDER ATTACK MODE / INTERSTITIAL',
    status_code='IUAM',
    status_label='Security interstitial',
    heading=T('セキュリティチェックを<br />実行中', 'Security check<br />in progress'),
    lead=T('サイトが保護モードで動作しています。訪問者が正しく接続しているかを確認するため、簡単なチェックを行っています。', 'This site is running in protection mode. A short check confirms that your connection is legitimate.'),
    notice=T('確認が完了すると、自動的にサイトへ接続されます。', 'When verification completes, you will be connected to the site automatically.'),
    slot=challenge_slot,
    detail_html=details([ray_row()]),
    action_html=actions(copy=True, home=False),
    icon='shield',
    accent='#49a9a4',
)


MAINTENANCE_EXTRA_CSS = r'''
.maintenance-panel {
  max-width: 640px;
  margin: 26px auto 0;
  padding: 18px;
  border: 1px solid var(--border);
  background: rgba(249, 250, 251, 0.76);
  text-align: center;
}
.maintenance-period {
  margin: 0 0 18px;
  color: var(--fg);
  font-size: 0.86rem;
}
.maintenance-period strong {
  display: block;
  margin-bottom: 4px;
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 0.66rem;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}
.countdown-title {
  margin: 0 0 10px;
  color: var(--fg-muted);
  font-family: var(--font-display);
  font-size: 0.68rem;
  font-weight: 700;
  letter-spacing: 0.2em;
  text-transform: uppercase;
}
.countdown {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 8px;
}
.timer-box {
  padding: 12px 8px 10px;
  border: 1px solid rgba(var(--accent-rgb), 0.24);
  clip-path: var(--notch);
  background: rgba(255, 255, 255, 0.62);
}
.timer-box span {
  display: block;
  color: var(--fg-strong);
  font-family: var(--font-display);
  font-size: clamp(1.45rem, 5vw, 2rem);
  font-weight: 700;
  line-height: 1;
  font-variant-numeric: tabular-nums;
}
.timer-box .label {
  margin-top: 7px;
  color: var(--fg-muted);
  font-size: 0.58rem;
  font-weight: 700;
  letter-spacing: 0.18em;
  text-transform: uppercase;
}
.resume-message {
  margin: 0;
  color: var(--fg-strong);
  color: var(--accent-ink);
  font-weight: 600;
}
@media (max-width: 520px) {
  .countdown { gap: 5px; }
  .timer-box { padding: 10px 4px 8px; }
}
'''

MAINTENANCE_JS = r'''// ==================================================================
// 設定
// ==================================================================
const config = {
  // メンテナンス期間（日本時間）
  maintenance: {
    startTime: '2025-09-09T22:45:00', // 開始時刻
    endTime: '2025-09-09T22:55:00', // 終了時刻
  },
  // ページ自動更新（秒）。0に設定すると自動更新を無効化
  autoRefreshSeconds: 300,
  serviceName: 'misskey.vip',
};

// ==================================================================
// Cloudflare Snippet エントリーポイント
// ==================================================================
export default {
  async fetch() {
    const maintenancePage = generateMaintenanceHTML(config);
    return new Response(maintenancePage, {
      status: 503,
      headers: {
        'Content-Type': 'text/html; charset=utf-8',
        'Retry-After': '3600',
      },
    });
  },
};

// ==================================================================
// メンテナンスページのHTMLを生成
// ==================================================================
function generateMaintenanceHTML(config) {
  const { maintenance, autoRefreshSeconds, serviceName } = config;
  const startTimeISO = `${maintenance.startTime}+09:00`;
  const endTimeISO = `${maintenance.endTime}+09:00`;
  const autoRefreshTag = autoRefreshSeconds > 0
    ? `<meta http-equiv="refresh" content="${autoRefreshSeconds}">`
    : '';

  return `<!doctype html>
<html lang="ja" data-lang="ja" data-title-ja="メンテナンス中 | ${serviceName}" data-title-en="Maintenance in progress | ${serviceName}">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <meta name="robots" content="noindex, nofollow">
    <link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Cpath fill='%23f57aa5' d='M32 6 58 32 32 58 6 32z'/%3E%3C/svg%3E">
    <title>メンテナンス中 | ${serviceName}</title>
    <script>
      (function () {
        var storageKey = "cf-custom-error-lang";
        var root = document.documentElement;

        function browserLanguage() {
          return (navigator.language || "en").toLowerCase().slice(0, 2) === "ja" ? "ja" : "en";
        }

        function storedLanguage() {
          try {
            var value = window.localStorage.getItem(storageKey);
            return value === "ja" || value === "en" ? value : null;
          } catch (error) {
            return null;
          }
        }

        function applyLanguage(lang, persist) {
          root.lang = lang;
          root.setAttribute("data-lang", lang);
          var title = root.getAttribute("data-title-" + lang);
          if (title) document.title = title;
          document.querySelectorAll("[data-lang-choice]").forEach(function (button) {
            button.setAttribute("aria-pressed", button.getAttribute("data-lang-choice") === lang ? "true" : "false");
          });
          if (persist) {
            try {
              window.localStorage.setItem(storageKey, lang);
            } catch (error) {}
          }
          window.dispatchEvent(new CustomEvent("error-page-language-change", { detail: { lang: lang } }));
        }

        window.setErrorPageLanguage = function (lang, persist) {
          if (lang !== "ja" && lang !== "en") return;
          applyLanguage(lang, persist !== false);
        };

        document.addEventListener("click", function (event) {
          var target = event.target;
          var button = target && target.closest ? target.closest("[data-lang-choice]") : null;
          if (!button) return;
          window.setErrorPageLanguage(button.getAttribute("data-lang-choice"), true);
        });
        document.addEventListener("DOMContentLoaded", function () {
          applyLanguage(root.lang === "ja" ? "ja" : "en", false);
        });

        applyLanguage(storedLanguage() || browserLanguage(), false);
      })();
    </script>
    ${autoRefreshTag}
    <style>__CSS__</style>
  </head>
  <body>
    <a class="skip-link" href="#main"><span data-i18n-ja>メインコンテンツへスキップ</span><span data-i18n-en>Skip to main content</span></a>
    <div class="ambient" aria-hidden="true">
      <div class="gear-ring"></div>
      <div class="gear-ring gear-ring--small"></div>
      <span class="particle" style="--x: 7%; --s: 8px; --dur: 8s; --delay: -2.2s; --c: #c2617e"></span>
      <span class="particle" style="--x: 18%; --s: 6px; --dur: 11s; --delay: -7s; --c: #a8cbc6"></span>
      <span class="particle" style="--x: 36%; --s: 10px; --dur: 7s; --delay: -1.4s; --c: #e5b8bd"></span>
      <span class="particle" style="--x: 57%; --s: 7px; --dur: 10s; --delay: -4.4s; --c: #817487"></span>
      <span class="particle" style="--x: 74%; --s: 9px; --dur: 6s; --delay: -3s; --c: #c9794a"></span>
      <span class="particle" style="--x: 91%; --s: 6px; --dur: 9s; --delay: -5.2s; --c: #a8cbc6"></span>
    </div>

    <main id="main" class="container">
      <section class="error-card" aria-labelledby="page-title">
        <span class="card-label" aria-hidden="true">MAINTENANCE / 503</span>
        <div class="card-stack card-stack--back" aria-hidden="true"></div>
        <div class="card-stack card-stack--mid" aria-hidden="true"></div>
        <div class="card-frame" aria-hidden="true"></div>
        <span class="card-dot card-dot--tr" aria-hidden="true"></span>
        <span class="card-dot card-dot--bl" aria-hidden="true"></span>
        <div class="card-body">
          <div class="language-switcher" role="group" aria-label="Language / 言語">
            <button type="button" data-lang-choice="ja" aria-pressed="false">JA</button>
            <button type="button" data-lang-choice="en" aria-pressed="false">EN</button>
          </div>
          <div class="card-content">
            <p class="status-line"><span class="status-code">503</span> Scheduled maintenance</p>
            <div class="icon-wrap" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round"><path d="M14.7 6.3a4.5 4.5 0 0 0-6 6L3 18l3 3 5.7-5.7a4.5 4.5 0 0 0 6-6L14 13l-3-3 3.7-3.7Z"/></svg></div>
            <h1 id="page-title"><span data-i18n-ja>メンテナンス中です</span><span data-i18n-en>Maintenance in progress</span></h1>
            <p class="lead"><span data-i18n-ja>${serviceName} をより良くするための更新作業を行っています。ご不便をおかけしますが、完了まで今しばらくお待ちください。</span><span data-i18n-en>${serviceName} is undergoing maintenance to improve the service. Thank you for your patience while this work is completed.</span></p>
            <section class="maintenance-panel" aria-label="メンテナンス予定">
              <p class="maintenance-period"><strong><span data-i18n-ja>メンテナンス期間</span><span data-i18n-en>Maintenance window</span></strong><span id="start-time"></span> <span data-i18n-ja>〜</span><span data-i18n-en>to</span> <span id="end-time"></span></p>
              <div id="countdown-container">
                <h2 class="countdown-title"><span data-i18n-ja>サービス再開まで</span><span data-i18n-en>Service resumes in</span></h2>
                <div class="countdown" id="countdown">
                  <div class="timer-box"><span id="days">00</span><span class="label"><span data-i18n-ja>日</span><span data-i18n-en>Days</span></span></div>
                  <div class="timer-box"><span id="hours">00</span><span class="label"><span data-i18n-ja>時間</span><span data-i18n-en>Hours</span></span></div>
                  <div class="timer-box"><span id="minutes">00</span><span class="label"><span data-i18n-ja>分</span><span data-i18n-en>Mins</span></span></div>
                  <div class="timer-box"><span id="seconds">00</span><span class="label"><span data-i18n-ja>秒</span><span data-i18n-en>Secs</span></span></div>
                </div>
              </div>
            </section>
            <footer class="footer">&copy; ${new Date().getFullYear()} ${serviceName}</footer>
          </div>
          <span class="idle-mark" aria-hidden="true">＊</span>
        </div>
      </section>
    </main>

    <script>
      (function () {
        var startTimeISO = '${startTimeISO}';
        var endTimeISO = '${endTimeISO}';
        function currentLang() {
          return document.documentElement.lang === 'ja' ? 'ja' : 'en';
        }

        var formatter;
        function createFormatter() {
          formatter = new Intl.DateTimeFormat(currentLang() === 'ja' ? 'ja-JP' : 'en-US', {
            timeZone: 'Asia/Tokyo',
            year: 'numeric',
            month: '2-digit',
            day: '2-digit',
            hour: '2-digit',
            minute: '2-digit',
            hour12: false,
            timeZoneName: 'short',
          });
        }

        function isValidDate(isoString) {
          return !Number.isNaN(new Date(isoString).getTime());
        }

        function formatDateTime(isoString) {
          if (!isValidDate(isoString)) {
            return currentLang() === 'ja' ? '未設定' : 'Unavailable';
          }
          return formatter.format(new Date(isoString));
        }

        function renderDates() {
          document.getElementById('start-time').textContent = formatDateTime(startTimeISO);
          document.getElementById('end-time').textContent = formatDateTime(endTimeISO);
        }

        createFormatter();
        renderDates();
        window.addEventListener('error-page-language-change', function () {
          createFormatter();
          renderDates();
        });

        var countDownDate = new Date(endTimeISO).getTime();
        var countdownContainer = document.getElementById('countdown-container');
        if (Number.isNaN(countDownDate)) {
          countdownContainer.style.display = 'none';
          return;
        }

        function setValue(id, value) {
          document.getElementById(id).textContent = String(value).padStart(2, '0');
        }

        function updateCountdown() {
          var distance = countDownDate - Date.now();
          if (distance < 0) {
            window.clearInterval(timer);
            countdownContainer.innerHTML = '<p class="resume-message"><span data-i18n-ja>サービスを再開しました。ページを再読み込みしてください。</span><span data-i18n-en>Service has resumed. Please reload this page.</span></p>';
            return;
          }
          setValue('days', Math.floor(distance / 86400000));
          setValue('hours', Math.floor((distance % 86400000) / 3600000));
          setValue('minutes', Math.floor((distance % 3600000) / 60000));
          setValue('seconds', Math.floor((distance % 60000) / 1000));
        }

        var timer;
        updateCountdown();
        if (countDownDate - Date.now() >= 0) {
          timer = window.setInterval(updateCountdown, 1000);
        }
      })();
    </script>
  </body>
</html>`;
}
'''

maintenance_css = make_css('#c9794a') + MAINTENANCE_EXTRA_CSS
(ROOT / 'maintenance-snippet.js').write_text(
    MAINTENANCE_JS.replace('__CSS__', maintenance_css),
    encoding='utf-8',
)

print('generated')
