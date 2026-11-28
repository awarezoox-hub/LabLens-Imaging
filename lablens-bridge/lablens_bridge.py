#!/usr/bin/env python3
"""
LabLens Imaging Bridge  (BHIS)
------------------------------
Runs on one PC in the hospital. It does two jobs:

 1. Listens on the network as a DICOM "storage" receiver, so the X-ray, ultrasound, CT and MRI machines
    can send their studies to it (the machine's "Send to PACS" / "DICOM export" button). Any brand works.
 2. Serves the LabLens Imaging web app and the received studies to browsers, so staff open
    http://<this-pc>:8080 and see the studies appear.

Studies that arrive in a compression the browser app cannot read (JPEG 2000, JPEG-LS, deflated) are
converted to standard uncompressed DICOM automatically. Everything stays on the hospital network.

Usage example (see SETUP-BRIDGE.md):
    python lablens_bridge.py --aet LABLENS --dicom-port 11112 --http-port 8080 --data D:\\lablens-data
"""
import argparse, json, logging, os, re, sys, threading, time, hmac, hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, unquote

import pydicom
from pydicom.uid import ExplicitVRLittleEndian
from pynetdicom import AE, evt, AllStoragePresentationContexts, ALL_TRANSFER_SYNTAXES
from pynetdicom.sop_class import Verification

log = logging.getLogger('bridge')
NEEDS_CONVERT = {
    '1.2.840.10008.1.2.4.90', '1.2.840.10008.1.2.4.91',          # JPEG 2000
    '1.2.840.10008.1.2.4.80', '1.2.840.10008.1.2.4.81',          # JPEG-LS
    '1.2.840.10008.1.2.1.99',                                    # deflated
    '1.2.840.10008.1.2.4.51',                                    # 12-bit JPEG
}
SAFE = re.compile(r'[^A-Za-z0-9._-]')


def safe(s):
    return SAFE.sub('_', str(s))[:80] or 'unknown'


class Store:
    def __init__(self, root):
        self.root = os.path.abspath(root)
        os.makedirs(self.root, exist_ok=True)
        self.lock = threading.Lock()

    def save(self, ds, file_meta):
        ds.file_meta = file_meta
        study = safe(ds.get('StudyInstanceUID', 'no-study'))
        sop = safe(ds.get('SOPInstanceUID', str(time.time())))
        folder = os.path.join(self.root, study)
        os.makedirs(folder, exist_ok=True)
        ts = str(file_meta.TransferSyntaxUID)
        note = ''
        if ts in NEEDS_CONVERT and 'PixelData' in ds:
            try:
                ds.decompress()
                ds.file_meta.TransferSyntaxUID = ExplicitVRLittleEndian
                note = ' (converted from %s)' % ts
            except Exception as e:                                # keep the original so nothing is lost
                log.warning('Could not convert %s: %s. Stored as received.', ts, e)
        path = os.path.join(folder, sop + '.dcm')
        ds.save_as(path, enforce_file_format=True)
        log.info('Stored %s %s %s%s', ds.get('Modality', '?'), ds.get('PatientID', '?'), sop[-12:], note)
        return path

    def list(self):
        out = []
        with self.lock:
            for study in sorted(os.listdir(self.root)):
                d = os.path.join(self.root, study)
                if not os.path.isdir(d):
                    continue
                files = sorted(f for f in os.listdir(d) if f.endswith('.dcm'))
                if not files:
                    continue
                meta = os.path.join(d, '.meta.json')
                info = None
                if os.path.exists(meta):
                    try:
                        info = json.load(open(meta))
                        if info.get('n') != len(files):
                            info = None
                    except Exception:
                        info = None
                if info is None:
                    try:
                        ds = pydicom.dcmread(os.path.join(d, files[0]), stop_before_pixels=True)
                        info = {'patient': str(ds.get('PatientName', '')).replace('^', ' '), 'id': str(ds.get('PatientID', '')),
                                'modality': str(ds.get('Modality', '')), 'date': str(ds.get('StudyDate', '')), 'desc': str(ds.get('StudyDescription', '')),
                                'n': len(files)}
                        json.dump(info, open(meta, 'w'))
                    except Exception:
                        info = {'patient': '?', 'id': '', 'modality': '', 'date': '', 'desc': '', 'n': len(files)}
                info = dict(info); info.update({'study': study, 'files': files, 'mtime': max(os.path.getmtime(os.path.join(d, f)) for f in files)})
                out.append(info)
        out.sort(key=lambda x: -x['mtime'])
        return out


