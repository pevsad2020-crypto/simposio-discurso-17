import os
import io
from flask import Flask, request, redirect, url_for, render_template_string, send_file
from supabase import create_client
from docx import Document
from docx.shared import RGBColor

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
  <title>Discurso 17 - Simposio (18 mins.)</title>
  <style>
    body { font-family: sans-serif; max-width: 900px; margin: 20px auto; padding: 0 15px; color: #222; line-height: 1.5; }
    .header { background: #1e3a8a; color: white; padding: 16px; border-radius: 8px; margin-bottom: 14px; display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px; }
    .timer-box { background: #172554; padding: 10px 14px; border-radius: 6px; text-align: center; }
    .timer-display { font-size: 24px; font-weight: bold; font-family: monospace; color: #fde047; }
    .card { border: 1px solid #cbd5e1; border-left: 6px solid #2563eb; padding: 14px; margin-bottom: 14px; border-radius: 6px; background: #fff; }
    .pill { background: #dbeafe; color: #1e40af; padding: 3px 8px; border-radius: 12px; font-size: 12px; font-weight: bold; }
    .highlight { background: #fef08a; padding: 6px 10px; border-radius: 4px; font-weight: bold; margin: 8px 0; }
    .app-box { background: #ecfdf5; border: 1px solid #a7f3d0; padding: 10px 12px; border-radius: 5px; margin-top: 8px; }
    .bible { color: #b91c1c; font-weight: bold; font-size: 14px; }
    input, textarea { width: 100%; padding: 7px; margin: 4px 0 8px; border: 1px solid #94a3b8; border-radius: 4px; box-sizing: border-box; }
    button, .btn { background: #1d4ed8; color: white; border: none; padding: 7px 12px; border-radius: 5px; cursor: pointer; font-size: 13px; text-decoration: none; display: inline-block; }
    button.sec { background: #475569; }
    .btn-word { background: #185abd; white-space: nowrap; }
    button.del { background: #dc2626; padding: 4px 8px; font-size: 12px; }
  </style>
</head>
<body>
  <div class="header">
    <div>
      <h2 style="margin:0;">Discurso 17: Demos gloria a Dios con todo lo que tenemos</h2>
      <p style="margin:5px 0 0;font-size:14px;">Simposio (Orador 1) | Duración total: {{ total_min }} minutos</p>
    </div>
    <div class="timer-box">
      <div class="timer-display" id="timer">00:00</div>
      <div style="margin-top:4px;">
        <button type="button" onclick="iniciarTimer()">Iniciar</button>
        <button type="button" class="sec" onclick="pausarTimer()">Pausar</button>
        <button type="button" class="sec" onclick="reiniciarTimer()">00:00</button>
      </div>
    </div>
  </div>

  <form method="get" style="margin-bottom:16px;display:flex;gap:8px;align-items:center;">
    <input name="q" value="{{q}}" placeholder="Buscar texto bíblico, punto clave o contenido..." style="margin:0;">
    <button type="submit">Filtrar</button>
    <a href="{{ url_for('exportar_word', q=q) }}" class="btn btn-word">Exportar a Word (.docx)</a>
  </form>

  {% for b in bloques %}
    {% set texto_limpio = b.aplicacion_congregacion.replace('MANUSCRITO COMPLETO:', '').strip() %}
    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;">
        <strong style="font-size:16px;">{{ b.orden }}. {{ b.seccion }}</strong>
        <div>
          <span class="pill">{{ b.minutos }} mins.</span>
          <a href="{{ url_for('index', edit=b.id) }}" style="font-size:13px;margin:0 8px;">Editar</a>
          <form method="post" action="{{ url_for('eliminar', item_id=b.id) }}" style="display:inline;" onsubmit="return confirm('¿Eliminar bloque?');">
            <button type="submit" class="del">Eliminar</button>
          </form>
        </div>
      </div>
      <div class="highlight">Punto sobresaliente: {{ b.punto_sobresaliente }}</div>
      {% if b.texto_biblico %}
        <div class="bible">Textos bíblicos: {{ b.texto_biblico }}</div>
      {% endif %}
      <div class="app-box">{{ texto_limpio }}</div>
      {% if b.notas_orador %}
        <p style="font-size:13px;color:#334155;margin:8px 0 0;"><em>{{ b.notas_orador }}</em></p>
      {% endif %}
    </div>
  {% endfor %}

  <div style="margin-top:24px;background:#f8fafc;padding:14px;border:1px solid #cbd5e1;border-radius:6px;">
    <strong>{{ 'Editar bloque #' ~ edit_item.id if edit_item else '+ Agregar nuevo bloque' }}</strong>
    <form method="post" action="{{ url_for('guardar') }}" style="margin-top:10px;">
      {% if edit_item %}<input type="hidden" name="id" value="{{ edit_item.id }}">{% endif %}
      <input type="number" name="orden" value="{{ edit_item.orden if edit_item else '' }}" placeholder="Orden (ej. 5)" required>
      <input name="seccion" value="{{ edit_item.seccion if edit_item else '' }}" placeholder="Título de sección" required>
      <input type="number" name="minutos" value="{{ edit_item.minutos if edit_item else '' }}" placeholder="Minutos (ej. 3)" required>
      <input name="punto_sobresaliente" value="{{ edit_item.punto_sobresaliente if edit_item else '' }}" placeholder="Idea principal resaltada" required>
      <input name="texto_biblico" value="{{ edit_item.texto_biblico if edit_item else '' }}" placeholder="Textos bíblicos (ej. Salmo 96:7, 8)">
      <textarea name="aplicacion_congregacion" rows="4" placeholder="Desarrollo del discurso" required>{{ edit_item.aplicacion_congregacion if edit_item else '' }}</textarea>
      <textarea name="notas_orador" rows="2" placeholder="Aplicación o transición">{{ edit_item.notas_orador if edit_item else '' }}</textarea>
      <button type="submit">{{ 'Actualizar bloque' if edit_item else 'Guardar bloque' }}</button>
      {% if edit_item %}<a href="{{ url_for('index') }}" style="margin-left:10px;font-size:13px;">Cancelar</a>{% endif %}
    </form>
  </div>

  <script>
    let segs = 0, intervalo = null;
    function actualizarVista() {
      let m = String(Math.floor(segs / 60)).padStart(2, '0');
      let s = String(segs % 60).padStart(2, '0');
      const el = document.getElementById('timer');
      el.textContent = m + ':' + s;
      el.style.color = segs >= 1080 ? '#f87171' : (segs >= 960 ? '#fb923c' : '#fde047');
    }
    function iniciarTimer() {
      if (!intervalo) intervalo = setInterval(() => { segs++; actualizarVista(); }, 1000);
    }
    function pausarTimer() { clearInterval(intervalo); intervalo = null; }
    function reiniciarTimer() { pausarTimer(); segs = 0; actualizarVista(); }
  </script>
</body>
</html>
"""

def obtener_bloques(q):
    query = sb.table("discursos_bosquejo").select("*").order("orden")
    if q:
        query = query.or_(f"seccion.ilike.%{q}%,punto_sobresaliente.ilike.%{q}%,aplicacion_congregacion.ilike.%{q}%,texto_biblico.ilike.%{q}%")
    return query.execute().data

@app.route("/")
def index():
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    q = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    edit_item = None
    if edit_id:
        res_edit = sb.table("discursos_bosquejo").select("*").eq("id", edit_id).execute().data
        if res_edit:
            edit_item = res_edit[0]

    bloques = obtener_bloques(q)
    total_min = sum(b.get("minutos", 0) for b in bloques)
    return render_template_string(HTML, bloques=bloques, q=q, total_min=total_min, edit_item=edit_item)

@app.route("/exportar-word")
def exportar_word():
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    q = request.args.get("q", "").strip()
    bloques = obtener_bloques(q)
    total_min = sum(b.get("minutos", 0) for b in bloques)

    doc = Document()
    doc.add_heading("DISCURSO 17: DEMOS GLORIA A DIOS CON TODO LO QUE TENEMOS", level=1)
    doc.add_paragraph(f"Simposio (Orador 1) | Duración total: {total_min} minutos")

    for b in bloques:
        doc.add_heading(f"{b.get('orden', '')}. {b.get('seccion', '')} ({b.get('minutos', '')} mins.)", level=2)
        p_punto = doc.add_paragraph()
        run_p = p_punto.add_run(f"Punto sobresaliente: {b.get('punto_sobresaliente', '')}")
        run_p.bold = True

        if b.get("texto_biblico"):
            p_bib = doc.add_paragraph()
            run_b = p_bib.add_run(f"Textos bíblicos: {b.get('texto_biblico', '')}")
            run_b.bold = True
            run_b.font.color.rgb = RGBColor(185, 28, 28)

        texto_limpio = (b.get("aplicacion_congregacion") or "").replace("MANUSCRITO COMPLETO:", "").strip()
        doc.add_paragraph(texto_limpio)

        if b.get("notas_orador"):
            p_nota = doc.add_paragraph()
            run_n = p_nota.add_run(b.get("notas_orador", ""))
            run_n.italic = True

    buffer = io.BytesIO()
    doc.save(buffer)
    buffer.seek(0)
    return send_file(
        buffer,
        as_attachment=True,
        download_name="Discurso_17_Simposio_18min.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

@app.route("/guardar", methods=["POST"])
def guardar():
    datos = {
        "orden": int(request.form.get("orden", 1)),
        "seccion": request.form.get("seccion", "").strip(),
        "minutos": int(request.form.get("minutos", 4)),
        "punto_sobresaliente": request.form.get("punto_sobresaliente", "").strip(),
        "texto_biblico": request.form.get("texto_biblico", "").strip(),
        "aplicacion_congregacion": request.form.get("aplicacion_congregacion", "").strip(),
        "notas_orador": request.form.get("notas_orador", "").strip(),
    }
    item_id = request.form.get("id", "").strip()
    if item_id:
        sb.table("discursos_bosquejo").update(datos).eq("id", item_id).execute()
    else:
        sb.table("discursos_bosquejo").insert(datos).execute()
@app.route("/guardar", methods=["POST"])
def guardar():
    datos = {
        "orden": int(request.form.get("orden", 1)),
        "seccion": request.form.get("seccion", "").strip(),
        "minutos": int(request.form.get("minutos", 4)),
        "punto_sobresaliente": request.form.get("punto_sobresaliente", "").strip(),
        "texto_biblico": request.form.get("texto_biblico", "").strip(),
        "aplicacion_congregacion": request.form.get("aplicacion_congregacion", "").strip(),
        "notas_orador": request.form.get("notas_orador", "").strip(),
    }
    item_id = request.form.get("id", "").strip()
    if item_id:
        sb.table("discursos_bosquejo").update(datos).eq("id", item_id).execute()
    else:
        sb.table("discursos_bosquejo").insert(datos).execute()
    return redirect(url_for("index"))

@app.route("/eliminar/<int:item_id>", methods=["POST"])
def eliminar(item_id):
    sb.table("discursos_bosquejo").delete().eq("id", item_id).execute()
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
