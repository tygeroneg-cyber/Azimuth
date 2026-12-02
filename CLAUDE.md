# Azimuth

Daily world and markets briefing in English and Romanian, published with GitHub Pages at https://tygeroneg-cyber.github.io/Azimuth/ and installed on phones as an app (APK made with PWABuilder, or "Add to Home Screen" on iPhone).

Developed by Sergiu-Pompei Pavel and Dragoș Petrișor Verzia. First edition: 12 November 2026.

## Layout

- `src/template.html` is the source of the whole app: HTML, CSS and JavaScript in one file. **Edit this file, not `index.html`.**
- `src/flags.json` holds the country flag images that are inserted in place of `__FLAGS__`.
- `scripts/build.py` builds `index.html` from the template, adds the install tags and the OneSignal push setup, and checks the script with `node --check`. Run it from the repository root: `python3 scripts/build.py`.
- `index.html` is the built file. It is generated; never edit it by hand.
- `data/` holds the editions: `days.js` (list of editions with date, impact, headlines and the Fear & Greed readings) plus `YYYY-MM-DD.js` (Romanian) and `YYYY-MM-DD.en.js` (English) for each day. Only the last 7 days are kept.
- `manifest.json`, `icons/` and `sw.js` make the page installable and let it work offline. `sw.js` also loads the OneSignal service worker.
- `.github/workflows/notify.yml` sends a push notification through OneSignal. It needs the `ONESIGNAL_API_KEY` repository secret.

## Who changes what

The daily editions are written by a scheduled Claude run every morning at 08:45 Romania time, in the Claude conversation that manages the project. It writes `data/`, publishes the same files to the claude.ai copy of the app, deletes days older than 7 days and pushes here with a commit message starting with `Edition`.

When working on the app from Claude Code:

- Change only `src/`, `scripts/`, `manifest.json`, `icons/`, `sw.js` and `.github/`. Leave `data/` to the daily run.
- After editing the template, run `python3 scripts/build.py` and commit both `src/template.html` and `index.html`.
- **Commit messages that start with `Edition` or `Test notification` send a push notification to every subscriber.** Do not use those prefixes for code changes.
- The claude.ai copy of the app is not built from this repository. Changes made here only reach it when they are also published there from the Claude conversation.

## Rules for the app

