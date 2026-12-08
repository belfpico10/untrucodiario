"""Serie '7 días para ordenar tu dinero', días 3-7, versión viral (2026-12-08): cifra/resultado en el primer segundo,
sin 'Día N de 7' al inicio (va como etiqueta en la 2.ª escena), truco extra, advertencia, Envíaselo y pregunta final.
Datos: fondo de 3 a 6 meses de gastos esenciales (Fidelity, Chase). Montos = ejemplos ilustrativos.
Uso: python videos/specs/serie_viral_gen.py"""
import json
from viral_gen import OUT, CIERRE, el, sc, extra, share, CTA, pregunta


def serie(n, name, img, motion, start, *els):
    return sc(name, img, motion, start, el("pill", f"SERIE ORDENA TU DINERO · DÍA {n}/7", "+0", 34, "WHITE", "BLUE"), *els)


S = {}
S["v-serie2"] = (
    "Ciento cuarenta y cuatro dólares al año, por algo que ni usas. Eso cuesta una suscripción de doce dólares que olvidaste cancelar. "
    "Abre tu estado de cuenta y busca estos cobros: streaming, apps y juegos, gimnasio, almacenamiento en la nube y seguros duplicados. "
    "Márcalos: lo uso o no lo uso. Lo que no usas, cancélalo hoy, no después. "
    "Ejemplo: tres suscripciones de diez dólares que no usas son trescientos sesenta dólares al año. "
    "Y el truco extra: cuando aceptes una prueba gratis, pon una alarma dos días antes de que empiece a cobrar. "
    "Ojo: borrar la app no cancela la suscripción. Cancélala desde la cuenta del servicio o desde la tienda de apps. "
    "Y lo que ahorres, muévelo al ahorro, para que no se pierda en otros gastos. "
    "Envíaselo a ese amigo que tiene cuatro apps de streaming. " + CIERRE + " Y cuéntame: ¿cuántas suscripciones pagas?",
    [sc("hook", "s_tempt", "in", 0, el("pop", "$144 AL AÑO", 0.05, 80, "RED"), el("text", "POR ALGO QUE NI USAS", ["usas."], 56),
        el("text", "una suscripción de $12 olvidada", ["suscripción"], 44, "MUTED")),
     serie(2, "cinco", "s_example", "in", ["Abre"], el("text", "STREAMING · APPS · GIMNASIO", ["streaming,"], 44, "BLUE"),
        el("text", "NUBE · SEGUROS DUPLICADOS", ["nube"], 44, "BLUE")),
     sc("marca", "s_prompt", "pan_r", ["Márcalos:"], el("text", "¿LO USO O NO LO USO?", "+0"), el("pop", "CANCÉLALO HOY", ["cancélalo"], 74, "RED")),
     sc("ejemplo", "s_wait", "pan_l", ["Ejemplo:"], el("text", "3 × $10 AL MES", "+0", 62), el("pop", "= $360 AL AÑO", ["trescientos"], 72, "RED")),
     extra("s_promise", "¿PRUEBA GRATIS? | ALARMA 2 DÍAS ANTES", "prueba"),
     sc("ojo", "s_hook", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "BORRAR LA APP NO LA CANCELA", ["borrar"], 50),
        el("text", "cancélala en la cuenta o en la tienda", ["cancélala"], 44, "BLUE")),
     sc("ahorro", "s_umbrella", "out", ["Y", 1], el("text", "LO QUE AHORRES", "+0"), el("pop", "AL AHORRO", ["ahorro,"], 80, "GREEN")),
     share("QUE TIENE 4 APPS DE STREAMING", "tiene"), CTA, pregunta("¿CUÁNTAS SUSCRIPCIONES PAGAS?", "0 · 1 · 2", "3+", "cuéntame:")])

