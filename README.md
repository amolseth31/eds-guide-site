# eds-guide-site

A content-rich Edge Delivery Services (EDS) site authored in da.live. It explains: own-repo setup with Bring Your Own Git, building a site, search, languages, metadata, stale-page cleanup, Content Fragments, assets, admin tools and an FAQ.

All names are placeholders: `example-org`, `example-site`, `www.example.com`.

## What is in here
- `blocks/` – `hero`, `cards`, `columns`, `header`, `footer`, `fragment`, plus new `search`, `accordion`, `steps`, `callout`
- `scripts/scripts.js` – adds Section Metadata handling (`style` value becomes a section class)
- `styles/styles.css` – adds `highlight` and `hero` section styles
- `helix-query.yaml` – query index for the search block
- `content/` – 13 page sources in da.live HTML format (home, 9 guides, FAQ, nav, footer)
- `tools/gen_content.py` – regenerates `content/` · `tools/push-to-da.mjs` – uploads it to da.live

## Setup
1. Create your own repo, copy these files in without `.git`, then `npm install` and `npm run lint`.
2. Push, and connect the repo to your site (see `content/starter-code.html`, or the Bring Your Own Git steps in the starter README).
3. Check `https://main--example-site--example-org.aem.page/scripts/aem.js` loads.

## Create the pages in da.live
Two options:
- **By hand:** in da.live create each document with the same name as the file in `content/` (`index`, `nav`, `footer`, `starter-code`, ...), open it in the editor, and paste the content from the matching file.
- **By script:** `DA_TOKEN=<your-auth-token> node tools/push-to-da.mjs <org> <site>` uploads every file to `https://admin.da.live/source/<org>/<site>/<name>.html`. Add `--preview` (and `ADMIN_TOKEN=<your-auth-token>`) to preview them too.

Then preview and publish with the Sidekick. After publishing, `/query-index.json` fills and the home-page search works.

## Checks done
`npm run lint` passes. Pages were rendered locally with the blocks (no console errors). Not tested: upload to a real da.live org, or a real Edge Delivery deployment.


## Guide template and blocks (added)

Pages with metadata `template: guide` get an automatic hero (`article-header`), a sticky "On this page" list (`toc`),
a reading-progress bar, copy buttons on code blocks and a "More guides" footer (`blog-list`).

| Block | Use |
|---|---|
| `article-header` | Added automatically on guide pages |
| `toc` | Added automatically, built from h2 headings |
| `figure` | Screenshot with caption and click-to-zoom |
| `tabs` | Rows of label + content (for example macOS / Windows) |
| `blog-list` | Search and category filter over `/query-index.json` |
| `steps`, `callout`, `accordion`, `search` | Content helpers |

Guide metadata: `title`, `description`, `image`, `template=guide`, `category`, `order`.
Content lives in `content/` (generated from `content-src/` bodies imported from the Word guides). Regenerate with `python3 tools/gen_content.py`; import a Word guide with `python3 tools/import_docx.py <file.docx> <slug>`; push with `node tools/push-to-da.mjs <org> <site> --preview`.
Screenshots are in `images/<guide>/` and thumbnails in `images/thumbs/`.

## Blog

- Page: `/en/blogs`. Each post is one **Blog** block with these rows: title, text or idea, image or video (`.mp4` link or YouTube link), author, priority.
- **Author row:** picture, then name, designation and date, each on its own line. The designation also shows on the home page slider.
- **Priority row (optional):** a whole number from 1 to 5. The home page **Blog Slider** shows only posts that have a priority, lowest number first. Posts without a priority stay on the blog page but are not in the slider.
- To add a post, copy a Blog block on the page in da.live, then edit its rows. On the blog page, posts appear in page order.
- Each slider card opens `/en/blogs#<post-title-slug>`, which scrolls to and highlights that post.
- German and Chinese pages link to the English blog page until a translated `/de/blogs` or `/zh/blogs` exists.

## UI layer and dark mode

`styles/ui.css` adds design tokens, gradient hero banners, card and callout polish, scroll reveal and a full dark theme (`html[data-theme='dark']`). `scripts/ui.js` handles the theme, reveal-on-scroll, back-to-top button and reading progress bar. The header toggle (`blocks/header/theme-toggle.js`) remembers the choice and follows the system setting on first visit. Reduced-motion users get no animation.

## AI assistant (no API key)

`scripts/assistant.js` is a free in-browser guide bot. It ranks pages from the query index, fetches the best matches as `.plain.html`, and returns the most relevant passages with a link to the source. It never invents text. `scripts/chat.js` is the chat panel (opened from the "Ask AI" button), with suggested questions and a page summary. Guide pages get "Summarize this page" and "Ask AI about this page" buttons, and the home page has the `ai-finder` block. To use a real LLM later, replace `answer()` in `assistant.js` with a call to your own proxy; the UI stays the same.

## Official AEM docs in the assistant

Run `node tools/fetch-aem-docs.mjs` on a machine with internet access. It crawls https://www.aem.live/docs/ and the `/developer/` pages it links to, and writes short excerpts to `data/aem-docs.json`. Commit and push that file. The assistant (`scripts/docsearch.js`) then adds "From the official AEM docs" passages and links to its answers. No pages are created. Re-run the script when you want fresh content.

## Batch 2 guides (launch and build)

Eight guides: go-live checklist, CDN setup, push invalidation, staging, placeholders, spreadsheets as JSON, custom headers and the Sidekick. They are written in `tools/gen_batch2.py` (run by `gen_content.py`). Screenshots are mock-ups with dummy data, rendered by `python3 tools/figs_batch2.py` into `images/batch2/`.

## Assistant: guides first, then Adobe's docs

Questions that ask how to do something get step-by-step sections from our guides, then passages from Adobe's docs, then a list of links (our guides first, Adobe second). Adobe's site does not allow other sites to read it from the browser, so its docs are saved with the site: `data/aem-docs-map.json` (official pages and keywords, always used) and `data/aem-docs.json` (page text). Fill the second file with `node tools/fetch-aem-docs.mjs`, or let `.github/workflows/refresh-aem-docs.yml` do it every Monday (run it once by hand from the Actions tab).
