# AGENTS.md: maintenance manual for phierhager.github.io

This file is the authoritative instruction manual for any coding agent (or person) maintaining this repository. Read it fully before changing anything.

## 1. Purpose

This repository powers the academic homepage of **Philip Hierhager** (Technical University of Munich), served at <https://phierhager.github.io>.

- **Primary goal:** accurate, concise presentation of current academic research, publications, teaching and major academic activity.
- **Secondary goal:** minimize manual maintenance.

When the two goals conflict, prefer: academic credibility > completeness > visual complexity; verified information > inferred information; low maintenance > duplicated content.

The site is an academic research homepage. It is not a software portfolio, blog, consulting profile or social-media feed.

## 2. Repository map

| What                       | Where                                                                                   | Notes                                                                                              |
| -------------------------- | --------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Publications (canonical)   | `_bibliography/papers.bib`                                                              | Single source of truth. Rendered at `/publications/` and on the homepage (`selected={true}`).      |
| Research-theme pages       | `_publications/*.md` → `/publications/<name>/`                                          | One page per durable theme, linked to papers via the bib field `project`. Indexed at `/research/`. |
| News                       | `_news/YYYY-MM-DD-slug.md`                                                              | Three newest shown on the homepage; full archive at `/news/`.                                      |
| Homepage                   | `_pages/about.md`                                                                       | Research identity and interests.                                                                   |
| Teaching                   | `_pages/teaching.md`                                                                    |                                                                                                    |
| Research index             | `_pages/research.md`                                                                    | Generated from `_publications/`; no manual edits needed.                                           |
| CV                         | `_pages/cv.md` + `_data/cv.yml`                                                         | Experience, education, teaching (see §9).                                                          |
| Site config, identity, SEO | `_config.yml`                                                                           | Profile IDs, Jekyll Scholar owner name, OpenGraph/Schema.org.                                      |
| Coauthor links             | `_data/coauthors.yml`                                                                   | Verified institutional pages only.                                                                 |
| Slides / PDFs              | `assets/pdf/`                                                                           |                                                                                                    |
| Automation                 | `scripts/`, `.github/workflows/publication-monitor.yml`, `.github/publication-monitor/` | See §11.                                                                                           |
| Theme                      | `_layouts/`, `_includes/`, `_sass/`, `_plugins/`, `assets/{css,js,fonts,webfonts}`      | al-folio infrastructure. Do not redesign; change only when needed.                                 |

