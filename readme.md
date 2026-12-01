# cloudflare-custompages

Cloudflare Custom Errors 用のカスタムエラーページ集です。すべて外部アセットに依存しない単体 HTML で、Cloudflare がアセット化するときの 1.5 MB 制限を大きく下回るサイズに抑えています。

## Pages

| File                     | Cloudflare page type                                                    |
| ------------------------ | ----------------------------------------------------------------------- |
| `example.html`           | 共通デザインのサンプル                                                  |
| `1xxx-class-errors.html` | 1000 class errors (`::CLOUDFLARE_ERROR_1000S_BOX::`)                    |
| `5xx-class_errors.html`  | 500 class errors (`::CLOUDFLARE_ERROR_500S_BOX::`)                      |
| `429-rate-limit.html`    | Rate limiting block                                                     |
| `challenge.html`         | Managed / interactive / non-interactive challenge (`::CF_WIDGET_BOX::`) |
| `country-blocked.html`   | IP/Country block                                                        |
| `under_attack_mode.html` | Under Attack mode interstitial (`::CF_WIDGET_BOX::`)                    |
| `waf-blocked.html`       | WAF block                                                               |
| `maintenance-snippet.js` | Cloudflare Snippet 用の 503 メンテナンスページ                          |

## Usage

<img width="1670" height="1029" alt="Cloudflare custom errors configuration" src="https://github.com/user-attachments/assets/2536d733-80d0-4b45-8192-31a2ab58bbcc" />

- Challenge page を新規に作る場合は `::CF_WIDGET_BOX::` を body 内に 1 回だけ置く必要があります。
- 1000/500 class error pages では、それぞれ対応する Cloudflare error box token が必要です。
- `::CLIENT_IP::` / `::RAY_ID::` / `::GEO::` は Cloudflare が実値へ置き換えます。ローカル preview では fallback 表示になります。
- ページ本文は `navigator.language` を参照して日本語 / 英語を自動表示します。右上の `JA` / `EN` ボタンで手動切替もでき、選択は `localStorage` に保持されます。カスタム文言は日本語と英語のみのため、Cloudflare Challenges のウィジェットとは表示言語が一致しない場合があります。
- Error Pages は `500` / `501` / `503` / `505` には適用されません。これらの status code をカスタマイズする場合は Custom Error Rules を使います。

## Develop

HTML と `maintenance-snippet.js` は `generate_pages.py` から生成します。

```sh
python3 generate_pages.py
npx prettier --write *.html maintenance-snippet.js
```

## Reference

- <https://developers.cloudflare.com/rules/custom-errors/>
- <https://developers.cloudflare.com/rules/custom-errors/reference/error-tokens/>
- <https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/additional-configuration/>