S["v-serie3"] = (
    "Con el mismo sueldo, hay gente que ahorra cien dólares al mes y otra que no llega a fin de mes. La diferencia no es cuánto ganan. "
    "Es que reparten el sueldo en cinco sobres: vivienda, comida, transporte, gustos y ahorro. "
    "Ejemplo: si ganas mil dólares, apenas cobras separas cien para el ahorro, luego pagas lo fijo, y lo que queda va a gustos. "
    "La regla: si un sobre se acaba, ese gasto se acaba hasta el próximo mes. "
    "Y el truco extra: no tienen que ser sobres de papel. Usa cuentas separadas en tu banco o una hoja de cálculo, así no ves el dinero del ahorro y no te tienta. "
    "Ojo: no le quites a un sobre para darle a otro, salvo una emergencia real. "
    "Envíaselo a ese amigo que llega a fin de mes sin un centavo. " + CIERRE + " Y cuéntame: ¿a ti te alcanza el sueldo?",
    [sc("hook", "s_tempt", "in", 0, el("pop", "$100 AL MES", 0.05, 80, "GREEN"), el("text", "CON EL MISMO SUELDO", ["mismo"], 56),
        el("text", "mientras otros no llegan a fin de mes", ["otra"], 42, "MUTED")),
     serie(3, "sobres", "s_promise", "pan_r", ["Es"], el("text", "5 SOBRES", ["cinco"], 70, "BLUE"), el("text", "VIVIENDA · COMIDA · TRANSPORTE · GUSTOS · AHORRO", ["vivienda,"], 36)),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "GANAS $1.000", "+0", 62), el("pill", "1. AHORRO $100", ["separas"], 46, "WHITE", "GREEN"),
        el("pill", "2. LO FIJO  3. GUSTOS", ["fijo,"], 46, "INK", "AMBER")),
     sc("regla", "s_wait", "in", ["La"], el("text", "LA REGLA", "+0"), el("pop", "SI SE ACABA, SE ACABA", ["acaba,"], 66, "RED")),
     extra("s_promise", "CUENTAS SEPARADAS | O UNA HOJA DE CÁLCULO", "cuentas"),
     sc("tienta", "s_umbrella", "pan_r", ["así"], el("text", "NO VES EL AHORRO", "+0", 60), el("pop", "Y NO TE TIENTA", ["tienta."], 66, "GREEN")),
     sc("ojo", "s_hook", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "NO PASES DINERO ENTRE SOBRES", ["quites"], 48),
        el("text", "salvo una emergencia real", ["emergencia"], 44, "MUTED")),
     share("QUE LLEGA A FIN DE MES SIN NADA", "llega"), CTA, pregunta("¿TE ALCANZA EL SUELDO?", "SÍ", "NO", "cuéntame:")])

S["v-serie4"] = (
    "Mil doscientos dólares al año, sin pensarlo. Eso junta quien se paga primero. "
    "Si ahorras lo que te sobra, a fin de mes no queda nada, porque siempre aparece un gasto. El secreto: el ahorro va primero. "
    "Apenas cobras, lo separas, y vives con el resto. Ejemplo: cincuenta dólares cada quincena son mil doscientos al año. "
    "Tres pasos. Uno: un monto fijo, aunque sea pequeño. Dos: automático, con una transferencia programada el día de cobro. Tres: a otra cuenta que no veas todos los días. "
    "Y el truco extra: cada vez que te suban el sueldo, sube también tu ahorro, antes de acostumbrarte a gastar más. "
    "Ojo: si el monto no te deja pagar lo esencial, bájalo. Mejor poco y constante. "
    "Envíaselo a ese amigo que dice que ahorra lo que le sobra. " + CIERRE + " Y cuéntame: ¿tú ahorras primero o lo que sobra?",
    [sc("hook", "s_tempt", "in", 0, el("pop", "$1.200 AL AÑO", 0.05, 78, "GREEN"), el("text", "SIN PENSARLO", ["pensarlo."], 60),
        el("text", "quien se paga primero", ["primero."], 46, "BLUE")),
     serie(4, "sobra", "s_wait", "pan_r", ["Si"], el("text", "¿AHORRAS LO QUE SOBRA?", "+0", 52), el("pop", "NO QUEDA NADA", ["nada,"], 66, "RED")),
     sc("primero", "s_promise", "in", ["El"], el("pop", "PÁGATE PRIMERO", "+0", 74, "GREEN"), el("text", "apenas cobras, lo separas", ["Apenas"], 48, "BLUE")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("pill", "$50 CADA QUINCENA", "+0", 50, "WHITE", "GREEN"), el("pop", "= $1.200 AL AÑO", ["mil"], 70, "GREEN")),
     sc("pasos", "s_prompt", "in", ["Tres"], el("text", "1. MONTO FIJO", ["Uno:"], 54), el("text", "2. AUTOMÁTICO EL DÍA DE COBRO", ["Dos:"], 46),
        el("text", "3. OTRA CUENTA", ["Tres:", 0], 54)),
     extra("s_promise", "TE SUBEN EL SUELDO → | SUBE TU AHORRO", "suban"),
     sc("ojo", "s_hook", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "PRIMERO LO ESENCIAL", ["esencial,"], 56),
        el("text", "mejor poco y constante", ["constante."], 48, "GREEN")),
     share("QUE AHORRA “LO QUE SOBRA”", "dice"), CTA, pregunta("¿AHORRAS PRIMERO O LO QUE SOBRA?", "PRIMERO", "SOBRA", "cuéntame:")])

