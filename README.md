# Portfolio

Matthew Lucas's portfolio site: a home page, an About page and one page per project under `content/work/`. Hugo builds it from `content/` with the templates in `layouts/` and one stylesheet, `assets/site.css`. There is no theme and no client-side framework; the only script is the light and dark switch in `layouts/_default/baseof.html`.

## Build it

Hugo 0.169.0, run through uv so nothing is installed:

```sh
uvx --from hugo==0.169.0 hugo server            # live preview on http://localhost:1313
uvx --from hugo==0.169.0 hugo --destination public --baseURL <address>
```

`hugo.toml` sets `relativeURLs`, so one build works at a domain's root or under a subfolder. The address of a build goes on the command line and never into a file here.

## Add a project page

Copy a page in `content/work/` and change its front matter: `title`, `summary` (the card's line on the home page), `weight` (the order on the home page, lowest first) and `tags`. The body is Markdown; a `##` heading starts a section.

## Checks

`.forgejo/workflows/build.yaml` runs on every push and pull request, and a red check stops a deploy:

1. **Secret scan**: gitleaks over the whole history.
2. **House words**: `scripts/house-words.py` fails when a file, a path or a commit message holds a term from a private list of words kept out of this repo. The job reads the list with the `CI_TOKEN` secret from the repo and path in the variables `HOUSE_WORDS_REPO` and `HOUSE_WORDS_PATH`, and prints only a term's number. To run it before a push, point `HOUSE_WORDS_FILE` at a copy of the list: `HOUSE_WORDS_FILE=<path> python3 scripts/house-words.py`.
3. **Build**: Hugo builds the site, and the job checks that `public/index.html` exists.
4. **Lighthouse**: the job serves `public/` on the runner and runs Lighthouse on the home page in Playwright's Chromium. Both tools are pinned to exact versions in `package-lock.json`. `scripts/lighthouse-scores.py` prints the Lighthouse version and the performance and accessibility scores, and fails when either is under 95.
