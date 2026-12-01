# Publishing LabLens Imaging (GitHub Pages, no command line)

Keep it **separate from LabLens** so each app has its own address and offline cache.

1. On GitHub create a **new repository**, for example `lablens-imaging` (public).
2. Click **Add file → Upload files**. Drag in: `index.html`, `manifest.json`, `sw.js`, `icon-192.png`, `icon-512.png`, `icon-maskable-512.png`. Commit.
3. **Settings → Pages → Deploy from a branch → main → / (root) → Save.**
4. After a minute your app is at `https://<your-name>.github.io/lablens-imaging/`.
5. **Licensing:** copy the same `licence-key.json` you use for LabLens into this repository. Make each customer's code in the **new licence-generator.html**: choose the **Product** (LabLens, LabLens Imaging, or LabLens Imaging + Bridge) and the **Type** (Personal or Business). A LabLens code will not open LabLens Imaging, and an Imaging code will not open LabLens. Codes you already issued for LabLens keep working in LabLens.
6. To update later: upload the new `index.html` and `sw.js`, then change the version number inside `sw.js`
   (for example `lablensimg-v1.7.1`) so phones and PCs fetch the update.

**Sales reminder:** imaging software is more sensitive than lab explanations. Before selling, have a radiologist test it with real studies from your
target machines, check the report wording, and confirm the regulatory position (NAFDAC medical-device guidance, MDCN rules for who may report).
Sell it as a *viewer and reporting aid*, never as an automatic diagnostic reader.

## What is new in version 1.7

- **More image types:** JPEG 2000, JPEG-LS, deflated and 12-bit JPEG now open, as well as everything before. (12-bit JPEG could not be tested with a real file; test with your machine before selling.)
- **3D / MPR tab:** stacked CT or MRI shows as three flat planes with a cross-hair, thick slabs (MIP, average, MinIP) and a 3D view (bone, soft tissue, vessels, lung, X-ray, MIP) you can rotate, trim and zoom. Needs at least 8 slices of the same series.
- **Compare tab:** two studies side by side with linked scrolling, zoom and contrast; warns when the patient IDs differ.
- **Report tab:** your **letterhead** (name, address, phone, logo, stored on that device), **electronic sign-off** (typed name, optional drawn signature, time stamp, verification code, locks the report) and **Send to patient record** when opened from the EHMS.

## Using it with the BHIS EHMS (hospital system)

The EHMS now carries a copy of this viewer at `/viewer/`. On any imaging request a button **Open in LabLens viewer** opens it linked to that request. The radiologist loads the images, reports, signs, and presses **Send to patient record**. The findings and impression go into the request, which becomes *Reported* (and is charged once, as before). The viewer warns if the patient on the images does not match the request. Images are not stored in the EHMS; only the report text is sent.