S["v-serie5"] = (
    "Tres mil seiscientos dólares. Eso necesita alguien que gasta seiscientos al mes para aguantar medio año sin sueldo. ¿Tú lo tienes? "
    "Se llama fondo de emergencia: dinero solo para imprevistos, como una enfermedad, quedarte sin trabajo o una reparación urgente. "
    "La recomendación habitual es de tres a seis meses de tus gastos esenciales. "
    "Ejemplo: si gastas seiscientos al mes en lo esencial, tu meta va de mil ochocientos a tres mil seiscientos. Guárdalo en una cuenta aparte que puedas sacar rápido. "
    "Y el truco extra: no empieces pensando en seis meses. Tu primera meta es un mes; luego tres, luego seis. Así lo ves posible. "
    "Ojo: el fondo no es para vacaciones ni ofertas. Y si lo usas, lo primero es reponerlo. "
    "Envíaselo a ese amigo que no tiene un colchón para imprevistos. " + CIERRE + " Y cuéntame: ¿cuántos meses aguantarías sin sueldo?",
    [sc("hook", "s_tempt", "in", 0, el("pop", "$3.600", 0.05, 90, "GREEN"), el("text", "PARA AGUANTAR 6 MESES SIN SUELDO", ["aguantar"], 44),
        el("text", "¿tú lo tienes?", ["tienes?"], 50, "RED")),
     serie(5, "fondo", "s_umbrella", "pan_r", ["Se"], el("text", "FONDO DE EMERGENCIA", "+0", 58, "BLUE"), el("text", "SALUD · TRABAJO · REPARACIONES", ["enfermedad,"], 44)),
     sc("regla", "s_rule", "in", ["La"], el("text", "LA RECOMENDACIÓN", "+0"), el("pop", "3 A 6 MESES", ["tres"], 76, "GREEN"),
        el("text", "de gastos esenciales", ["esenciales."], 48, "MUTED")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "GASTAS $600 AL MES", "+0", 56), el("pill", "META: $1.800 A $3.600", ["meta"], 48, "WHITE", "GREEN"),
        el("text", "en una cuenta aparte", ["aparte"], 46, "BLUE")),
     extra("s_promise", "PRIMERA META: | 1 MES", "primera"),
     sc("escalones", "s_prompt", "in", ["luego"], el("text", "1 → 3 → 6 MESES", "+0", 70, "BLUE"), el("text", "así lo ves posible", ["posible."], 48, "GREEN")),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "NO ES PARA VACACIONES", ["vacaciones"], 52),
        el("text", "si lo usas, repónlo primero", ["reponerlo."], 46, "MUTED")),
     share("QUE NO TIENE COLCHÓN", "colchón"), CTA, pregunta("¿CUÁNTOS MESES AGUANTARÍAS?", "0 · 1 · 3", "6+", "cuéntame:")])

