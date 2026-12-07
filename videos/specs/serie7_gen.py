"""Genera los specs de la serie '7 días para ordenar tu dinero' en formato Reel con voz.
Datos: fondo de emergencia de 3 a 6 meses de gastos esenciales (Fidelity, Chase). Montos = ejemplos ilustrativos.
Uso: python videos/specs/serie7_gen.py"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
CIERRE = "Sígueme: cada día te dejo un truco nuevo para tu trabajo y tu dinero."
YS = {1: [250], 2: [190, 320], 3: [170, 280, 390]}


def el(k, txt, at, size=None, color="INK", bg=None):
    d = {"k": k, "txt": txt, "at": at, "size": size or {"text": 56, "pop": 74, "pill": 46}[k], "color": color}
    if bg: d["bg"] = bg
    return d


def scene(name, img, motion, start, *els):
    els = list(els)
    for e, y in zip(els, YS[len(els)]): e["y"] = y
    return {"name": name, "img": img, "motion": motion, "start": start, "els": els}


def share(who, card, anchor):
    return scene("share", "s_hook", "in", ["Envíaselo"], el("pill", "ENVÍASELO", "+0", 56, "WHITE", "BLUE"),
                 el("text", "A ESE AMIGO", ["amigo"], 60), el("text", card, [anchor], 48, "BLUE"))


def manana(day, tema):
    return scene("manana", "s_promise", "out", ["Mañana,"], el("pill", f"MAÑANA · DÍA {day + 1} DE 7", "+0", 46, "WHITE", "BLUE"),
                 el("text", tema, ["día"], 58))


CTA = {"name": "cta", "img": "s_cta", "motion": "out", "start": ["Sígueme:"], "card_y": 480, "els": [
    {"k": "text", "txt": "UN TRUCO NUEVO", "y": 175, "size": 60, "color": "INK", "at": ["cada", -1]},
    {"k": "text", "txt": "CADA DÍA", "y": 265, "size": 90, "color": "AMBER", "at": "+0.6"},
    {"k": "pill", "txt": "SÍGUEME", "x": 390, "y": 400, "size": 56, "color": "WHITE", "bg": "TT_RED", "at": "+0", "pulse": True},
    {"k": "pill", "txt": "GUÁRDALO", "x": 730, "y": 400, "size": 44, "color": "INK", "bg": "AMBER", "at": "+1.5"}]}


def hook(day, l1, l2, a2, img="s_wait"):
    return scene("hook", img, "in", 0, el("pill", f"DÍA {day} DE 7", 0.05, 44, "WHITE", "BLUE"),
                 el("text", l1, 0.3, 60), el("pop", l2, a2, 64, "RED"))


S = {}
S[1] = (
    "Tu sueldo se va en gastos que ni recuerdas, y por eso no te alcanza. Día uno de siete para ordenar tu dinero: "
    "la radiografía de tus gastos. El reto: durante siete días, anota todo lo que gastas, apenas lo gastas. Fecha, qué fue "
    "y cuánto. Sí, también el café y el pasaje. Usa la plantilla gratis del enlace de mi perfil, o las notas del celular. "
    "Al final de la semana, suma por categoría: vivienda, comida, transporte, gustos y ahorro. Casi siempre hay una mucho "
    "más alta de lo que creías. Hoy no te juzgues: solo mira. Mañana, día dos: los cobros que pagas sin darte cuenta. "
    "Envíaselo a ese amigo que nunca sabe en qué se le fue el sueldo. " + CIERRE,
    [hook(1, "TU SUELDO SE VA", "EN GASTOS QUE NI RECUERDAS", ["recuerdas,"]),
     scene("rx", "s_promise", "pan_r", ["Día"], el("text", "LA RADIOGRAFÍA", "+0", 66, "BLUE"), el("text", "DE TUS GASTOS", "+0.4", 66, "BLUE")),
     scene("reto", "s_prompt", "in", ["El"], el("text", "EL RETO: 7 DÍAS", "+0"), el("pill", "ANOTA TODO, APENAS LO GASTAS", ["anota"], 44, "WHITE", "GREEN"),
           el("text", "FECHA · QUÉ FUE · CUÁNTO", ["Fecha,"], 48, "MUTED")),
     scene("donde", "s_tempt", "pan_l", ["Usa"], el("text", "¿DÓNDE ANOTAR?", "+0"), el("pill", "PLANTILLA GRATIS EN MI PERFIL", ["plantilla"], 44, "WHITE", "BLUE"),
           el("text", "o las notas del celular", ["notas"], 46, "MUTED")),
     scene("suma", "s_example", "in", ["Al"], el("text", "SUMA POR CATEGORÍA", "+0"), el("text", "VIVIENDA · COMIDA · TRANSPORTE", ["vivienda,"], 44, "BLUE"),
           el("text", "GUSTOS · AHORRO", ["gustos"], 44, "GREEN")),
     scene("mira", "s_wait", "out", ["Hoy"], el("text", "HOY NO TE JUZGUES", "+0"), el("pop", "SOLO MIRA", ["mira."], 80, "GREEN")),
     manana(1, "COBROS QUE NO VES"),
     share("amigo", "QUE NO SABE EN QUÉ SE LE FUE", "nunca"), CTA])

S[2] = (
    "Estás pagando cada mes por algo que no usas. Día dos de siete. Abre tu estado de cuenta y busca estos cinco cobros: "
    "streaming, apps y juegos, gimnasio, almacenamiento en la nube y seguros duplicados. Márcalos: lo uso o no lo uso. Lo que "
    "no usas, cancélalo hoy, no después. Para que no vuelva a pasar: cuando aceptes una prueba gratis, pon una alarma dos días "
    "antes de que empiece a cobrar. Y lo que ahorres, muévelo al ahorro, para que no se pierda en otros gastos. Mañana, día "
    "tres: tu sueldo en cinco sobres. Envíaselo a ese amigo que tiene cuatro apps de streaming. " + CIERRE,
    [hook(2, "ESTÁS PAGANDO CADA MES", "POR ALGO QUE NO USAS", ["usas."], "s_tempt"),
     scene("cinco", "s_example", "in", ["Abre"], el("text", "BUSCA 5 COBROS", "+0"), el("text", "STREAMING · APPS · GIMNASIO", ["streaming,"], 44, "BLUE"),
           el("text", "NUBE · SEGUROS DUPLICADOS", ["nube"], 44, "BLUE")),
     scene("marca", "s_prompt", "pan_r", ["Márcalos:"], el("text", "¿LO USO O NO LO USO?", "+0"), el("pop", "CANCÉLALO HOY", ["cancélalo"], 74, "RED")),
     scene("alarma", "s_wait", "in", ["Para"], el("text", "¿PRUEBA GRATIS?", "+0"), el("pill", "ALARMA 2 DÍAS ANTES DEL COBRO", ["alarma"], 42, "WHITE", "AMBER")),
     scene("ahorro", "s_umbrella", "out", ["Y"], el("text", "LO QUE AHORRES", "+0"), el("pop", "AL AHORRO", ["ahorro,"], 80, "GREEN")),
     manana(2, "TU SUELDO EN 5 SOBRES"),
     share("amigo", "QUE TIENE 4 APPS DE STREAMING", "tiene"), CTA])

S[3] = (
    "Tu sueldo no se acaba: se reparte sin plan. Día tres de siete: tu sueldo en cinco sobres. Vivienda, comida, transporte, "
    "gustos y ahorro. Cada sobre tiene un trabajo. El día que cobras, primero llenas el ahorro, luego lo fijo, y lo que queda "
    "va a gustos. Pueden ser cuentas separadas, una hoja de cálculo o sobres de verdad. La regla: si un sobre se acaba, ese "
    "gasto se acaba hasta el próximo mes. No le quites a otro, salvo una emergencia real. Usa lo que anotaste el día uno para "
    "decidir cuánto va en cada sobre. Mañana, día cuatro: por qué nunca te sobra para ahorrar. Envíaselo a ese amigo que llega "
    "a fin de mes sin un centavo. " + CIERRE,
    [hook(3, "TU SUELDO NO SE ACABA", "SE REPARTE SIN PLAN", ["reparte"], "s_wait"),
     scene("sobres", "s_promise", "pan_r", ["Vivienda,"], el("text", "5 SOBRES", "+0", 70, "BLUE"), el("text", "VIVIENDA · COMIDA · TRANSPORTE", "+0.3", 44),
           el("text", "GUSTOS · AHORRO", ["gustos"], 44, "GREEN")),
     scene("orden", "s_rule", "in", ["El"], el("text", "EL DÍA QUE COBRAS", "+0"), el("pill", "1. AHORRO  2. LO FIJO", ["primero"], 44, "WHITE", "GREEN"),
           el("pill", "3. LO QUE QUEDA → GUSTOS", ["queda"], 44, "INK", "AMBER")),
     scene("como", "s_prompt", "pan_l", ["Pueden"], el("text", "¿DÓNDE?", "+0"), el("text", "CUENTAS · HOJA DE CÁLCULO · SOBRES", ["cuentas"], 40, "BLUE")),
     scene("regla", "s_wait", "in", ["La"], el("text", "LA REGLA", "+0"), el("pop", "SI SE ACABA, SE ACABA", ["acaba,"], 70, "RED"),
           el("text", "salvo una emergencia real", ["emergencia"], 44, "MUTED")),
     scene("dia1", "s_example", "out", ["Usa"], el("text", "USA TU RADIOGRAFÍA", "+0"), el("text", "DEL DÍA 1", "+0.4", 60, "BLUE")),
     manana(3, "POR QUÉ NO TE SOBRA"),
     share("amigo", "QUE LLEGA A FIN DE MES SIN NADA", "llega"), CTA])

S[4] = (
    "Si ahorras lo que te sobra, nunca vas a ahorrar. Día cuatro de siete: págate primero. Siempre aparece un gasto, y a fin "
    "de mes no queda nada. Por eso el ahorro va primero: apenas cobras, lo separas, y vives con el resto. Tres pasos. Uno: "
    "elige un monto fijo, aunque sea pequeño. Dos: hazlo automático, con una transferencia programada el día de cobro. Tres: "
    "mándalo a otra cuenta que no veas todos los días. Si no te alcanza, empieza con poco y súbelo con cada aumento. Mañana, "
    "día cinco: cuántos meses aguantarías sin sueldo. Envíaselo a ese amigo que dice que ahorra lo que le sobra. " + CIERRE,
    [hook(4, "SI AHORRAS LO QUE TE SOBRA", "NUNCA VAS A AHORRAR", ["nunca"], "s_hook"),
     scene("regla", "s_rule", "pan_r", ["Día"], el("pop", "PÁGATE PRIMERO", ["págate"], 80, "GREEN"), el("text", "siempre aparece un gasto", ["Siempre"], 46, "MUTED")),
     scene("separa", "s_promise", "in", ["Por"], el("text", "APENAS COBRAS", "+0"), el("pill", "SEPARAS EL AHORRO", ["separas,"], 48, "WHITE", "GREEN"),
           el("text", "y vives con el resto", ["resto."], 48, "BLUE")),
     scene("p1", "s_prompt", "in", ["Tres"], el("text", "3 PASOS", "+0", 66, "BLUE"), el("text", "1. MONTO FIJO", ["Uno:"], 52),
           el("text", "2. AUTOMÁTICO EL DÍA DE COBRO", ["Dos:"], 46)),
     scene("p3", "s_tempt", "pan_l", ["Tres:"], el("text", "3. OTRA CUENTA", "+0", 60), el("text", "que no veas todos los días", ["veas"], 46, "MUTED")),
     scene("poco", "s_umbrella", "out", ["Si"], el("text", "¿NO TE ALCANZA?", "+0"), el("pill", "EMPIEZA CON POCO", ["empieza"], 50, "WHITE", "BLUE"),
           el("text", "y súbelo con cada aumento", ["súbelo"], 46, "GREEN")),
     manana(4, "TU FONDO DE EMERGENCIA"),
     share("amigo", "QUE AHORRA “LO QUE SOBRA”", "dice"), CTA])

S[5] = (
    "¿Cuántos meses aguantarías sin sueldo? Si la respuesta es cero, un imprevisto te endeuda. Día cinco de siete: tu fondo de "
    "emergencia. Es dinero solo para imprevistos: una enfermedad, quedarte sin trabajo, una reparación urgente. La recomendación "
    "habitual es de tres a seis meses de tus gastos esenciales. Por ejemplo, si gastas seiscientos dólares al mes en lo esencial, "
    "tu meta va de mil ochocientos a tres mil seiscientos. Guárdalo en una cuenta aparte, que puedas sacar rápido. Primera meta: "
    "un mes. Luego tres, luego seis. Mañana, día seis: cuál deuda pagar primero. Envíaselo a ese amigo que no tiene un colchón "
    "para imprevistos. " + CIERRE,
    [hook(5, "¿CUÁNTOS MESES AGUANTARÍAS", "SIN SUELDO?", ["sueldo?"], "s_wait"),
     scene("cero", "s_tempt", "in", ["Si"], el("text", "SI LA RESPUESTA ES 0", "+0"), el("pop", "UN IMPREVISTO TE ENDEUDA", ["imprevisto"], 66, "RED")),
     scene("que", "s_umbrella", "pan_r", ["Día"], el("text", "FONDO DE EMERGENCIA", "+0", 62, "BLUE"),
           el("text", "ENFERMEDAD · DESPIDO · REPARACIÓN", ["enfermedad,"], 42)),
     scene("cuanto", "s_rule", "in", ["La"], el("text", "CUÁNTO", "+0"), el("pop", "3 A 6 MESES", ["tres"], 80, "GREEN"),
           el("text", "de gastos esenciales", ["esenciales."], 46, "MUTED")),
     scene("ej", "s_example", "pan_l", ["Por"], el("text", "EJEMPLO: $600 AL MES", "+0", 50, "MUTED"), el("pill", "META: $1.800 A $3.600", ["mil"], 50, "WHITE", "GREEN")),
     scene("donde", "s_promise", "out", ["Guárdalo"], el("text", "CUENTA APARTE", "+0"), el("pill", "1 MES → 3 → 6", ["Primera"], 54, "WHITE", "BLUE")),
     manana(5, "¿CUÁL DEUDA PRIMERO?"),
     share("amigo", "SIN COLCHÓN PARA IMPREVISTOS", "colchón"), CTA])

S[6] = (
    "El banco gana cada mes que no sabes cuál deuda pagar primero. Día seis de siete. Haz una lista: cuánto debes y qué interés "
    "te cobra cada deuda. Paga el mínimo en todas, sin atrasarte. Método bola de nieve: el extra va a la deuda más pequeña. "
    "Cuando la terminas, ese pago se suma a la siguiente, y ves avances rápido. Método avalancha: el extra va a la de interés más "
    "alto. Tardas más en cerrar la primera, pero pagas menos intereses en total. Si necesitas motivación, bola de nieve. Si eres "
    "constante, avalancha. Mañana, día siete: metas y revisión mensual. Envíaselo a ese amigo que no sabe por cuál deuda "
    "empezar. " + CIERRE,
    [hook(6, "EL BANCO GANA", "SI NO SABES CUÁL PAGAR", ["deuda"], "s_promise"),
     scene("lista", "s_prompt", "pan_r", ["Haz"], el("text", "PASO 1: HAZ UNA LISTA", "+0"), el("pill", "CUÁNTO DEBES", ["cuánto"], 46, "INK", "AMBER"),
           el("pill", "QUÉ INTERÉS TE COBRA", ["interés"], 46, "WHITE", "RED")),
     scene("minimo", "s_wait", "out", ["Paga"], el("text", "PAGA EL MÍNIMO", "+0"), el("pop", "EN TODAS", ["todas,"], 80, "BLUE")),
     scene("bola", "s_snowball", "in", ["Método"], el("text", "MÉTODO 1", "+0", 46, "MUTED"), el("pop", "BOLA DE NIEVE", ["bola"], 74, "BLUE"),
           el("pill", "EXTRA → LA MÁS PEQUEÑA", ["extra"], 44, "INK", "AMBER")),
     scene("aval", "s_avalanche", "in", ["Método", 1], el("text", "MÉTODO 2", "+0", 46, "MUTED"), el("pop", "AVALANCHA", ["avalancha:"], 80, "GREEN"),
           el("pill", "EXTRA → EL INTERÉS MÁS ALTO", ["alto."], 42, "WHITE", "RED")),
     scene("elegir", "s_hook", "out", ["Si"], el("text", "¿CUÁL ELEGIR?", "+0"), el("pill", "MOTIVACIÓN → BOLA DE NIEVE", ["motivación,"], 42, "WHITE", "BLUE"),
           el("pill", "CONSTANCIA → AVALANCHA", ["constante,"], 42, "WHITE", "GREEN")),
     manana(6, "METAS Y REVISIÓN MENSUAL"),
     share("amigo", "QUE NO SABE CUÁL PAGAR PRIMERO", "sabe"), CTA])

S[7] = (
    "Quiero ahorrar no es una meta, y por eso nunca llegas. Día siete de siete. Una meta tiene número y fecha: por ejemplo, mil "
    "ochocientos dólares de fondo de emergencia para junio. Divide entre los meses y sabrás cuánto separar cada vez que cobras. "
    "Y agenda una revisión mensual de veinte minutos: compara tus sobres con lo que gastaste, mira dónde te pasaste y ajusta el "
    "próximo mes. Ponla en el calendario, el día después de cobrar. Celebra cada avance, aunque sea pequeño. Ya tienes los siete "
    "pasos: radiografía, suscripciones, sobres, págate primero, fondo, deudas y metas. Envíaselo a ese amigo que necesita "
    "ordenar su dinero. " + CIERRE,
    [hook(7, "“QUIERO AHORRAR”", "NO ES UNA META", ["meta,"], "s_wait"),
     scene("meta", "s_rule", "pan_r", ["Una"], el("text", "NÚMERO + FECHA", "+0", 66, "BLUE"), el("pill", "$1.800 PARA JUNIO", ["ochocientos"], 50, "WHITE", "GREEN"),
           el("text", "ejemplo ilustrativo", "+0.5", 40, "MUTED")),
     scene("divide", "s_example", "in", ["Divide"], el("text", "DIVIDE ENTRE LOS MESES", "+0"), el("text", "= LO QUE SEPARAS AL COBRAR", ["separar"], 46, "BLUE")),
     scene("rev", "s_prompt", "in", ["Y"], el("text", "REVISIÓN MENSUAL", "+0", 60, "BLUE"), el("pill", "20 MINUTOS", ["veinte"], 50, "INK", "AMBER"),
           el("text", "compara · mira · ajusta", ["compara"], 46, "MUTED")),
     scene("cal", "s_wait", "pan_l", ["Ponla"], el("text", "EN EL CALENDARIO", "+0"), el("text", "EL DÍA DESPUÉS DE COBRAR", ["después"], 48, "BLUE"),
           el("pop", "CELEBRA CADA AVANCE", ["Celebra"], 60, "GREEN")),
     scene("resumen", "s_promise", "out", ["Ya"], el("pill", "SERIE COMPLETA", "+0", 46, "WHITE", "GREEN"),
           el("text", "GASTOS · SUSCRIPCIONES · SOBRES", ["radiografía,"], 40), el("text", "PÁGATE · FONDO · DEUDAS · METAS", ["págate"], 40)),
     share("amigo", "QUE NECESITA ORDENAR SU DINERO", "necesita"), CTA])

for d, (script, scenes) in S.items():
    (OUT / f"v-serie{d}.json").write_text(json.dumps({"script": script, "scenes": scenes}, ensure_ascii=False, indent=1))
    print(f"v-serie{d}", len(script.split()), "palabras")
