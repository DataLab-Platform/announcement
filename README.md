# DataLab Platform announcement banner

This repository publishes the announcement banner shown at the top of the websites of the DataLab Platform projects:

| Site | Fragment |
| --- | --- |
| [DataLab documentation](https://datalab-platform.com/) | `en.html`, `fr.html` |
| [Sigima documentation](https://sigima.readthedocs.io/) | `en.html`, `fr.html` |
| [SigimaX documentation](https://sigimax.readthedocs.io/) | `en.html`, `fr.html` |
| [DataLab-Kernel documentation](https://datalab-kernel.readthedocs.io/) | `en.html` |
| [DataLab plugin catalog](https://datalab-platform.com/plugins/) | `en.html` |

The fragments are published at <https://datalab-platform.com/announcement/en.html> and <https://datalab-platform.com/announcement/fr.html>. Each site loads them in the browser when a page is opened: changing the banner does not require rebuilding or republishing any of these sites.

## Changing the banner

1. Edit `en.html` and `fr.html` (on GitHub: open the file, then click the pencil icon), and commit to `main`.
2. The **Publish announcement** workflow checks the fragments, then publishes them (about one minute). An invalid fragment is not published: the previous banner stays online.
3. Readers see the new banner within 10 minutes (cache duration of GitHub Pages).

To remove the banner, empty both files.

## Rules

- A fragment is a short piece of HTML, not a page: text, links (`<a href="https://...">`), `<b>`, `<strong>`, `<i>`, `<em>`, `<code>`, `<span>` and `<br>`. Other tags (`<script>`, `<style>`, `<img>`...), attributes and comments are refused, since the fragment is inserted in every page of these sites.
- Links are absolute `https://` URLs: the same fragment is shown on every page of every site.
- Both files are filled, or both are empty (no banner): write the French fragment with the English one.
- A fragment has at most 400 characters, so that the banner fits on one or two lines.
- Readers who close the banner do not see any banner for 14 days, even a new one (behavior of the PyData Sphinx theme).

To check the fragments before committing: `python check_fragments.py`.

## How it works

The documentation of each project sets the `announcement` option of the [PyData Sphinx theme](https://pydata-sphinx-theme.readthedocs.io/en/stable/user_guide/announcements.html) to the URL of the fragment in its language, and the plugin catalog loads `en.html` with a few lines of JavaScript. The fragment is fetched when a page is opened; no banner is shown when it is empty or cannot be loaded (e.g. offline). GitHub Pages allows these requests from other websites (`Access-Control-Allow-Origin: *`), such as the documentation hosted on Read the Docs.
