# Content gaps and open questions

Everything here is either a placeholder, an assumption made without being able to verify it directly, or a decision that needs your input. Nothing in this list should be treated as settled.


## Blocking — needs your input before launch

1. **App Store URL.** Still not set. The site no longer renders a `TODO` note about it: instead every call to action points at `/download/`, a real page that explains the listing isn't live and offers a mailto so someone can be told at launch. That page is the single placeholder in the whole site. **At launch:** find-and-replace `href="/download/"` with the App Store URL across the HTML files (14 occurrences, one per page footer plus two on the home page), add `"url": "<App Store URL>"` to the `SoftwareApplication` block in `index.html`, and either repoint `/download/` at the listing or delete it and drop it from `sitemap.xml` and `llms.txt`. `tools/check-site.py` will catch any link you miss.

2. **Pricing model — resolved, and the site now reflects it.** Confirmed by you: the free tier includes solid-fill redaction, automatic detection, custom terms, batch import, the Share Extension, and 10 lifetime exports; the one-time $6.99 purchase unlocks the **blur and pixelate styles** *and* removes the export limit. The previous version of this site said all three styles were free and only exports were limited, so this was corrected across `index.html`, `/faq/` (both prose and the `FAQPage` JSON-LD), `/how-it-works/`, `/alternatives/`, all three comparison tables, `/why-blurred-screenshots-can-be-unredacted/`, and the step-by-step guide. Every mention is framed the same way: **solid fill is the style to use for anything sensitive, and it is the free one** — the purchase buys the cosmetic styles and the export count, not safety. Still worth doing: fix `AppStore/metadata.md` in the app repo so it stops contradicting this.

3. **Author identity for schema.** Unchanged — `Timur Mustafin` is the `Person` in JSON-LD across every page. `/about/` additionally declares an `Organization` named RedactOffline with that person as `founder`. If you'd rather the publisher be a registered business name, that's a find-and-replace, but it's a deliberate choice rather than something to change silently.

4. **`sameAs` links — still empty, and now more visible.** `/about/` exists and argues that a named, accountable human is the point of a privacy tool, which is weaker without links to prove the human exists. Send GitHub / LinkedIn / X / personal-site URLs and they go into the `Person` block on `/about/` and into the page body. Omitted rather than guessed at.

5. **A short bio paragraph for `/about/`.** The page currently says only what can be verified from this repository and the app's behaviour: one person builds it, here's why it exists, here's what it deliberately doesn't do. Nothing about your background, location, or other work is stated, because none of it could be verified from here. One or two sentences from you would make the page considerably more convincing.

## Real gaps — assets that could not be produced from this session

6. **Logo — resolved.** You supplied the real lockup, so it's now the wordmark in the header of all 16 full pages and in the Open Graph image, replacing the CSS stand-in.

   It needed one conversion. The original is a 1040 × 610 palette PNG with an **opaque white background**, which would have been a bright rectangle on the dark colour scheme. `assets/img/logo.png` is that file re-encoded as 8-bit **greyscale + alpha**: alpha is derived from luminance, so the ink carries the mark, the ground is transparent, and the counters of "dact" are knocked *out* of the bar rather than painted white. That last part is what lets a single file serve both themes — the letters show whatever is behind them, and dark mode applies `filter: invert(1)`, which flips the colour channel while leaving alpha alone. It's also trimmed to the ink bounding box plus 4px (941 × 524), so header alignment doesn't depend on the source file's padding.

   If you ever replace it, re-run the same conversion rather than dropping the raw file in — an opaque version will look correct in light mode and broken in dark, which is easy to miss. Only the converted file is committed — keep your original master copy outside this repo.

7. **No real product screenshots.** The before/after on the home page is a hand-drawn SVG of a synthetic payment confirmation — accurate about what the app does, but not a photograph of the app. It's labelled as synthetic in the caption. Real captures would be better. **What to capture, in priority order:**

   | # | Shot | Size | Content |
   |---|------|------|---------|
   | 1 | Detection overlay | 1290 × 2796 (iPhone 6.9") | A synthetic screenshot loaded in the app with detection boxes drawn and type labels visible — at minimum a name, an IBAN and an email. Use invented data. |
   | 2 | The same image after export | 1290 × 2796 | Identical framing, solid fill applied, so the pair works as a true before/after. |
   | 3 | Style picker | 1290 × 2796 | The solid / blur / pixelate control, with the Pro state visible if the two paid styles show a lock. |
   | 4 | Share Extension | 1290 × 2796 | The app running as a share sheet extension over another app. |

   Export each at 2× and also at 1440 × 960 landscape crops for the home page, which uses a 3:2 figure. Replace `assets/img/demo-detected.svg` and `assets/img/demo-redacted.svg` and keep the `width`/`height` attributes matching the real pixel dimensions so nothing shifts. No placeholder boxes were left on the page — an empty grey rectangle would be worse than the illustration that's there now.

8. **The Open Graph image is generated, not photographed.** `assets/img/og-image.png` (1200 × 630) is rendered from the site's own type and tokens: wordmark, the headline with its ink bar, and a mock confirmation with two redacted lines. Its `alt` text matches. Rebuild it from a real screenshot once you have one — the source is regenerable from the same HTML if useful.

## Competitor substitutions — verified, but flagged for your awareness

9. **Skitch and ObscuraCam were dropped from the competitor set.** Both were on the brief's suggestion list. Skitch was confirmed via web search to be fully discontinued (Evernote killed it across all platforms years ago; it's not installable in 2026). ObscuraCam is Android-only and hasn't been meaningfully updated since 2017. Neither is a credible "real, currently available" comparison. Substituted **Signal's built-in blur tool** and **Redact — Censor & Blur Photos** (a currently-listed iOS app, App Store ID `6759343866`), which are both real, current, and directly relevant.

