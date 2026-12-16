import os
from flask import Flask, request, redirect, url_for, render_template_string
from supabase import create_client

app = Flask(__name__)
url = os.environ.get("SUPABASE_URL", "")
key = os.environ.get("SUPABASE_KEY", "")
sb = create_client(url, key) if url and key else None

BLOQUES_INICIALES = [
    {
        "orden": 1,
        "seccion": "Parte 1: Jehová merece que le demos la gloria",
        "minutos": 6,
        "punto_sobresaliente": "Dar gloria a Jehová implica alabarlo, honrarlo y darle gracias por ser nuestro Creador.",
        "texto_biblico": "Apocalipsis 4:11 (Leer); Salmo 8:3-9",
        "aplicacion_congregacion": "Agradecerle a Jehová en oración diaria y en familia por la creación y por las bendiciones espirituales que disfrutamos en nuestra congregación.",
        "notas_orador": "Contrastar la gloria humana (ej. Premio Nobel) con la gloria eterna que solo pertenece al Creador."
    },
    {
        "orden": 2,
        "seccion": "Parte 2A: Imitemos a Jesús — Humildad",
        "minutos": 4,
        "punto_sobresaliente": "Rechazar el protagonismo y reconocer que nuestras habilidades provienen de Jehová.",
        "texto_biblico": "Mateo 4:5-10; Juan 7:16; 1 Corintios 4:7",
        "aplicacion_congregacion": "Cuando nos feliciten en la congregación por un discurso, una demostración o un logro material, atribuir el mérito a Jehová y a su organización.",
        "notas_orador": "No presumir logros materiales ni académicos en redes sociales."
    },
    {
        "orden": 3,
        "seccion": "Parte 2B: Imitemos a Jesús — Amor a la justicia",
        "minutos": 4,
        "punto_sobresaliente": "Obedecer las normas morales de Jehová y dejarnos moldear por él.",
        "texto_biblico": "Hebreos 1:9; Isaías 64:8; 1 Pedro 2:12",
        "aplicacion_congregacion": "Mantener una conducta limpia, honrada y amable en el trabajo, los estudios y el vecindario para que otros hablen bien de Jehová.",
        "notas_orador": "Comparación: así como los hijos honran a sus padres obedeciendo las reglas del hogar, nosotros honramos a Jehová."
    },
    {
        "orden": 4,
        "seccion": "Parte 2C: Imitemos a Jesús — Devoción y predicación",
        "minutos": 4,
        "punto_sobresaliente": "Usar nuestro tiempo y energías en hacer la voluntad de Dios predicando y haciendo el bien.",
        "texto_biblico": "Juan 4:34; Juan 15:8 (Leer); Mateo 5:16",
        "aplicacion_congregacion": "Apoyar con entusiasmo la predicación en nuestra congregación y ayudar de forma práctica a los hermanos mayores o nuevos.",
        "notas_orador": "ENLACE AL 2DO ORADOR: 'Hemos visto cómo Jesús glorificó a su Padre; pero ¿cómo podemos darle gloria nosotros con todo lo que tenemos? Nuestro siguiente hermano responderá esta pregunta.'"
    }
]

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
    .app-box { background: #ecfdf5; border: 1px solid #a7f3d0; padding: 8px 12px; border-radius: 5px; margin-top: 8px; }
    .bible { color: #b91c1c; font-weight: bold; font-size: 14px; }
    input, textarea { width: 100%; padding: 7px; margin: 4px 0 8px; border: 1px solid #94a3b8; border-radius: 4px; box-sizing: border-box; }
    button { background: #1d4ed8; color: white; border: none; padding: 7px 12px; border-radius: 5px; cursor: pointer; font-size: 13px; }
    button.sec { background: #475569; }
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

  <form method="get" style="margin-bottom:16px;display:flex;gap:8px;">
    <input name="q" value="{{q}}" placeholder="Buscar texto bíblico, punto clave o aplicación..." style="margin:0;">
    <button type="submit">Filtrar</button>
  </form>

  {% for b in bloques %}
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
      <div class="app-box">
        <strong>Aplicación en la congregación:</strong> {{ b.aplicacion_congregacion }}
      </div>
      {% if b.notas_orador %}
        <p style="font-size:13px;color:#475569;margin:8px 0 0;"><em>Nota / Transición: {{ b.notas_orador }}</em></p>
      {% endif %}
    </div>
  {% endfor %}

  <div style="margin-top:24px;background:#f8fafc;padding:14px;border:1px solid #cbd5e1;border-radius:6px;">
    <strong>{{ 'Editar bloque #' ~ edit_item.id if edit_item else '+ Agregar nuevo bloque o ilustración local' }}</strong>
    <form method="post" action="{{ url_for('guardar') }}" style="margin-top:10px;">
      {% if edit_item %}<input type="hidden" name="id" value="{{ edit_item.id }}">{% endif %}
      <input type="number" name="orden" value="{{ edit_item.orden if edit_item else '' }}" placeholder="Orden (ej. 5)" required>
      <input name="seccion" value="{{ edit_item.seccion if edit_item else '' }}" placeholder="Título de sección" required>
      <input type="number" name="minutos" value="{{ edit_item.minutos if edit_item else '' }}" placeholder="Minutos (ej. 3)" required>
      <input name="punto_sobresaliente" value="{{ edit_item.punto_sobresaliente if edit_item else '' }}" placeholder="Idea principal resaltada" required>
      <input name="texto_biblico" value="{{ edit_item.texto_biblico if edit_item else '' }}" placeholder="Textos bíblicos (ej. Salmo 96:7, 8)">
      <textarea name="aplicacion_congregacion" rows="2" placeholder="Aplicación práctica para tu congregación" required>{{ edit_item.aplicacion_congregacion if edit_item else '' }}</textarea>
      <textarea name="notas_orador" rows="2" placeholder="Ilustración o nota adicional">{{ edit_item.notas_orador if edit_item else '' }}</textarea>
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

@app.route("/")
def index():
    if not sb:
        return "Faltan variables SUPABASE_URL o SUPABASE_KEY"
    q = request.args.get("q", "").strip()
    edit_id = request.args.get("edit", "").strip()

    if not q:
        existentes = sb.table("discursos_bosquejo").select("id").limit(1).execute().data
        if not existentes:
            sb.table("discursos_bosquejo").insert(BLOQUES_INICIALES).execute()

    edit_item = None
    if edit_id:
        res_edit = sb.table("discursos_bosquejo").select("*").eq("id", edit_id).execute().data
        if res_edit:
            edit_item = res_edit[0]

    query = sb.table("discursos_bosquejo").select("*").order("orden")
    if q:
        query = query.or_(f"seccion.ilike.%{q}%,punto_sobresaliente.ilike.%{q}%,aplicacion_congregacion.ilike.%{q}%,texto_biblico.ilike.%{q}%")
    bloques = query.execute().data
    total_min = sum(b.get("minutos", 0) for b in bloques)
    return render_template_string(HTML, bloques=bloques, q=q, total_min=total_min, edit_item=edit_item)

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
