# Value4Farm Map

A single-page map of Value4Farm audit results across Europe. It is a static site: `index.html`, the `data/` folder and the `assets/` folder. There is nothing to build.

## Run it on your computer

```bash
python3 -m http.server 8000
```

Then open http://localhost:8000. Opening `index.html` directly from the file system does not work, because the browser blocks loading the data files.

## Deploy on Render

1. Put this folder in a GitHub repository.
2. In Render, choose **New → Blueprint** and pick that repository. Render reads `render.yaml` and creates a static site called `value4farm-map`.
3. Render gives a link like `https://value4farm-map.onrender.com` to share. Every push to the repository redeploys the site.

## Rebuild the data

`build_data.py` rebuilds `data/records.json` and `data/audits.json` from the unzipped V4F data folder:

```bash
python3 -I build_data.py <unzipped V4F folder> data
```
