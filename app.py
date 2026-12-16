import os
from flask import Flask, request, redirect, url_for, render_template_string
from supabase import create_client

app = Flask(__name__)
url = os.environ.get("SUPABASE_URL", "")
key = os.environ.get("SUPABASE_KEY", "")
sb = create_client(url, key) if url and key else None

HTML = """
<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Discurso 17 - Bosquejo y Aplicaciones</title>
  <style>
    body { font-family: sans-serif; max-width: 900px; margin: 20px auto; padding: 0 15px; color: #222; line-height: 1.5; }
    .header { background: #1e3a8a; color: white; padding: 16px; border-radius: 8px; margin-bottom: 18px; }
    .card { border: 1px solid #cbd5e1; border-left: 6px solid #2563eb; padding: 14px; margin-bottom: 14px; border-radius: 6px; background: #fff; }
    .pill { background: #dbeafe; color: #1e40af; padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: bold; }
    .highlight { background: #fef08a; padding: 6px 10px; border-radius: 4px; font-weight: bold; margin: 8px 0; }
    .app-box { background: #ecfdf5; border: 1px solid #a7f3d0; padding: 8px 12px; border-radius: 5px; margin-top: 8px; }
    .bible { color: #b91c1c; font-weight: bold; font-size: 14px; }
    input, textarea { width: 100%; padding: 7px; margin: 4px 0 8px; border: 1px solid #94a3b8; border-radius: 4px; box-sizing: border-box; }
    button { background: #1d4ed8; color: white; border: none; padding: 8px 14px; border-radius: 5px; cursor: pointer; }
  </style>
</head>
<body>
  <div class="header">
    <h2 style="margin:0;">Discurso 17: Demos gloria a Dios con todo lo que tenemos</h2>
    <p style="margin:5px 0 0;font-size:14px;">Duración total: {{ total_min }} minutos | Bosquejo S-34-S 17</p>
  </div>

  <form method="get" style="margin-bottom:16px;display:flex;gap:8px;">
    <input name="q" value="{{q}}" placeholder="Buscar texto bíblico, punto clave o aplicación..." style="margin:0;">
    <button type="submit">Filtrar</button>
  </form>

  {% for b in bloques %}
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;">
        <strong style="font-size:16px;">{{ b.orden }}. {{ b.seccion }}</strong>
        <span class="pill">{{ b.minutos }} mins.</span>
      </div>
      <div class="highlight">Punto sobresaliente: {{ b.punto_sobresaliente }}</div>
      {% if b.texto_biblico %}
        <div class="bible">Textos bíblicos: {{ b.texto_biblico }}</div>
      {% endif %}
      <div class="app-box">
        <strong>Aplicación en la congregación:</strong> {{ b.aplicacion_congregacion }}
      </div>
      {% if b.notas_orador %}
        <p style="font-size:13px;color:#475569;margin:8px 0 0;"><em>Nota del orador: {{ b.notas_orador }}</em></p>
      {% endif %}
    </div>
  {% endfor %}

  <details style="margin-top:24px;background:#f8fafc;padding:14px;border:1px solid #cbd5e1;border-radius:6px;">
    <summary style="cursor:pointer;font-weight:bold;">+ Agregar nuevo bloque o ilustración local</summary>
    <form method="post" action="{{ url_for('agregar') }}" style="margin-top:10px;">
      <input type="number" name="orden" placeholder="Orden (ej. 7)" required>
      <input name="seccion" placeholder="Título de sección" required>
      <input type="number" name="minutos" placeholder="Minutos (ej. 3)" required>
      <input name="punto_sobresaliente" placeholder="Idea principal resaltada" required>
      <input name="texto_biblico" placeholder="Textos bíblicos (ej. Salmo 96:7, 8)">
      <textarea name="aplicacion_congregacion" rows="2" placeholder="Aplicación práctica para tu congregación" required></textarea>
      <textarea name="notas_orador" rows="2" placeholder="Ilustración o nota adicional"></textarea>
      <button type="submit">Guardar bloque</button>
    </form>
  </details>
</body>
</html>
"""

@app.route("/")
def index():
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    q = request.args.get("q", "").strip()
    query = sb.table("discursos_bosquejo").select("*").order("orden")
    if q:
        query = query.or_(f"seccion.ilike.%{q}%,punto_sobresaliente.ilike.%{q}%,aplicacion_congregacion.ilike.%{q}%,texto_biblico.ilike.%{q}%")
    bloques = query.execute().data
    total_min = sum(b.get("minutos", 0) for b in bloques)
    return render_template_string(HTML, bloques=bloques, q=q, total_min=total_min)

@app.route("/agregar", methods=["POST"])
def agregar():
    sb.table("discursos_bosquejo").insert({
        "orden": int(request.form.get("orden", 1)),
        "seccion": request.form.get("seccion", "").strip(),
        "minutos": int(request.form.get("minutos", 5)),
        "punto_sobresaliente": request.form.get("punto_sobresaliente", "").strip(),
        "texto_biblico": request.form.get("texto_biblico", "").strip(),
        "aplicacion_congregacion": request.form.get("aplicacion_congregacion", "").strip(),
        "notas_orador": request.form.get("notas_orador", "").strip(),
    }).execute()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