10. **The "Redact — Censor & Blur Photos" comparison is built entirely from its public App Store listing text**, sourced via search-engine snippets — the actual `apps.apple.com` listing page returned HTTP 403 to an earlier session's fetch tool (Apple blocks scripted access), so it was never read directly, only summarized secondhand. Everything attributed to it on `/alternatives/` and `/redactoffline-vs-redact/` is hedged as "per its listing" for this reason. **Before publishing**, open `https://apps.apple.com/us/app/redact-censor-blur-photos/id6759343866` in a browser and confirm the pricing, feature list, and platform support described actually match.

## Sources verified to exist, not independently re-read in full

11. Apple's `support.apple.com` guide pages (Markup, and "Revert to Original") were confirmed to exist via search-engine result titles; the pages themselves 403'd an earlier session's automated fetcher (also an Apple anti-scraping behavior, not a sign the page doesn't exist). A human click-through before publish is cheap insurance.
12. The arXiv paper cited on `/why-blurred-screenshots-can-be-unredacted/` (McPherson, Shokri, Shmatikov, "Defeating Image Obfuscation with Deep Learning," `arXiv:1609.00408`) was confirmed to exist and its abstract summarized via search; not fetched and read in full.
13. GDPR Article 4 (`gdpr-info.eu/art-4-gdpr/`) — referenced only as general background on the definition of personal data; it isn't actually cited inline on any current page, so double-check whether you want it added somewhere (e.g. `/how-it-works/` or `/faq/`) or whether it's fine to leave as background research that never made it into copy.

## Notes on how the site is built

14. **No build step, by design.** The pages are hand-written HTML, so the header and footer are duplicated 18 times. `tools/check-site.py` runs in CI before the Pages upload and fails the deploy if those blocks drift apart, if any placeholder text (`TODO`, `FIXME`, `Lorem ipsum`, `#app-store-link`) reaches the output, if an internal link is dead, if a page is missing its title / description / canonical / single `h1`, if an image has no alt text, if any JSON-LD block is malformed, if a page is orphaned or missing from `sitemap.xml`, or if any asset would be fetched from a third-party host. Run it locally with `python3 tools/check-site.py`.

15. **Fonts are vendored.** Archivo (variable, display) and IBM Plex Mono (400/500, utility) are self-hosted as latin-subset woff2 under `assets/fonts/`, about 64 KB total, so the site still makes zero third-party requests. Body copy stays on the system stack for continuity with the app. Archivo is preloaded and paired with a metric-matched fallback face, so headings don't reflow when it arrives.

16. **One known contrast tradeoff, needs your call.** White text on `#007AFF` measures **4.02:1**, just under the 4.5:1 WCAG AA floor for normal text. That is exactly how the app's `PIIPrimaryButtonStyle` renders — it's Apple's system blue with a white label — and the brief locks the pill's colour, shape and weight, so it was kept rather than quietly drifted. Everything else on the site passes AA in both colour schemes (body links 6.6:1, secondary text 4.8:1, dark-scheme text 6.5:1+); an automated audit will flag the CTA label and nothing else. Three ways to close it, in order of how little they cost:
    - Change the pill's resting fill to `--color-accent-pressed` (`#0059BF`) → **6.6:1**. One line in `assets/style.css`, stays inside the app's own token set, but the button no longer matches the app's resting blue.
    - Raise the label to 19px/700 → WCAG counts it as large text, so 4.02:1 passes. Drifts from the app's locked 600 weight.
    - Accept it and note it. This is what's shipped today.

    In dark mode the accent lightens to `#4DA3FF`, where a white label would be 2.6:1, so the pill uses an ink label there instead — 6.5:1, same shape, same press.

17. **The redaction mark is ink, never blue.** `--color-accent` (`#007AFF`) is reserved for things you can act on: buttons, links, and the detection/selection boxes in the demo image. The `og:image:alt` text that previously described a "solid blue bar" now says black, matching what the image actually shows. If App Store screenshots are produced, keep them consistent with this.

18. **Structural note, not a content gap.** The task brief assumed a `docs/` folder inside a monorepo. This repository (`14MR/pii-anon-site`) is a standalone site repo with content at the root, so all pages live at root. See `MIGRATION.md`.
