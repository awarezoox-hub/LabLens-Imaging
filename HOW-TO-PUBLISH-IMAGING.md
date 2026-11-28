# Publishing LabLens Imaging (GitHub Pages, no command line)

Keep it **separate from LabLens** so each app has its own address and offline cache.

1. On GitHub create a **new repository**, for example `lablens-imaging` (public).
2. Click **Add file → Upload files**. Drag in: `index.html`, `manifest.json`, `sw.js`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`. Commit.
3. **Settings → Pages → Deploy from a branch → main → / (root) → Save.**
4. After a minute your app is at `https://<your-name>.github.io/lablens-imaging/`.
5. **Licensing:** copy the same `licence-key.json` you use for LabLens into this repository. Make each customer's code in the **new licence-generator.html**: choose the **Product** (LabLens, LabLens Imaging, or LabLens Imaging + Bridge) and the **Type** (Personal or Business). A LabLens code will not open LabLens Imaging, and an Imaging code will not open LabLens. Codes you already issued for LabLens keep working in LabLens.
6. To update later: upload the new `index.html` and `sw.js`, then change the version number inside `sw.js`
   (for example `lablensimg-v1.0.1`) so phones and PCs fetch the update.

**Sales reminder:** imaging software is more sensitive than lab explanations. Before selling, have a radiologist test it with real studies from your
target machines, check the report wording, and confirm the regulatory position (NAFDAC medical-device guidance, MDCN rules for who may report).
Sell it as a *viewer and reporting aid*, never as an automatic diagnostic reader.
