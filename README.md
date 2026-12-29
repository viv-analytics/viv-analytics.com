# viv-analytics.com

Source of the portfolio website, built with [Quarto](https://quarto.org).

## Preview

```
quarto preview
```

In Positron, open `index.qmd` and select **Preview**. No R or Python packages are needed.

## Where things are

| Path | Content |
|---|---|
| `index.qmd`, `includes/hero.html`, `includes/_cards.md`, `includes/_teaser.md` | Home page, data science cards and data engineering teasers |
| `charts/build.py` | Writes the charts of the project pages to `includes/` |
| `robots.txt`, `includes/llms.txt`, `includes/ld/` | Crawler rules, index for AI assistants and structured data. Update the figures here when a project page changes |
| `includes/answers/` | Short answer, key figure and tools of each project. Shown on its card and at the top of its page |
| `projects/*.qmd` | One page per project |
| `theme.scss`, `fonts/` | Colours, layout and self-hosted fonts |
| `images/` | Project charts and favicon |

## Conventions

- Thousands are separated with `'`, for example 12'283. In `.qmd` text, write `\'` to keep it straight.
- When a result changes in a project repository, update its file in `includes/answers/` and its project page.

## Publishing

Every push to `main` builds the site and publishes it to GitHub Pages (`.github/workflows/build.yml`). Pull requests are only built.
