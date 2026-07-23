"""Générateur de QR codes — application web Flask.

Génère des QR codes (texte, URL, Wi-Fi, email, téléphone, SMS) avec
couleurs, taille et niveau de correction personnalisables. Export PNG / SVG.
"""
from __future__ import annotations

from io import BytesIO

import qrcode
from qrcode.constants import (
    ERROR_CORRECT_L,
    ERROR_CORRECT_M,
    ERROR_CORRECT_Q,
    ERROR_CORRECT_H,
)
from qrcode.image.svg import SvgPathImage
from flask import Flask, request, send_file, render_template_string

app = Flask(__name__)

ERROR_LEVELS = {"L": ERROR_CORRECT_L, "M": ERROR_CORRECT_M, "Q": ERROR_CORRECT_Q, "H": ERROR_CORRECT_H}


def build_payload(data: dict) -> str:
    """Construit la donnée encodée dans le QR selon le type choisi."""
    kind = (data.get("type") or "text").lower()
    g = lambda k: (data.get(k) or "").strip()

    if kind == "url":
        url = g("url")
        if url and not url.startswith(("http://", "https://")):
            url = "https://" + url
        return url
    if kind == "wifi":
        enc = g("encryption") or "WPA"
        ssid = g("ssid")
        pwd = g("password")
        hidden = "true" if data.get("hidden") in ("true", "on", True) else "false"
        return f"WIFI:T:{enc};S:{ssid};P:{pwd};H:{hidden};;"
    if kind == "email":
        addr = g("email")
        subject = g("subject")
        body = g("body")
        params = []
        if subject:
            params.append("subject=" + subject)
        if body:
            params.append("body=" + body)
        query = ("?" + "&".join(params)) if params else ""
        return f"mailto:{addr}{query}"
    if kind == "phone":
        return f"tel:{g('phone')}"
    if kind == "sms":
        return f"SMSTO:{g('phone')}:{g('message')}"
    return g("text")


