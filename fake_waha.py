#!/usr/bin/env python3
"""
Finto server WAHA per provare in locale i messaggi WhatsApp SENZA mandare nulla davvero.

Si avvia con:            python fake_waha.py
Opzioni (tutte facoltative):
    --port 3999          porta su cui ascolta (default 3999)
    --key test           richiede questa chiave nell'header X-Api-Key, come fa il WAHA vero
    --fail 2             i primi 2 invii rispondono con errore 500 (per provare i tentativi ripetuti)
    --salva-file CARTELLA  dove salvare i PDF ricevuti (default: fake_waha_files)

Ogni messaggio ricevuto viene stampato qui a schermo, esattamente come lo vedrebbe il gruppo.
Usa solo la libreria standard di Python: non serve installare niente.
"""
import argparse
import base64
import json
import os
import sys
import threading
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# Così le emoji si vedono anche nei terminali Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser(description="Finto server WAHA per prove in locale")
    ap.add_argument("--port", type=int, default=3999)
    ap.add_argument("--key", default=None, help="chiave API richiesta nell'header X-Api-Key")
    ap.add_argument("--fail", type=int, default=0, help="i primi N invii falliscono con errore 500")
    ap.add_argument("--salva-file", default="fake_waha_files", help="cartella dove salvare i PDF ricevuti")
    args = ap.parse_args()

    stato = {"ricevuti": 0, "falliti": 0}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):   # niente log HTTP di default, stampo solo i messaggi
            pass

        def _rispondi(self, codice, corpo):
            dati = json.dumps(corpo).encode("utf-8")
            self.send_response(codice)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(dati)))
            self.end_headers()
            self.wfile.write(dati)

        def do_POST(self):
            ora = datetime.now().strftime("%H:%M:%S")
            lunghezza = int(self.headers.get("Content-Length", 0) or 0)
            try:
                dati = json.loads(self.rfile.read(lunghezza) or b"{}")
            except ValueError:
                print(f"[{ora}] ❌ Richiesta con JSON non valido su {self.path}")
                return self._rispondi(400, {"error": "JSON non valido"})

            if args.key and self.headers.get("X-Api-Key") != args.key:
                print(f"[{ora}] ❌ RIFIUTATO (401) su {self.path}: chiave API mancante o errata")
                return self._rispondi(401, {"error": "Unauthorized"})

            if self.path not in ("/api/sendText", "/api/sendFile"):
                print(f"[{ora}] ❓ Endpoint non previsto: {self.path}")
                return self._rispondi(404, {"error": "endpoint non previsto"})

            with lock:
                if stato["falliti"] < args.fail:
                    stato["falliti"] += 1
                    print(f"[{ora}] 💥 Errore simulato {stato['falliti']}/{args.fail} su {self.path} (il programma dovrebbe riprovare)")
                    return self._rispondi(500, {"error": "errore simulato"})
                stato["ricevuti"] += 1
                numero = stato["ricevuti"]

            gruppo = dati.get("chatId", "?")
            sessione = dati.get("session", "?")
            riga = "═" * 64
            print(f"\n{riga}\n#{numero}  [{ora}]  {self.path}  →  {gruppo}  (sessione: {sessione})\n{riga}")

            if self.path == "/api/sendText":
                print(dati.get("text", ""))
            else:
                f = dati.get("file", {})
                nome = os.path.basename(f.get("filename") or "file.bin")
                contenuto = base64.b64decode(f.get("data", "") or b"")
                os.makedirs(args.salva_file, exist_ok=True)
                percorso = os.path.join(args.salva_file, nome)
                with open(percorso, "wb") as out:
                    out.write(contenuto)
                print(f"📎 File: {nome}  ({f.get('mimetype', '?')}, {len(contenuto)} byte)")
                if dati.get("caption"):
                    print(f"Didascalia: {dati['caption']}")
                print(f"Salvato in: {percorso}")
            print(riga, flush=True)
            return self._rispondi(201, {"id": f"finto_{numero}", "ack": 1})

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    url = f"http://127.0.0.1:{args.port}"
    print(f"Finto server WAHA in ascolto su {url}  (CTRL+C per fermarlo)")
    print("Nei messaggi qui sotto vedrai tutto quello che il programma invierebbe nel gruppo.\n")
    print("Per usarlo, nel terminale dove avvii il programma imposta (PowerShell):")
    print(f'   $env:WAHA_URL="{url}"; $env:WAHA_API_KEY="{args.key or "test"}"; $env:WHATSAPP_CHAT_ID="prova@g.us"')
    print("oppure (Linux / Mac / Git Bash):")
    print(f'   export WAHA_URL="{url}" WAHA_API_KEY="{args.key or "test"}" WHATSAPP_CHAT_ID="prova@g.us"\n')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print(f"\nFermato. Messaggi ricevuti: {stato['ricevuti']}")


if __name__ == "__main__":
    main()
