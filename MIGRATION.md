# Migration to redactoffline.app

This document covers the manual steps needed outside this repository. Nothing here can be done by committing code — DNS, GitHub repository settings, and App Store Connect all require your direct action.

## 0. A structural note on this rebuild

The task brief this site was built from assumed a `docs/` folder inside a larger iOS app monorepo. That's not what this repository is — `14MR/pii-anon-site` is a dedicated, standalone site repo with `index.html`, `privacy.html`, `support.html`, and `404.html` already living at the **repository root**, with no `docs/` folder and no Jekyll config. GitHub Pages for this repo is almost certainly already configured to serve from the root of a branch (there's no other way the existing site could have worked). This rebuild kept that structure — every new page was added at root, not under `docs/`. Don't create a `docs/` folder for this repo; it isn't needed and would require a Pages source change for no benefit.

Separately, the source of truth for the app's actual behavior (Vision detection, the classifier, the `CIContext` export pipeline, `PrivacyInfo.xcprivacy`, StoreKit pricing) lives in a different repository — `caffeinatedgaze/pii-anon`. This session could not attach that repository alongside this one (cross-owner repo access isn't supported in a single session), so all technical claims on the site were taken as given from the task brief rather than independently re-verified against the current source. See `CONTENT-GAPS.md` for what that means in practice.

## 1. DNS

At your DNS provider for `redactoffline.app`:

| Type | Host | Value |
|---|---|---|
| A | @ (apex) | `185.199.108.153` |
| A | @ (apex) | `185.199.109.153` |
| A | @ (apex) | `185.199.110.153` |
| A | @ (apex) | `185.199.111.153` |
| AAAA | @ (apex) | `2606:50c0:8000::153` |
| AAAA | @ (apex) | `2606:50c0:8001::153` |
| AAAA | @ (apex) | `2606:50c0:8002::153` |
| AAAA | @ (apex) | `2606:50c0:8003::153` |
| CNAME | www | `14mr.github.io` |

These are GitHub's standard Pages IPs. Double-check them against [GitHub's current documentation](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site/managing-a-custom-domain-for-your-github-pages-site) before adding, in case they've changed.

## 2. GitHub Pages settings

In `14MR/pii-anon-site` → Settings → Pages:

1. Confirm the build source is the branch/root this rebuild used (the branch this PR/commit lands on, root of the repo — not `docs/`).
2. Set **Custom domain** to `redactoffline.app`. This commits the `CNAME` file already added at the repo root — GitHub may overwrite it on save, which is fine, it should still read `redactoffline.app`.
3. Wait for the certificate. **Do not enable "Enforce HTTPS" yet** — the toggle stays greyed out until GitHub finishes provisioning the Let's Encrypt certificate for the new domain, which can take up to ~24 hours after DNS propagates.
4. Once the toggle is available, **enable Enforce HTTPS**.

### Why the site will look completely broken for a while

`.app` is on the browser HSTS preload list. Unlike most domains, there is no insecure HTTP fallback — browsers refuse to even attempt a plain HTTP connection. Until the certificate finishes provisioning, requests to `https://redactoffline.app` will fail outright (connection refused), not show a warning page. **This is expected.** Don't disable HTTPS or try to "fix" it — just wait for the cert.

## 3. Verify before doing anything else downstream

```
curl -sI https://redactoffline.app
```

Nothing in steps 4–6 is worth doing until this returns `HTTP/2 200`. If it doesn't, the DNS or Pages configuration isn't finished yet.

Also spot-check a couple of inner pages and the old redirect stubs once the domain is live:

```
curl -sI https://redactoffline.app/how-it-works/
curl -sI https://redactoffline.app/privacy.html   # should redirect to /privacy/
```

## 4. Google Search Console

Add `redactoffline.app` as a property (domain property, not URL-prefix, so it covers both apex and `www`). Verify via DNS TXT record (simplest alongside the records above) or the HTML meta tag method. Submit `https://redactoffline.app/sitemap.xml`.

## 5. Bing Webmaster Tools — do this one

This matters more than it looks like it should: Bing's index is what grounds Copilot and, through licensing, a meaningful share of what ChatGPT's search-backed answers draw on. Google Search Console doesn't cover that path. Verify `redactoffline.app` in [Bing Webmaster Tools](https://www.bing.com/webmasters) (DNS TXT or meta tag), and submit the same sitemap URL there.

## 6. App Store Connect

Update these two URLs in the app's App Store Connect listing to the new domain:

- Privacy Policy URL → `https://redactoffline.app/privacy/`
- Support URL → `https://redactoffline.app/support/`

**Check what's currently set before assuming.** This session did not have App Store Connect access and could not confirm whether the listing currently points at `https://14mr.github.io/pii-anon-site/privacy.html`, a different path, or something else entirely — it depends on what was submitted previously. Whatever it currently points at, the old `privacy.html` and `support.html` paths in this repo now redirect to `/privacy/` and `/support/` respectively, specifically so that stale inbound links (from an App Store listing, from any external site, from search engine caches) keep working rather than 404ing. Leave those redirect stubs in place — don't delete them as part of a later cleanup.

## 7. Canonical host

Everywhere on the site, the canonical host is the bare apex, `redactoffline.app` — not `www.redactoffline.app`. The `www` CNAME above exists only so that `www` doesn't dead-end; GitHub Pages will serve the same content there, and search engines should treat the apex as canonical because of the `<link rel="canonical">` tag on every page.