- Two languages, English (default) and Romanian. Every visible text goes through the `I18N` tables in the template, with a key in both languages.
- No emoji anywhere in the interface or the content.
- Themes: Auto (follows the phone), Light and Dark, chosen in the side menu. The theme is set before first paint by the small script in `<head>`; keep the `only light` / `only dark` color-scheme switch, which stops browsers from forcing their own dark mode and washing out the colors.
- Test on narrow phones (320 to 430 px wide) and on desktop. Nothing may overflow the screen horizontally.
- Logo: a faceted compass needle (north half blue #6FB1FF/#2F6FEB, south half #F4F5F8/#B9BCC7) over a globe with meridian and parallels, on a navy tile (gradient #1E2A4A to #0A0F1F) with a graduated bezel. The same drawing is used in the header (`#brandBtn`, needle spins on tap), in the credits (`.cr-logo`) and in `icons/` (maskable icons keep the drawing at 78% inside the safe zone). Changing the APK icon needs a new PWABuilder package.
- Stories 1 to 5 are full cards; stories 6 to 15 are compact rows in one panel ("More stories") that open on tap.
- Source names in parentheses at the end of sentences are hidden at render time by `stripAttr()`; sources are listed under each story. New editions should not write them in the text at all.
- Stories that continue an earlier subject carry `followup: true` and `update` (one sentence on what changed since yesterday), shown as an "Update" tag and a "Since yesterday" box.
- `romania` (3 to 5 `{k, v}` items) is shown as the "What it means for Romania" card after the summary.
- `tech` (5 items) is shown as "Tech Corner" / "Colțul Tehnologic" after the story list, as compact rows that open on tap (same toggle as stories 6 to 15), with a jump chip and a menu entry. Each row gets an icon and colour from its `topic` (`tcKind()`: gaming, AI, phones, security, regulation, space, cars, internet/software, business, hardware/chips as fallback). Each item: `title`, `topic`, `company`, `region`, `essential`, `what`, `context`, `why`, `sources`, optional `followup`/`update`.
- If the newest edition is older than today (Romania time), a banner says so after 09:15 (or "on its way" between 08:45 and 09:15), with a "Check again" button. The app also reloads `days.js` when it comes back to the foreground after 5 minutes and opens a new edition automatically.
- The impact colors come from `impactColor()`; they are tuned separately for light and dark backgrounds to stay readable.
- Impact scores are computed, never typed by hand (since 2 December 2026). `scripts/impact.py` turns six factors per story (`score`: `r` reach 0-3, `g` gravity 0-5, `m` measured market effect 0-4, `n` novelty 0-2, `d` duration 0-2, `ro` direct effect on Romania 0-1) into the story score, and the day score starts from the strongest story with every other story above 4 pushing it towards 10 (not an average). Stories are ordered by score. The app shows the factors under each story ("Why this score"), a "How is today's score calculated?" box under the top 5, and the method in the legal page `#legal-score`.

## Privacy, security and legal

- No analytics, ads, trackers or cookies. Nothing is loaded from other companies when the app opens: the Inter font is served from `fonts/` (SIL OFL 1.1), flags are inline (country-flag-icons, MIT).
- OneSignal is loaded only after consent: the menu opens a consent sheet ("pushOv") the first time; agreeing sets `az-push-consent` = "1" and loads the SDK. Turning notifications off sets it to "0". Existing subscribers whose browser permission is already granted (and no flag) still load it, so they keep working.
- The browser permission is requested first, directly in the tap (iPhone and Samsung refuse it after an async load), then the SDK is loaded and subscribed. If the SDK does not answer within 20 seconds the next tap retries.
- `scripts/build.py` adds a Content-Security-Policy meta tag with sha256 hashes of every inline script. OneSignal needs `onesignal.com` and `*.onesignal.com` in script-src (it loads its app config as a script from api.onesignal.com). Do not add inline event handlers (`onclick=` etc.) or `eval`; a new inline `<script>` is hashed automatically at build time.
- All edition text goes through `esc()` and every link through `safeUrl()` (http/https only), with `rel="noopener noreferrer"`.
- Legal pages (Privacy, Terms, Cookies and storage, Sources and copyright, About AI content) live in `I18N.en.legalDocs` / `I18N.ro.legalDocs` (source copy in `scripts/legal_texts.js`), open from the menu or `#legal-<id>`. Keep both languages identical in meaning and update the "Last updated" date when they change. `CONTACT_EMAIL` in the template (tygeroneg@gmail.com) is the contact for GDPR requests and corrections; if emptied, the GitHub Issues page is shown instead.
- Every edition shows an "AI" note (EU AI Act transparency) linking to About AI content.
- GitHub Actions run with `permissions: contents: read` and a concurrency group. The OneSignal key exists only as the `ONESIGNAL_API_KEY` secret.
- The "Check again" button is limited to one check every 20 seconds; the background check runs at most every 5 minutes.
- A `#d-YYYY-MM-DD` address opens that day only for a fresh link in a browser tab; the installed app, a reload or a page restored by the phone always opens the newest edition.
- `scripts/build.py` stamps a build id into `const BUILD`. An open app compares it with the live `index.html` (4 seconds after start and on each background check, at most once a minute) and reloads itself once when a newer version is out.

## Data format (summary)

Each edition is `window.DM_DATA["YYYY-MM-DD"] = {...}` (Romanian) or `window.DM_DATA_EN[...]` (English) with: `date`, `updated`, `impact` (1 to 10, computed), `impactCalc` (`peak`, `spread`), `summary` (3 sentences), `stories` (15 items, sorted by score: `title`, `cat`, `region`, `overnight`, `impact` (computed), `score` (six factors), `countries`, `essential`, `what`, `context`, `why`, `sources`), `markets` (`rows`, `note`, `sources`), `effects` (market impact entries), `romania` (`[{k, v}]`), `tech` (5 tech stories), `watch`, `secondary`. Stories may also have `followup` (bool) and `update` (string). Both language files carry the same stories in the same order with the same scores.