The theme is [al-folio](https://github.com/alshedivat/al-folio). Its documentation (install, customize, FAQ) lives upstream and is intentionally not copied here.

## 3. Verified identity

Use exactly these identifiers. Never replace them with guessed profiles, and never copy content from another person with the same or a similar name.

| Profile        | Identifier / URL                                                                            | Config key          |
| -------------- | ------------------------------------------------------------------------------------------- | ------------------- |
| ORCID          | `0009-0009-9503-509X`                                                                       | `orcid_id`          |
| Google Scholar | `6sxWm-sAAAAJ`                                                                              | `scholar_userid`    |
| GitHub         | `phierhager`                                                                                | `github_username`   |
| Bluesky        | `@philiphierhager.bsky.social` (<https://bsky.app/profile/philiphierhager.bsky.social>)     | `bluesky_url`       |
| X              | `@philiphierhager` (<https://x.com/philiphierhager>)                                        | `x_username`        |
| LinkedIn       | `philip-hierhager`                                                                          | `linkedin_username` |
| TUM page       | <https://www.cs.cit.tum.de/en/dss/members/philip-hierhager/>                                | `work_url`          |
| Affiliation    | Decision Sciences & Systems, Department of Computer Science, Technical University of Munich | `affiliation`       |

Jekyll Scholar identifies the site owner via `scholar.last_name: [Hierhager]` and `scholar.first_name: [Philip, P.]`; matching authors are emphasized in publication lists.

## 4. Source hierarchy

When adding or updating factual information, prefer sources in this order:

1. arXiv / DOI / publisher page
2. ORCID
3. official TUM pages
4. official conference or workshop pages
5. Google Scholar
6. information already verified in this repository

Do **not** treat search-engine snippets, aggregators, scraped profiles, or social-media posts as evidence for publications, venues, talks or awards. Note: ORCID work _types_ are self-declared and do not establish publication status.

## 5. Publication rules

- Publication = bibliography entry. Every verified paper authored by Philip Hierhager goes into `_bibliography/papers.bib`, newest first.
- Do **not** create a webpage per paper. See §6 for when a page is justified.
- Never infer acceptance, venue, journal status, presentation status or awards. "Submitted to X" in an arXiv comment is not acceptance and is not shown.
- Copy title, authors and abstract from the authoritative record (arXiv API or publisher). Keep author order and spelling.
- Entry template (arXiv preprint):

```bibtex
@misc{lastnameYYYYword,
  project={theme-page-name},        % optional: links the title to _publications/theme-page-name.md
  version_label={arXiv preprint},
  abbr={arXiv},
  title={Exact Title From arXiv},
  author={Last, First and Hierhager, Philip and ...},
  year={YYYY},
  eprint={YYMM.NNNNN},
  arxiv={YYMM.NNNNN},
  archivePrefix={arXiv},
  primaryClass={cs.GT},
  url={https://arxiv.org/abs/YYMM.NNNNN},
  pdf={https://arxiv.org/pdf/YYMM.NNNNN},
  selected={true},                  % optional, see below
  abstract={Abstract text. Escape % as \%. Inline math as \( ... \).}
}
```

- Optional fields when verified and relevant: `doi`, `journal`/`booktitle` (only once published), `code`, `slides`, `poster`, `video`, `website`.
- When a preprint is published, update the same entry (type, venue, `doi`, `abbr`, `version_label`) from the publisher/DOI record. Keep the arXiv fields.
- **Selected publications:** about three entries, `selected={true}`, chosen for coherence with the current research identity, not chronology alone. Current choice (homepage order, set by `selected_order`): _Global Last-Iterate Convergence of Symmetric Gradient Play in Möbius Pricing Games_, _Would Firms Adopt LLM Pricing Agents?_, _Liouville-Preserving Hamiltonian Scattering on Finite Metric Graphs_ (one paper per research theme). Re-evaluate when adding a paper, and keep the count near three.

## 6. Research-page rules

- `_publications/*.md` pages represent **durable research themes** or unusually substantial projects. Current themes: learning in Möbius pricing games, language model agents in algorithmic pricing, Hamiltonian dynamics on metric graphs.
- Do not create a page because a paper exists. Link a new paper to an existing theme with `project={<page name>}` and, if materially relevant, add a short factual section to that page.
- A new page is justified only for substantial added value: an accessible explanation, a useful figure, code, slides, or a group of closely related papers.
- Do not duplicate abstracts. Theme pages explain; the bibliography holds the record (the paper list on each theme page is rendered from the bib automatically).
- Front matter: `title`, `description` (one sentence, used for SEO and on `/research/`), `project`, `theme_order`.
- Keep page URLs stable. Old URLs are preserved with redirect stubs (example: `_pages/last-iterate-auction-learning.md`).

## 7. News rules

News is a high-signal academic record, not a feed.

**Include:** new papers/preprints; journal or conference acceptances; scientifically meaningful new versions; invited talks; talks and posters actually presented; grants; awards; important research projects; major teaching activities; significant academic appointments.

**Usually exclude:** merely attending a conference or workshop; networking; minor administrative updates; course logistics; routine travel; industry or social commentary; LinkedIn-style updates; reposts; low-signal events.

**Wording:**

- Concise and factual. Prefer timeless phrasing that stays true before and after an event. Never use stale future tense ("I will present", "upcoming").
- No hype ("excited/thrilled/honored to", "groundbreaking", "revolutionary").
- Patterns:
  - `New preprint: [_Title_](https://arxiv.org/abs/ID), with A, B, and C.`
  - `Talk: _Title_, Event, City, Month D, YYYY.`
  - `Poster: _Title_, Event, Venue, City, Month D–D, YYYY.`
  - `Paper accepted: [_Title_](link), Venue YYYY.` (only with an official acceptance source)
- File format (`inline: true` renders the text directly in the list):

```markdown
---
layout: post
date: YYYY-MM-DD 12:00:00+0100
inline: true
related_posts: false
---

New preprint: [_Title_](https://arxiv.org/abs/YYMM.NNNNN), with Coauthor One and Coauthor Two.
```

- `date` is the date of the announcement (for preprints: the arXiv submission date). Keep entries for past events; rewrite them in timeless form instead of deleting them.

## 8. Homepage rules

Keep `_pages/about.md` short. It shows a brief research identity (one paragraph built around optimization, dynamical systems and learning in games), research-interest bullets (secondary topics), the three newest News items (`announcements.limit: 3`), about three selected publications and a labelled list of contact/profile links (`_includes/profile_links.liquid`, filled from the identifiers in `_config.yml`, order: email, TUM page, Google Scholar, ORCID, GitHub, LinkedIn, then any further profiles such as `bluesky_url`). Do not turn the homepage into a CV, and do not add sections without strong reason.

## 9. Teaching and CV

- **Teaching** (`_pages/teaching.md`): per course give the official title, semester, verified role (as listed on the official TUM course page), one short research-oriented description, and the official course link. Do not copy official course descriptions and do not invent roles.
- **CV** (`/cv/` and a PDF): one source, `_data/cv.yml`, rendered by `_layouts/cv.liquid` as a plain academic CV (dates left, entries right). Experience and education were provided by Philip Hierhager (December 2026); the Teaching section mirrors `_pages/teaching.md` and must be kept in sync with it.
  - Section types: `time_table` (fields `title`, `institution`, `location`, `year`, `description`), `list`, and `publications`, which is generated from `_bibliography/papers.bib` by `_layouts/cv_publication.liquid` (owner in bold). Never list papers by hand in the CV.
  - The PDF (`assets/pdf/hierhager-cv.pdf`, name set by `cv_pdf:` in `_pages/cv.md`) is printed from the built `/cv/` page by `scripts/build_cv_pdf.sh` (headless Chrome) in every CI build. It is a build artifact: never commit it, never edit it by hand. Print styles (A4) live in `_layouts/cv.liquid`.
  - Only owner-provided or verified facts. Never add placeholder or demo data.
  - Use date ranges (`Mar 2026 – present`), never durations ("10 mos"), so entries do not go stale. When a position ends, replace `present` with the end month.

## 10. Navigation, style and SEO

- **Navigation:** About · Publications · Research · Teaching · CV. A page appears in the navbar only with `nav: true`. Do not add Blog, Projects, People, Repositories or dropdown pages unless real content exists.
- **Style:** concise, factual, academic, technically precise, understated. Avoid marketing language, excess adjectives, personal-branding jargon, generic AI-sounding prose and section proliferation. Do not add animations or redesign the theme.
- **SEO:** OpenGraph and Schema.org are enabled in `_config.yml` (`serve_og_meta`, `serve_schema_org`, `og_image` = profile photo). The Schema.org block (`_includes/metadata.liquid`) emits a `ProfilePage`/`Person` record with affiliation and `sameAs` profile links. Canonical URLs (`_includes/head.liquid`) and `sitemap.xml` (jekyll-sitemap) are automatic. Every page should have a one-sentence `description`. No keyword stuffing or generic SEO filler.

## 11. Automation

`.github/workflows/publication-monitor.yml` runs weekly (Monday 05:17 UTC) and on demand:

1. `scripts/check_arxiv.py` queries the arXiv API for "Philip Hierhager" and compares the results with `papers.bib`.
   - Identity check: the exact name must match **and** the paper must be listed on ORCID or share a coauthor with an existing bib entry. Name-only matches are reported, never added.
   - A verified new paper gets a bib entry and a News entry. It never sets `selected`, `project`, venue or acceptance.
   - Existing papers: new arXiv versions, title changes and DOI/journal-ref metadata are reported for review, not applied. Seen versions are stored in `.github/publication-monitor/arxiv-state.json`.
2. `scripts/check_stale_wording.py` flags stale future tense and promotional wording.
3. If files changed, the workflow builds the site and opens or updates a pull request (branch `automation/publication-monitor`) whose description lists the source, identity evidence, files changed and uncertain fields. Otherwise findings go to an issue titled "Publication monitor report".

Safety rules for any automation: automated discovery may detect papers, compare sources, prepare bib/News entries, update links, flag stale wording and open PRs or issues. It must **not** push to `main` or silently publish uncertain material. When uncertain, open a PR or report the item; do not guess. A human reviews and merges.

Google Scholar has no API and blocks automated access, so it is not monitored. Check it manually if needed (as a lower-priority source).

## 12. "Update my website" workflow

When the owner says **"Update my website."**, do the following without further instructions:

1. Read this file.
2. Inspect the repository: `papers.bib`, `_news/`, `_pages/teaching.md`, `_publications/`, `_pages/about.md`, and open automation PRs/issues.
3. Search authoritative sources (§4) for changes since the latest News/bib entry:
   - arXiv: `python3 scripts/check_arxiv.py --dry-run --report /tmp/report.md`
   - ORCID works, the TUM member page and the DSS teaching pages (<https://www.cs.cit.tum.de/en/dss/teaching/>) for courses listing Philip Hierhager under "Supervision"
   - DOI/publisher pages of preprints that arXiv shows as published
4. Compare with the bibliography, News, Teaching and research pages.
5. Make verified changes only (bib → News → selected set → theme page if materially relevant → Teaching → CV teaching section).
6. Fix stale time-dependent wording: `python3 scripts/check_stale_wording.py`.
7. Build and test (§13).
8. Summarize the changes made, the sources used, and any uncertainties or items left for the owner.

## 13. Build and QA

```bash
bundle config set --local path vendor/bundle && bundle install
LANG=C.UTF-8 LC_ALL=C.UTF-8 JEKYLL_ENV=production bundle exec jekyll build   # UTF-8 locale is required by bibtex-ruby
bash scripts/build_cv_pdf.sh _site                                          # CV PDF (needs Chrome/Chromium)
python3 scripts/check_internal_links.py _site                                # internal links and assets
python3 scripts/check_stale_wording.py                                       # wording policy
npx prettier . --check                                                       # formatting (CI: prettier.yml)
bundle exec jekyll serve                                                     # local preview at http://localhost:4000
```

CI: `deploy.yml` builds on PRs and deploys `main` to GitHub Pages; `broken-links.yml` and `broken-links-site.yml` check links; `prettier.yml` checks formatting.

Before finishing, check: `/`, `/publications/`, `/research/`, `/teaching/`, `/cv/` and `/news/` render; Philip Hierhager is emphasized in author lists; the homepage shows three News items and about three selected papers; no demo/template content (Einstein, al-folio examples) is reintroduced.

## 14. Guardrails

Never invent biographical facts, publication metadata, awards, talks, affiliations or teaching roles. Never infer acceptance. Never copy content about another person with a similar name without identity verification. Never turn the site into a blog, create one page per paper by default, add generic SEO filler, or remove working academic content just to simplify code.
