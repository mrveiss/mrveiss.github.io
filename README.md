# mrveiss.github.io

The landing page served at **https://mrveiss.github.io/** — authored here, deployed
from here. This repository is the source of truth; there is no copy step and no
other place to edit it.

It exists because GitHub Pages serves the user root *only* from a repository with
this exact name. A project repository always serves under its own path — which is
why AutoBot's site lives at [`/AutoBot-AI/`](https://mrveiss.github.io/AutoBot-AI/),
and why the root returned 404 until this repository had a page in it.

## What it points to

| | |
|---|---|
| [**AutoBot-AI**](https://github.com/mrveiss/AutoBot-AI) | Self-hosted, agentic AI you own — voice and chat, vision-driven browser and computer control, visual workflows, human-in-the-loop approvals, multi-user RBAC, a knowledge graph. [Site](https://mrveiss.github.io/AutoBot-AI/) |
| [**Claude-Dev-Skills**](https://github.com/mrveiss/Claude-Dev-Skills) | Claude Code skills encoding *how to work* — exploring before building, planning, reviewing, auditing, committing cleanly. Project-agnostic. |
| [**AutoBot-AI-Claude-dev-skills**](https://github.com/mrveiss/AutoBot-AI-Claude-dev-skills) | The same discipline, AutoBot-specific — issue implementation, PR mechanics, stack debugging. |

The three are not peers. AutoBot is the platform; the two skills marketplaces are
the working practice extracted from building it. The page's layout says so — one
primary, two derived — rather than presenting a row of three equal cards.

## What is in here

```
index.html    the landing page — hand-authored, no front matter
_config.yml   Jekyll config: sitemap plugin, theme for future Markdown, exclusions
docs-build/   Gemfile (and lock) for the /AutoBot-AI/ docs build — excluded from the site
robots.txt    crawler policy, including named AI agents
llms.txt      llmstxt.org summary for agents
assets/       social-card.png (served, used as og:image) + make_card.py (excluded)
scripts/      CI checkers and publishing helpers — excluded from the build
README.md     this file — excluded from the build, not served
```

## Deploying

The site is built and deployed by `.github/workflows/pages.yml` (a Pages **workflow**
build, not the legacy branch build). Push to `main` and it runs; there is nothing
else to do. It builds two things into one artifact, all on `ubuntu-latest`:

- `/` — this page, `robots.txt`, `llms.txt`, `sitemap.xml`, the social card. Source: this
  repository, built with the `github-pages` gem set as the legacy build did.
- `/AutoBot-AI/` — the docs site. Source: `docs/` of
  [mrveiss/AutoBot-AI](https://github.com/mrveiss/AutoBot-AI), checked out at build time
  and built with its own `docs/_config.yml`, `--baseurl /AutoBot-AI`, and the `Gemfile`
  in `docs-build/`.

The docs stay authored in AutoBot-AI; nothing is copied into this repository.

**Triggers.** Push to `main`; a schedule every two hours; and manual dispatch
(`gh workflow run pages.yml -f docs_ref=<branch|tag|sha>`; `docs_ref` defaults to
`main`). The scheduled run reads the live `/AutoBot-AI/build-info.json` and exits
without building when both this repository's commit and the AutoBot-AI `docs/` tree
SHA are unchanged. Scheduled runs are delayed or shed, so a docs landing can wait
hours: **dispatch the workflow to publish one immediately.** A pull request that
touches the workflow or its scripts runs the build without deploying.
Until AutoBot-AI's own project site is switched off, it still serves `/AutoBot-AI/`,
so the live `build-info.json` is not found and every scheduled run builds. That fails
safe; the skip starts working at the cutover (#15).

**What each build records.** `/AutoBot-AI/build-info.json` (both commits and the docs
tree SHA) and `/AutoBot-AI/manifest.sha256` (every published file with its SHA-256).

**Gems.** `docs-build/Gemfile.lock` pins the docs toolchain. If it is missing, the run
warns and uploads the lock Bundler resolved as the `docs-gemfile-lock` artifact:
commit that file, and later builds install with `frozen` set. The build fails if the
Jekyll config or a Gemfile enables `jekyll-optional-front-matter`, since that would
render ~650 more Markdown files and change published URLs.

**Preview path (temporary).** Dispatching with `preview_path=<name>` also publishes the
docs output under `/<name>/` and disallows it in `robots.txt`, so the output can be
checked on the real host while AutoBot-AI's own project site still shadows
`/AutoBot-AI/`. Dispatch again with it empty to remove it. Delete the input from
`pages.yml` once the cutover is verified.

**Pages setting.** Settings → Pages → Build and deployment → Source must be
**GitHub Actions**. While it is *Deploy from a branch* the deploy job cannot succeed.

Do not re-run or cancel a deploy to hurry it: deploy runs share one `pages-deploy` concurrency
group and queue, and a cancelled run is a failed deploy that `freshness` will report.

## The social card

`assets/social-card.png` (1280×640) serves **two** purposes, which is why there is
one file rather than two:

| Use | How it gets there |
|---|---|
| The site's `og:image` / `twitter:image` | **Automatic** — a file in the tree, referenced from `index.html`, served from `/assets/` |
| This repository's GitHub social preview | **Manual upload**, see below |

Both want a 2:1 crop — `twitter:card` is `summary_large_image`, which crops hard —
and GitHub's preview wants exactly 1280×640, so a single asset covers both instead of
two that drift apart.

Before this existed, `og:image` pointed at `/AutoBot-AI/screenshots/01-chat.png` — a
product screenshot standing in for a card. It rendered *something* rather than a grey
block, which is precisely why it survived unnoticed. `scripts/check_page.py` now
asserts `og:image` is the card, so swapping a screenshot back in fails the build.

### The GitHub preview half has to be uploaded by hand

**A social preview is a repository setting, not a file GitHub reads from the tree**,
and there is no REST or GraphQL endpoint for it. Committing the PNG does nothing for
that half on its own.

**Settings → General → Social preview → Edit → Upload an image**, and choose
`assets/social-card.png`.

Verify with `gh repo view mrveiss/mrveiss.github.io --json usesCustomOpenGraphImage`:
`true` means it took. An already-posted link may keep showing the old preview — that
is each platform's link cache, not a failed upload.

### Regenerating

`assets/make_card.py` needs three fonts it does not vendor. Fetch them from Google
Fonts into `assets/fonts/` (git-ignored) under these exact names:

| Save as | Family |
|---|---|
| `Fraunces.ttf` | Fraunces, `opsz,wght@144,600` |
| `Schibsted.ttf` | Schibsted Grotesk, `wght@500` |
| `JetBrainsMono.ttf` | JetBrains Mono, `wght@400` |

```
python3 assets/make_card.py --fonts assets/fonts --out assets
```

It makes no network call, fails on a missing font rather than substituting one, and
**refuses to render text wider than the content column** — the first draft overflowed
the subtitle by 77px and clipped it off the right edge without complaining, which is
the kind of defect that looks deliberate at a glance.

Palette and type come from `index.html`. **That page is the source of truth and
nothing enforces the match** — if its tokens change, the card must be regenerated by
hand.

## The theme does not style the landing page

`index.html` carries no YAML front matter, so Jekyll copies it verbatim instead of
wrapping it in a layout. Its palette, type scale and theme handling are taken from
`AutoBot-AI/docs/index.html` so the root and the project site read as one property.

`_config.yml` sets a theme for any Markdown page added later, so such a page has a
consistent frame rather than arriving unstyled. If `index.html` ever gains front
matter it **will** start being wrapped by that layout — the one change that would
silently alter the page.

## How quickly drift is detected

The freshness check does **not** catch a stale page immediately, and the figure is
worth knowing before trusting a green tick.

**Historical, for the legacy build.** The freshness check now triggers on the `pages`
workflow's completion (`workflow_run`), which also fires when a deploy fails or is
cancelled -- the case `page_build` could not see (#14). Its blind spot is a job that
never gets a runner: it never completes, so only the cron below catches it. The
figures that follow were measured for `page_build`, not for the new trigger.

Measured on the first `page_build`-triggered run, decomposed:

```
Pages deploy completes -> page_build event fires    14m 49s
page_build fires       -> a runner picks up the job 24m 47s   (outlier, see below)
job runs                                                 4s
                                                    -----------
                                                    39m 38s
```

The middle term is not typical. Across the other freshness runs a runner was
assigned in **3s, 3s, 22s and 4m08s** — so a normal end-to-end detection is closer
to **~15 minutes**, dominated by how long GitHub takes to deliver the `page_build`
event. The 39m38s figure is the worst observed, not the expected one.

Both numbers are one-sample-ish and neither is controlled from this repository.

**What that means in practice:** a divergence lasting a few minutes will usually not
be caught. The incident that prompted this check lasted ~40 minutes and would have
been caught, but only just. This is a personal landing page and that trade is
deliberate — stated here so nobody reads a passing check as proof the site is
currently correct.

The `cron: '7,37 * * * *'` backstop is slower still: GitHub sheds roughly three in
four of those, giving observed gaps of 2h02m and 3h49m.

## Analytics

Google Analytics `G-ZV9XT0XSWR`, the same property as the AutoBot site, so the two
report into one stream rather than splitting traffic.

Consent Mode v2 with everything denied by default; the defaults are set **before**
`gtag.js` loads, which is load-bearing rather than stylistic. The visitor's answer is
stored under `ab-consent` — the same key the `/AutoBot-AI/` page uses. Both are the
same origin, so a visitor who answers on either is not asked twice. **Do not rename
that key**: a new one asks the same person a second time for one decision.

## Licence

Apache-2.0 · © 2026 mrveiss