S["v-serie6"] = (
    "Dos personas deben lo mismo, y una paga menos intereses. La diferencia es el orden en que pagan, y al banco no le conviene que lo sepas. "
    "Haz una lista: cuánto debes y qué interés te cobra cada deuda. Paga el mínimo en todas, sin atrasarte. "
    "Método avalancha: el dinero extra va a la deuda con el interés más alto. Así pagas menos intereses en total. "
    "Método bola de nieve: el extra va a la deuda más pequeña. La cierras rápido, y eso motiva. "
    "Y el truco extra: cuando terminas una deuda, no te gastes esa cuota. Súmala a la siguiente. Cada pago es más grande, y sales antes. "
    "Ojo: si te atrasas en una, los cargos se comen tu avance. "
    "Envíaselo a ese amigo que no sabe por cuál deuda empezar. " + CIERRE + " Y cuéntame: ¿tú eres de avalancha o de bola de nieve?",
    [sc("hook", "s_tempt", "in", 0, el("text", "DEBEN LO MISMO", 0.05, 64), el("pop", "UNO PAGA MENOS INTERESES", ["menos"], 58, "GREEN"),
        el("text", "al banco no le conviene que lo sepas", ["banco"], 42, "RED")),
     serie(6, "lista", "s_prompt", "pan_r", ["Haz"], el("text", "LISTA: CUÁNTO DEBES Y A QUÉ INTERÉS", "+0", 44), el("pill", "MÍNIMO EN TODAS, SIN ATRASOS", ["mínimo"], 44, "WHITE", "BLUE")),
     sc("avalancha", "s_avalanche", "in", ["Método"], el("text", "AVALANCHA", "+0", 70, "BLUE"), el("text", "extra → el interés más alto", ["extra"], 48),
        el("pop", "MENOS INTERESES EN TOTAL", ["total."], 54, "GREEN")),
     sc("bola", "s_snowball", "in", ["Método"], el("text", "BOLA DE NIEVE", "+0", 66, "BLUE"), el("text", "extra → la deuda más pequeña", ["extra"], 48),
        el("pop", "LA CIERRAS RÁPIDO", ["motiva."], 58, "GREEN")),
     extra("s_promise", "TERMINAS UNA → | SUMA ESA CUOTA A LA SIGUIENTE", "terminas"),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "LOS ATRASOS SE COMEN TU AVANCE", ["cargos"], 46)),
     share("QUE NO SABE POR CUÁL EMPEZAR", "sabe"), CTA, pregunta("¿CUÁL USAS?", "AVALANCHA", "BOLA DE NIEVE", "cuéntame:")])

S["v-serie7"] = (
    "Veinte minutos al mes. Eso separa a quien ordena su dinero de quien lo intenta cada enero. "
    "Primero: quiero ahorrar no es una meta. Una meta tiene número y fecha. Ejemplo: mil ochocientos dólares de fondo de emergencia en doce meses. "
    "Divide: ciento cincuenta por mes, y ya sabes cuánto separar cada vez que cobras. "
    "Y el truco extra: agenda una revisión mensual de veinte minutos, el día después de cobrar. Compara tus sobres con lo que gastaste, mira dónde te pasaste y ajusta el próximo mes. "
    "Ojo: si un mes fallas, no abandones. Ajusta la meta, no la tires. "
    "Con esto cierras la serie: radiografía, cobros, sobres, págate primero, fondo, deudas y metas. "
    "Envíaselo a ese amigo que necesita ordenar su dinero. " + CIERRE + " Y cuéntame: ¿tienes una meta con número y fecha?",
    [sc("hook", "s_tempt", "in", 0, el("pop", "20 MINUTOS AL MES", 0.05, 70, "GREEN"), el("text", "ORDENAN SU DINERO", ["ordena"], 56),
        el("text", "mientras otros lo intentan cada enero", ["intenta"], 42, "MUTED")),
     serie(7, "meta", "s_rule", "pan_r", ["Primero:"], el("text", "META = NÚMERO + FECHA", ["número"], 56, "BLUE")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "$1.800 EN 12 MESES", "+0", 60), el("pop", "= $150 POR MES", ["ciento"], 70, "GREEN")),
     extra("s_promise", "REVISIÓN MENSUAL | DE 20 MINUTOS", "revisión"),
     sc("revision", "s_adjust", "pan_r", ["Compara"], el("text", "COMPARA · MIRA · AJUSTA", "+0", 56), el("text", "el día después de cobrar", "+0.5", 46, "BLUE")),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "¿FALLASTE UN MES?", ["fallas,"], 54),
        el("text", "ajusta la meta, no la tires", ["Ajusta"], 48, "GREEN")),
     sc("cierre", "s_umbrella", "in", ["Con"], el("text", "LOS 7 PASOS", "+0", 62, "BLUE"), el("text", "RADIOGRAFÍA · COBROS · SOBRES · PÁGATE", ["radiografía,"], 38),
        el("text", "FONDO · DEUDAS · METAS", ["fondo,"], 44)),
     share("QUE NECESITA ORDENAR SU DINERO", "necesita"), CTA, pregunta("¿TIENES UNA META CON FECHA?", "SÍ", "NO", "cuéntame:")])

for slug, (script, scenes) in S.items():
    (OUT / f"{slug}.json").write_text(json.dumps({"script": script, "scenes": scenes}, ensure_ascii=False, indent=1))
    print(slug, len(script.split()), "palabras")
