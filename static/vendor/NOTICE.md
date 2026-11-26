# Packaged interface dependencies

These pinned browser assets are served locally. Project design and application code remain in `static/app/` and the Django templates.

| Asset | Version | Source | Licence |
|---|---|---|---|
| HTMX | 1.9.12 | https://github.com/bigskysoftware/htmx | 0BSD |
| MapLibre GL JS | 5.5.0 | https://github.com/maplibre/maplibre-gl-js | BSD-3-Clause |
| EasyMDE | 2.20.0 | https://github.com/Ionaru/easy-markdown-editor | MIT |
| Font Awesome | 4.7.0 | https://fontawesome.com/v4/license/ | CSS MIT; font SIL OFL 1.1 |
| Geist | Google Fonts distribution | https://github.com/vercel/geist-font | SIL OFL 1.1, in `static/fonts/OFL.txt` |

The Font Awesome stylesheet's font source points to the packaged WOFF2 file. EasyMDE automatic font downloads are disabled. Map imagery remains a network resource, with attribution displayed in the map; lists and record details remain usable when imagery is unavailable.

Tailwind CSS 3.4.17 (MIT) is a development-only build dependency, pinned in `package-lock.json`. Rebuild the committed utility stylesheet with `npm ci --ignore-scripts` followed by `npm run build:css`.