def generate_qr(payload: str, fg: str, bg: str, box_size: int, border: int, ec: str, fmt: str):
    qr = qrcode.QRCode(
        version=None,
        error_correction=ERROR_LEVELS.get(ec, ERROR_CORRECT_M),
        box_size=box_size,
        border=border,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    buf = BytesIO()

    if fmt == "svg":
        img = qr.make_image(image_factory=SvgPathImage)
        img.save(buf)
        svg = buf.getvalue().decode("utf-8")
        # Colorisation basique du SVG
        svg = svg.replace('fill:#000000', f'fill:{fg}').replace('fill:#000', f'fill:{fg}')
        out = BytesIO(svg.encode("utf-8"))
        return out, "image/svg+xml", "qr-code.svg"

    img = qr.make_image(fill_color=fg, back_color=bg)
    img.save(buf, format="PNG")
    buf.seek(0)
    return buf, "image/png", "qr-code.png"


@app.post("/generate")
def generate():
    data = request.get_json(silent=True) or request.form.to_dict()
    payload = build_payload(data)
    if not payload:
        return {"error": "Contenu vide"}, 400

    fg = data.get("fg") or "#000000"
    bg = data.get("bg") or "#ffffff"
    try:
        box_size = max(2, min(20, int(data.get("box_size", 10))))
        border = max(1, min(10, int(data.get("border", 2))))
    except (TypeError, ValueError):
        box_size, border = 10, 2
    ec = (data.get("ec") or "M").upper()
    fmt = "svg" if (data.get("format") or "png").lower() == "svg" else "png"

    buf, mime, filename = generate_qr(payload, fg, bg, box_size, border, ec, fmt)
    download = str(data.get("download", "")).lower() in ("1", "true", "on")
    return send_file(buf, mimetype=mime, as_attachment=download, download_name=filename)


@app.get("/")
def index():
    return render_template_string(PAGE)


PAGE = r"""<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Générateur de QR Codes — JOJO.DEV's</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📱</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap" rel="stylesheet">
<style>
  :root{ --bg:#0b1020; --card:#141a2e; --line:#243049; --txt:#e7ecf5; --muted:#8b98b4; --accent:#5b8cff; --accent2:#7c5bff; }
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:'Inter',system-ui,sans-serif;background:radial-gradient(60rem 40rem at 80% -10%,rgba(124,91,255,.18),transparent 60%),radial-gradient(50rem 40rem at 0% 110%,rgba(91,140,255,.15),transparent 60%),var(--bg);color:var(--txt);min-height:100vh}
  header{text-align:center;padding:38px 16px 10px}
  header h1{font-size:1.9rem;font-weight:800;letter-spacing:-.5px}
  header h1 span{background:linear-gradient(120deg,var(--accent),var(--accent2));-webkit-background-clip:text;background-clip:text;color:transparent}
  header p{color:var(--muted);margin-top:6px;font-size:.95rem}
  .wrap{max-width:960px;margin:24px auto;padding:0 16px;display:grid;grid-template-columns:1.1fr .9fr;gap:20px}
  @media(max-width:800px){.wrap{grid-template-columns:1fr}}
  .card{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:22px}
  .types{display:flex;flex-wrap:wrap;gap:8px;margin-bottom:18px}
  .type-btn{padding:8px 14px;border-radius:999px;border:1px solid var(--line);background:transparent;color:var(--muted);font-size:.85rem;font-weight:600;cursor:pointer;transition:.15s}
  .type-btn.active{background:linear-gradient(120deg,var(--accent),var(--accent2));color:#fff;border-color:transparent}
  label{display:block;font-size:.8rem;color:var(--muted);font-weight:600;margin:12px 0 6px}
  input[type=text],input[type=password],input[type=email],input[type=tel],textarea,select{width:100%;padding:11px 13px;border-radius:11px;border:1px solid var(--line);background:#0e1424;color:var(--txt);font-size:.95rem;font-family:inherit}
  textarea{resize:vertical;min-height:64px}
  .row{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  .opt-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-top:6px}
  .color-field{display:flex;align-items:center;gap:8px}
  input[type=color]{width:42px;height:38px;border:1px solid var(--line);border-radius:10px;background:#0e1424;cursor:pointer;padding:2px}
  input[type=range]{width:100%;accent-color:var(--accent)}
  .field{display:none}
  .field.show{display:block}
  .preview{display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}
  .qr-box{background:#fff;border-radius:16px;padding:16px;box-shadow:0 12px 40px rgba(0,0,0,.35);min-height:220px;min-width:220px;display:flex;align-items:center;justify-content:center}
  .qr-box img{max-width:240px;width:100%;display:block}
  .qr-box .empty{color:#9aa4bd;font-size:.85rem;padding:40px}
  .dl{display:flex;gap:10px;margin-top:16px;width:100%}
  .btn{flex:1;padding:12px;border-radius:12px;border:none;font-weight:700;font-size:.9rem;cursor:pointer;color:#fff;background:linear-gradient(120deg,var(--accent),var(--accent2))}
  .btn.ghost{background:transparent;border:1px solid var(--line);color:var(--txt)}
  footer{text-align:center;color:var(--muted);font-size:.8rem;padding:24px}
  footer a{color:var(--accent);text-decoration:none}
</style>
</head>
<body>
  <header>
    <h1>Générateur de <span>QR Codes</span></h1>
    <p>Texte, URL, Wi-Fi, email, téléphone, SMS — personnalisable, export PNG / SVG</p>
  </header>

  <div class="wrap">
    <!-- Formulaire -->
    <div class="card">
      <div class="types" id="types">
        <button class="type-btn active" data-type="text">Texte</button>
        <button class="type-btn" data-type="url">URL</button>
        <button class="type-btn" data-type="wifi">Wi-Fi</button>
        <button class="type-btn" data-type="email">Email</button>
        <button class="type-btn" data-type="phone">Téléphone</button>
        <button class="type-btn" data-type="sms">SMS</button>
      </div>

      <div class="field show" data-for="text">
        <label>Texte</label>
        <textarea id="text" placeholder="Votre texte..."></textarea>
      </div>
      <div class="field" data-for="url">
        <label>Adresse du site</label>
        <input type="text" id="url" placeholder="exemple.com">
      </div>
      <div class="field" data-for="wifi">
        <div class="row">
          <div><label>Réseau (SSID)</label><input type="text" id="ssid" placeholder="MonWiFi"></div>
          <div><label>Sécurité</label>
            <select id="encryption"><option value="WPA">WPA/WPA2</option><option value="WEP">WEP</option><option value="nopass">Aucune</option></select>
          </div>
        </div>
        <label>Mot de passe</label><input type="password" id="password" placeholder="••••••••">
      </div>
      <div class="field" data-for="email">
        <label>Adresse email</label><input type="email" id="email" placeholder="contact@exemple.com">
        <div class="row"><div><label>Sujet</label><input type="text" id="subject" placeholder="(optionnel)"></div>
        <div><label>Message</label><input type="text" id="body" placeholder="(optionnel)"></div></div>
      </div>
      <div class="field" data-for="phone">
        <label>Numéro de téléphone</label><input type="tel" id="phone" placeholder="+229 01 23 45 67 89">
      </div>
      <div class="field" data-for="sms">
        <label>Numéro</label><input type="tel" id="sms_phone" placeholder="+229 01 23 45 67 89">
        <label>Message</label><textarea id="message" placeholder="Votre message..."></textarea>
      </div>

      <div class="opt-grid">
        <div><label>Couleur du QR</label><div class="color-field"><input type="color" id="fg" value="#0b1020"><span id="fgv" style="font-size:.8rem;color:var(--muted)">#0b1020</span></div></div>
        <div><label>Couleur de fond</label><div class="color-field"><input type="color" id="bg" value="#ffffff"><span id="bgv" style="font-size:.8rem;color:var(--muted)">#ffffff</span></div></div>
      </div>
      <div class="opt-grid">
        <div><label>Taille (<span id="szv">10</span>)</label><input type="range" id="box_size" min="4" max="16" value="10"></div>
        <div><label>Correction d'erreur</label>
          <select id="ec"><option value="L">Basse (L)</option><option value="M" selected>Moyenne (M)</option><option value="Q">Élevée (Q)</option><option value="H">Maximale (H)</option></select>
        </div>
      </div>
    </div>

    <!-- Aperçu -->
    <div class="card preview">
      <div class="qr-box" id="qrBox"><div class="empty">Saisis un contenu pour générer ton QR code</div></div>
      <div class="dl">
        <button class="btn" id="dlPng">⬇ PNG</button>
        <button class="btn ghost" id="dlSvg">⬇ SVG</button>
      </div>
    </div>
  </div>

  <footer>Fait par <a href="https://jojo-devs.vercel.app" target="_blank">JOJO.DEV's</a> — Flask + Python</footer>

<script>
  let currentType = 'text';
  const $ = (id) => document.getElementById(id);

  // Type switching
  document.getElementById('types').addEventListener('click', (e) => {
    const b = e.target.closest('.type-btn'); if(!b) return;
    currentType = b.dataset.type;
    document.querySelectorAll('.type-btn').forEach(x => x.classList.toggle('active', x === b));
    document.querySelectorAll('.field').forEach(f => f.classList.toggle('show', f.dataset.for === currentType));
    render();
  });

  // Color labels + size label
  $('fg').addEventListener('input', () => { $('fgv').textContent = $('fg').value; render(); });
  $('bg').addEventListener('input', () => { $('bgv').textContent = $('bg').value; render(); });
  $('box_size').addEventListener('input', () => { $('szv').textContent = $('box_size').value; render(); });
  $('ec').addEventListener('change', render);

  function collect() {
    return {
      type: currentType,
      text: $('text').value, url: $('url').value,
      ssid: $('ssid').value, password: $('password').value, encryption: $('encryption').value,
      email: $('email').value, subject: $('subject').value, body: $('body').value,
      phone: currentType === 'sms' ? $('sms_phone').value : $('phone').value,
      message: $('message').value,
      fg: $('fg').value, bg: $('bg').value, box_size: $('box_size').value, ec: $('ec').value,
    };
  }

  function hasContent(d) {
    const map = { text:'text', url:'url', wifi:'ssid', email:'email', phone:'phone', sms:'phone' };
    return (d[map[d.type]] || '').trim().length > 0;
  }

  let timer, currentBlobData = null;
  ['input','change'].forEach(ev => document.querySelector('.card').addEventListener(ev, render));

  async function render() {
    clearTimeout(timer);
    timer = setTimeout(async () => {
      const d = collect();
      if (!hasContent(d)) {
        $('qrBox').innerHTML = '<div class="empty">Saisis un contenu pour générer ton QR code</div>';
        return;
      }
      const res = await fetch('/generate', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ ...d, format:'png' }) });
      if (!res.ok) return;
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      $('qrBox').innerHTML = '<img src="'+url+'" alt="QR code">';
    }, 250);
  }

  async function download(format) {
    const d = collect();
    if (!hasContent(d)) return;
    const res = await fetch('/generate', { method:'POST', headers:{'Content-Type':'application/json'}, body: JSON.stringify({ ...d, format, download:'1' }) });
    if (!res.ok) return;
    const blob = await res.blob();
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'qr-code.' + format;
    a.click();
  }
  $('dlPng').addEventListener('click', () => download('png'));
  $('dlSvg').addEventListener('click', () => download('svg'));
</script>
</body>
</html>
"""

if __name__ == "__main__":
    app.run(debug=True, port=5001)
