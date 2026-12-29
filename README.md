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
| `index.qmd`, `includes/hero.html`, `includes/_cards.md` | Home page and project cards |
| `projects/*.qmd` | One page per project |
| `theme.scss`, `fonts/` | Colours, layout and self-hosted fonts |
| `images/` | Project charts and favicon |

## Conventions

- Thousands are separated with `'`, for example 12'283. In `.qmd` text, write `\'` to keep it straight.
- When a result changes in a project repository, update its card and its project page.

## Publishing

The workflow in `.github/workflows/build.yml` only checks that the site builds. Publishing is not set up yet.
