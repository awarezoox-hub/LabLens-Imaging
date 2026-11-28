# LabLens Imaging Bridge: setup guide (for the hospital IT person)

The bridge is a small program for **one PC** in the hospital. It receives images sent by the X-ray,
ultrasound, CT and MRI machines and shows them in LabLens Imaging. Nothing leaves the hospital network.

## 1. Install (once)
1. Install **Python 3.10 or newer** from python.org (tick "Add Python to PATH").
2. Open this folder, then open a command window here and run:
   `pip install -r requirements.txt`
3. Double-click **START-BRIDGE.bat** (Windows) or run `./start-bridge.sh` (Linux/Mac).
   Edit the PIN in that file first (the `--pin 123456` part). Keep the window open while in use.

You should see: "DICOM receiver ready: AE title LABLENS, port 11112".

## 2. Tell each machine where to send
On every machine, add a new DICOM destination ("DICOM node" / "Send to PACS" / "Network export"):

| Setting | Value |
|---|---|
| AE Title | `LABLENS` |
| IP address | the bridge PC's address (run `ipconfig` on it) |
| Port | `11112` |

Give the bridge PC a **fixed IP address** (ask your network person). Allow ports **11112** and **8080**
through the Windows firewall. After setting it up, use the machine's "Verify / Echo" button. It should succeed.
Then send a study from the machine's patient list ("Send" / "Export" to LABLENS).

## 3. Open the viewer
On the bridge PC open `http://localhost:8080`. On other PCs, tablets or phones on the same Wi-Fi/LAN open
`http://<bridge-PC-address>:8080` and enter the PIN. Under "Received from the machines" press **Load** on a study.

## Works with any brand
The machines all use the standard DICOM protocol, so GE, Siemens, Philips, Canon, Fujifilm, Carestream, Mindray and
others all connect the same way. Studies stored with JPEG 2000 or JPEG-LS compression are converted automatically.

## Good practice
* Install on a PC that stays on, with a UPS, and back up the data folder (default: `lablens-data` in the user folder).
* Only machines you list can send if you add `--allow CT_SCANNER,XRAY1` (their AE titles).
* Do not expose the bridge to the internet. Use it on the hospital network only. Always set a PIN when using `--lan`.
* Use `--keep-days 30` to delete studies after 30 days so the disk does not fill up. Your PACS or the machine keeps the permanent copy.

## Troubleshooting
| Problem | Check |
|---|---|
| Machine says "association rejected" | The AE title, IP and port on the machine must match exactly; check the firewall. |
| Study sent but not listed | Press Refresh. Look at the bridge window for an error line. |
| Image will not open | Note the message shown under the image and contact BHIS support. |
