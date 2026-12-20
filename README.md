# brigitkh.studio

Static portfolio site for Brigit.KH.Studio, hosted on GitHub Pages.

- Edit text and project list in `tools/content.json`, then run `python3 tools/build.py` to regenerate the HTML.
- Images live in `assets/img/<project-slug>/` as `NN-800.webp` / `NN-1600.webp` (GIFs as `NN.mp4`); `tools/images.json` lists them.
- For a preview under a sub-path (e.g. `username.github.io/brigitkh-studio-site/`), build with `BASE=/brigitkh-studio-site python3 tools/build.py`. For the real domain, build with no `BASE`.