def make_handler(store, webroot, pin):
    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=webroot, **k)

        def log_message(self, fmt, *args):
            log.debug('http ' + fmt, *args)

        def _auth(self):
            if not pin:
                return True
            got = self.headers.get('X-Pin', '')
            return hmac.compare_digest(got.encode(), pin.encode())

        def _json(self, obj, code=200):
            b = json.dumps(obj).encode()
            self.send_response(code); self.send_header('Content-Type', 'application/json'); self.send_header('Content-Length', str(len(b)))
            self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)

        def do_GET(self):
            u = urlparse(self.path)
            if u.path == '/api/ping':
                return self._json({'ok': True, 'pin': bool(pin), 'name': 'LabLens Imaging Bridge'})
            if u.path.startswith('/api/') or u.path.startswith('/files/'):
                if not self._auth():
                    return self._json({'error': 'pin'}, 401)
                if u.path == '/api/list':
                    return self._json(store.list())
                m = re.match(r'^/files/([A-Za-z0-9._-]+)/([A-Za-z0-9._-]+\.dcm)$', unquote(u.path))
                if m:
                    p = os.path.join(store.root, m.group(1), m.group(2))
                    if os.path.isfile(p):
                        data = open(p, 'rb').read()
                        self.send_response(200); self.send_header('Content-Type', 'application/dicom'); self.send_header('Content-Length', str(len(data)))
                        self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(data); return
                return self._json({'error': 'not found'}, 404)
            return super().do_GET()
    return H


def main():
    ap = argparse.ArgumentParser(description='LabLens Imaging Bridge: receives DICOM from imaging machines and serves the LabLens Imaging app.')
    ap.add_argument('--aet', default='LABLENS', help='DICOM name (AE title) of this receiver. Machines send to this name. Default LABLENS')
    ap.add_argument('--dicom-port', type=int, default=11112, help='DICOM port the machines send to. Default 11112')
    ap.add_argument('--http-port', type=int, default=8080, help='Web port for the browser app. Default 8080')
    ap.add_argument('--data', default='received', help='Folder where received studies are kept')
    ap.add_argument('--web', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'web'), help='Folder holding index.html, sw.js etc.')
    ap.add_argument('--lan', action='store_true', help='Let other computers on the network open the web app (requires --pin)')
    ap.add_argument('--pin', default='', help='Access PIN required by the web app (needed with --lan)')
    ap.add_argument('--allow', default='', help='Comma-separated machine AE titles allowed to send. Empty = any (recommended to set)')
    ap.add_argument('--keep-days', type=int, default=0, help='Delete studies older than this many days (0 = keep)')
    ap.add_argument('--verbose', action='store_true')
    a = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if a.verbose else logging.INFO, format='%(asctime)s %(message)s', datefmt='%H:%M:%S')
    if a.lan and not a.pin:
        sys.exit('Refusing to open the web app to the network without --pin. Add --pin 123456 (choose your own).')
    store = Store(a.data)
    allow = {x.strip() for x in a.allow.split(',') if x.strip()}

    def on_store(event):
        try:
            store.save(event.dataset, event.file_meta)
            return 0x0000
        except Exception as e:
            log.error('Store failed: %s', e)
            return 0xC001

    def on_assoc(event):
        who = event.assoc.requestor.ae_title.strip()
        addr = event.assoc.requestor.address
        log.info('Connection from %s (%s)', who, addr)

    def acse_check(event):
        pass

    ae = AE(ae_title=a.aet)
    ae.supported_contexts = []
    ae.add_supported_context(Verification, ALL_TRANSFER_SYNTAXES)
    for cx in AllStoragePresentationContexts:
        ae.add_supported_context(cx.abstract_syntax, ALL_TRANSFER_SYNTAXES)
    ae.maximum_pdu_size = 0
    if allow:
        ae.require_calling_aet = sorted(allow)
    handlers = [(evt.EVT_C_STORE, on_store), (evt.EVT_CONN_OPEN, on_assoc)]
    ae.start_server(('0.0.0.0', a.dicom_port), block=False, evt_handlers=handlers)
    log.info('DICOM receiver ready: AE title %s, port %d', a.aet, a.dicom_port)

    host = '0.0.0.0' if a.lan else '127.0.0.1'
    httpd = ThreadingHTTPServer((host, a.http_port), make_handler(store, a.web, a.pin))
    log.info('Web app: http://%s:%d  (%s)', 'localhost' if not a.lan else '<this-PC-address>', a.http_port, 'PIN required' if a.pin else 'this PC only')
    log.info('Studies are stored in %s. Press Ctrl+C to stop.', store.root)

    def cleaner():
        while a.keep_days > 0:
            cutoff = time.time() - a.keep_days * 86400
            for s in os.listdir(store.root):
                d = os.path.join(store.root, s)
                if os.path.isdir(d) and all(os.path.getmtime(os.path.join(d, f)) < cutoff for f in os.listdir(d)):
                    for f in os.listdir(d):
                        os.remove(os.path.join(d, f))
                    os.rmdir(d); log.info('Removed old study %s', s)
            time.sleep(3600)
    threading.Thread(target=cleaner, daemon=True).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        ae.shutdown(); httpd.server_close()


if __name__ == '__main__':
    main()
