# Content gaps and open questions

Everything here is either a placeholder, an assumption made without being able to verify it directly, or a decision that needs your input. Nothing in this list should be treated as settled.

## Blocking — needs your input before launch

1. **App Store URL.** Not set anywhere on the site. The home page shows a `TODO: App Store link not yet live` note instead of a download button, and the `SoftwareApplication` JSON-LD on `/` omits the `url` field entirely rather than guessing at one. Once the app is live, update `index.html` (add a real download CTA, remove the TODO paragraph) and add `"url": "<App Store URL>"` to the `SoftwareApplication` block.

2. **Pricing model.** The task brief flagged a conflict: `AppStore/metadata.md` (in the app repo) reportedly says v1.0 is free with no IAP, while the actual code (`StoreService.swift`, `PaywallView.swift`, `PIIAnon.storekit`) reportedly ships 10 free lifetime exports then a one-time $6.99 Pro unlock. This site was built using the **code** as the source of truth, per the brief's own instruction. This session could not open the app repo (`caffeinatedgaze/pii-anon`) to re-verify that directly — cross-owner repository access isn't supported within a single session here. **Before launch:** confirm the $6.99 one-time / 10-free-exports model is still accurate, and separately fix `AppStore/metadata.md` in the app repo so it stops contradicting the App Store listing and this site.

3. **Author identity for schema.** Used `Timur Mustafin` as the `Person` in JSON-LD across every page (`author`/`publisher`), matching what the existing `privacy.html` already said before this rebuild ("Published by Timur Mustafin"). If you'd rather this be an entity/business name instead of a personal name, that's a straightforward find-and-replace across the JSON-LD blocks, but it's a deliberate choice, not something to silently change.

4. **`sameAs` links.** Left empty — no GitHub, X, or LinkedIn URL was available to verify. The `Person` JSON-LD currently has no `sameAs` property at all (omitted rather than left as an empty array). If you want social/portfolio links included, provide the URLs and they can be added in one pass across all pages.

## Real gap — could not access the assets this task asked for

5. **No real product screenshots or logo.** The brief pointed to `AppStore/screenshots/iphone-6.9/*.png` and `Branding/redactoffline-logo.png` in the app repo. This session couldn't reach that repo (see above), so **the site currently ships with zero real screenshots of the app**, and the Open Graph / Twitter card image (`assets/img/og-image.png`) is a programmatically generated text-and-color card, not built from the real logo or a real screenshot. This is the single biggest gap between what was asked for and what got delivered. Recommended fix: copy the five screenshots and the logo file into `assets/img/`, rebuild `og-image.png` from the real logo plus one real screenshot, and add at least one annotated screenshot to `/how-it-works/` or `/` so the page isn't entirely text.

## Competitor substitutions — verified, but flagged for your awareness

6. **Skitch and ObscuraCam were dropped from the competitor set.** Both were on the brief's suggestion list. Skitch was confirmed via web search to be fully discontinued (Evernote killed it across all platforms years ago; it's not installable in 2026). ObscuraCam is Android-only and hasn't been meaningfully updated since 2017. Neither is a credible "real, currently available" comparison. Substituted **Signal's built-in blur tool** and **Redact — Censor & Blur Photos** (a currently-listed iOS app, App Store ID `6759343866`), which are both real, current, and directly relevant.

7. **The "Redact — Censor & Blur Photos" comparison is built entirely from its public App Store listing text**, sourced via search-engine snippets — the actual `apps.apple.com` listing page returned HTTP 403 to this session's fetch tool (Apple blocks scripted access), so it was never read directly, only summarized secondhand. Everything attributed to it on `/alternatives/` and `/redactoffline-vs-redact/` is hedged as "per its listing" for this reason. **Before publishing**, open `https://apps.apple.com/us/app/redact-censor-blur-photos/id6759343866` in a browser and confirm the pricing, feature list, and platform support described actually match.

## Sources verified to exist, not independently re-read in full

8. Apple's `support.apple.com` guide pages (Markup, and "Revert to Original") were confirmed to exist via search-engine result titles; the pages themselves 403'd this session's automated fetcher (also an Apple anti-scraping behavior, not a sign the page doesn't exist). A human click-through before publish is cheap insurance.
9. The arXiv paper cited on `/why-blurred-screenshots-can-be-unredacted/` (McPherson, Shokri, Shmatikov, "Defeating Image Obfuscation with Deep Learning," `arXiv:1609.00408`) was confirmed to exist and its abstract summarized via search; not fetched and read in full this session.
10. GDPR Article 4 (`gdpr-info.eu/art-4-gdpr/`) — referenced only as general background on the definition of personal data; it isn't actually cited inline on any current page, so double-check whether you want it added somewhere (e.g. `/how-it-works/` or `/faq/`) or whether it's fine to leave as background research that never made it into copy.

## Structural note, not a content gap

11. The task brief assumed a `docs/` folder inside a monorepo. This repository (`14MR/pii-anon-site`) is a standalone site repo with content at the root, so all new pages were added at root, matching what was already there. See `MIGRATION.md` for the reasoning — this isn't something that needs fixing, just something to be aware of if you were expecting a `docs/` directory.
