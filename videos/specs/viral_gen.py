"""Specs de la 2.ª tanda con la 'Estructura viral' de GUIA_GANCHOS.md (envidia+antagonista, un secreto con números,
truco extra, advertencia, Envíaselo, pregunta final). Fuentes:
- Gracia/avance de efectivo: CFPB (consumerfinance.gov/ask-cfpb/...-en-34 y ...-en-47).
- Pedir baja de tasa: LendingTree 2025-26, 84 % lo consiguió, baja promedio 6,3 puntos (EE. UU.).
- Cuotas: 500 a 12 meses al 2 % mensual = 567 (cálculo). Unidad y aumento: ejemplos ilustrativos.
Uso: python videos/specs/viral_gen.py"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
CIERRE = "Sígueme: cada día te dejo un truco nuevo para tu trabajo y tu dinero."
YS = {1: [250], 2: [190, 320], 3: [170, 280, 390]}


def el(k, txt, at, size=None, color="INK", bg=None):
    d = {"k": k, "txt": txt, "at": at, "size": size or {"text": 56, "pop": 74, "pill": 46}[k], "color": color}
    if bg: d["bg"] = bg
    return d


def sc(name, img, motion, start, *els):
    els = list(els)
    for e, y in zip(els, YS[len(els)]): e["y"] = y
    return {"name": name, "img": img, "motion": motion, "start": start, "els": els}


def extra(img, line, anchor, color="GREEN"):
    return sc("extra", img, "in", ["truco", 0], el("pill", "TRUCO EXTRA", "+0", 54, "INK", "AMBER"),
              *[el("text", x, [anchor], 58, color) for x in line.split(" | ")])


def share(card, anchor):
    return sc("share", "s_hook", "in", ["Envíaselo"], el("pill", "ENVÍASELO", "+0", 56, "WHITE", "BLUE"),
              el("text", "A ESE AMIGO", ["amigo"], 60), el("text", card, [anchor], 48, "BLUE"))


CTA = {"name": "cta", "img": "s_cta", "motion": "out", "start": ["Sígueme:"], "card_y": 480, "els": [
    {"k": "text", "txt": "UN TRUCO NUEVO", "y": 175, "size": 60, "color": "INK", "at": "+0.3"},
    {"k": "text", "txt": "CADA DÍA", "y": 265, "size": 90, "color": "AMBER", "at": "+0.9"},
    {"k": "pill", "txt": "SÍGUEME", "x": 390, "y": 400, "size": 56, "color": "WHITE", "bg": "TT_RED", "at": "+0", "pulse": True},
    {"k": "pill", "txt": "GUÁRDALO", "x": 730, "y": 400, "size": 44, "color": "INK", "bg": "AMBER", "at": "+1.5"}]}


def pregunta(q, a, b, anchor):
    return sc("pregunta", "s_promise", "in", [anchor], el("text", "COMENTA", "+0", 50, "MUTED"), el("text", q, "+0", 60),
              el("pill", f"{a}  o  {b}", "+0.8", 56, "WHITE", "BLUE"))


S = {}
S["v-tarjeta"] = (
    "Hay gente que usa la tarjeta de crédito todo el mes y no paga ni un centavo de intereses. Y al banco no le conviene que lo sepas. "
    "El secreto está en dos fechas. La fecha de corte: ahí se cierra tu mes. La fecha de pago: el último día para pagar. "
    "Si pagas el total del estado de cuenta antes de la fecha de pago, en la mayoría de tarjetas no pagas intereses por tus compras. "
    "Ejemplo: gastaste cuatrocientos dólares. Pagas los cuatrocientos, y cero de interés. Si pagas solo el mínimo, el resto empieza a generar intereses, "
    "y esa deuda crece. Y el truco extra: compra justo después de tu fecha de corte. Esa compra entra en el siguiente estado de cuenta, "
    "y tienes varias semanas más para pagarla sin intereses. Ojo: los retiros de efectivo con la tarjeta cobran interés desde el primer día. "
    "Envíaselo a ese amigo que siempre paga solo el mínimo. "
    + CIERRE + " Y cuéntame: ¿tú pagas el total o el mínimo?",
    [sc("hook", "s_tempt", "in", 0, el("text", "USAN LA TARJETA TODO EL MES", 0.05, 52), el("pop", "Y PAGAN $0 DE INTERÉS", ["centavo"], 64, "GREEN"),
        el("text", "al banco no le conviene que lo sepas", ["banco"], 42, "RED")),
     sc("fechas", "s_rule", "pan_r", ["El"], el("text", "EL SECRETO: 2 FECHAS", "+0"), el("pill", "FECHA DE CORTE: SE CIERRA EL MES", ["corte:"], 42, "WHITE", "BLUE"),
        el("pill", "FECHA DE PAGO: ÚLTIMO DÍA", ["pago:"], 42, "WHITE", "GREEN")),
     sc("regla", "s_hook", "in", ["Si"], el("text", "PAGA EL TOTAL", "+0", 72, "GREEN"), el("text", "antes de la fecha de pago", ["antes"], 48, "MUTED"),
        el("pop", "0 INTERESES EN COMPRAS", ["intereses"], 60, "GREEN")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "GASTASTE $400", "+0", 62), el("pill", "PAGAS $400 → $0 DE INTERÉS", ["Pagas"], 44, "WHITE", "GREEN"),
        el("pill", "SOLO EL MÍNIMO → INTERESES", ["mínimo,"], 44, "WHITE", "RED")),
     extra("s_promise", "COMPRA JUSTO | DESPUÉS DEL CORTE", "compra"),
     sc("semanas", "s_umbrella", "pan_r", ["Esa"], el("text", "ENTRA AL SIGUIENTE ESTADO", "+0", 52), el("pop", "+ SEMANAS PARA PAGAR", ["semanas"], 62, "GREEN")),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "RETIRO DE EFECTIVO CON TARJETA", ["retiros"], 46),
        el("text", "interés desde el primer día", ["primer"], 46, "RED")),
     share("QUE SIEMPRE PAGA EL MÍNIMO", "siempre"), CTA, pregunta("¿TÚ PAGAS…?", "TOTAL", "MÍNIMO", "cuéntame:")])

S["v-tasa"] = (
    "Hay gente que hace una sola llamada y le bajan la tasa de interés de su tarjeta. Y el banco nunca te lo va a ofrecer. "
    "En una encuesta de LendingTree en Estados Unidos, ochenta y cuatro por ciento de quienes lo pidieron lo consiguió, con una baja promedio de seis puntos. "
    "Ejemplo: si debes dos mil dólares al treinta por ciento anual y te lo bajan al veinticuatro, son unos ciento veinte dólares menos de intereses al año, "
    "si mantienes ese saldo. Cómo pedirlo: llama, di cuántos años llevas como cliente y que pagas a tiempo, y pregunta directo: ¿pueden bajarme la tasa? "
    "Y el truco extra: si te dicen que no, no cuelgues. Pregunta si tienen un plan de pagos o una tasa promocional para pasar tu deuda. "
    "Ojo: tu mejor argumento es estar al día, y cada banco y cada país tiene sus propias reglas. "
    "Envíaselo a ese amigo que tiene deuda en la tarjeta. " + CIERRE + " Y cuéntame: ¿alguna vez lo has pedido?",
    [sc("hook", "s_tempt", "in", 0, el("text", "UNA SOLA LLAMADA", 0.05, 62), el("pop", "Y LE BAJAN LA TASA", ["bajan"], 66, "GREEN"),
        el("text", "el banco nunca te lo va a ofrecer", ["banco"], 42, "RED")),
     sc("dato", "s_rule", "pan_r", ["En"], el("text", "ENCUESTA LENDINGTREE (EE. UU.)", "+0", 44, "MUTED"), el("pop", "84 % LO CONSIGUIÓ", ["ochenta"], 70, "GREEN"),
        el("text", "baja promedio: 6 puntos", ["promedio"], 48, "BLUE")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "DEBES $2.000", "+0", 62), el("pill", "DEL 30 % AL 24 % ANUAL", ["treinta"], 46, "WHITE", "BLUE"),
        el("pop", "≈ $120 MENOS AL AÑO", ["ciento"], 60, "GREEN")),
     sc("como", "s_prompt", "in", ["Cómo"], el("text", "CÓMO PEDIRLO", "+0", 60), el("text", "AÑOS COMO CLIENTE · PAGAS A TIEMPO", ["años"], 40, "BLUE"),
        el("pill", "“¿PUEDEN BAJARME LA TASA?”", ["pregunta"], 44, "WHITE", "GREEN")),
     extra("s_promise", "SI DICEN QUE NO, | NO CUELGUES", "cuelgues."),
     sc("opciones", "s_umbrella", "pan_r", ["Pregunta"], el("text", "PREGUNTA POR:", "+0"), el("pill", "PLAN DE PAGOS", ["plan"], 46, "WHITE", "BLUE"),
        el("pill", "TASA PROMOCIONAL", ["promocional"], 46, "WHITE", "GREEN")),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "TU MEJOR ARGUMENTO: ESTAR AL DÍA", ["argumento"], 44)),
     share("QUE TIENE DEUDA EN LA TARJETA", "tiene"), CTA, pregunta("¿LO HAS PEDIDO?", "SÍ", "NO", "cuéntame:")])

S["v-cuotas"] = (
    "Que diga sin intereses no significa que sea gratis. Y la tienda no te lo va a explicar. Antes de aceptar cuotas, pregunta dos cosas: "
    "la tasa y el total a pagar. Ejemplo: una compra de quinientos dólares en doce cuotas. Sin interés, pagas quinientos. "
    "Con un dos por ciento mensual, terminas pagando unos quinientos sesenta y siete. Sesenta y siete dólares más por lo mismo. "
    "Y el truco extra: pregunta el precio al contado. Muchas tiendas dan descuento por pago en efectivo, así que compara el total, no la cuota. "
    "Ojo con las comisiones, los seguros y los cargos por atraso: pueden convertir un sin intereses en una deuda cara. "
    "Regla rápida: si no lo comprarías al contado, probablemente no lo necesitas ahora. Mejor ahorra la cuota cada mes y compra después. "
    "Envíaselo a ese amigo que compra todo a cuotas. " + CIERRE + " Y cuéntame: ¿tú compras a cuotas?",
    [sc("hook", "s_tempt", "in", 0, el("text", "“SIN INTERESES”", 0.05, 70), el("pop", "NO SIGNIFICA GRATIS", ["gratis."], 66, "RED"),
        el("text", "y la tienda no te lo va a explicar", ["tienda"], 42, "MUTED")),
     sc("pregunta2", "s_rule", "pan_r", ["Antes"], el("text", "ANTES DE ACEPTAR", "+0"), el("pill", "1. ¿CUÁL ES LA TASA?", ["tasa"], 46, "WHITE", "BLUE"),
        el("pill", "2. ¿CUÁL ES EL TOTAL?", ["total"], 46, "WHITE", "BLUE")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "$500 EN 12 CUOTAS", "+0", 62), el("pill", "SIN INTERÉS: $500", ["Sin"], 46, "WHITE", "GREEN"),
        el("pill", "AL 2 % MENSUAL: ≈ $567", ["Con"], 46, "WHITE", "RED")),
     sc("mas", "s_wait", "in", ["Sesenta"], el("pop", "+$67 POR LO MISMO", "+0", 70, "RED")),
     extra("s_promise", "PREGUNTA EL PRECIO | AL CONTADO", "precio"),
     sc("total", "s_adjust", "pan_r", ["Muchas"], el("text", "DESCUENTO EN EFECTIVO", "+0", 56), el("pop", "COMPARA EL TOTAL", ["compara"], 62, "GREEN"), el("text", "no la cuota", ["cuota."], 50, "MUTED")),
     sc("ojo", "s_hook", "in", ["Ojo"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "COMISIONES · SEGUROS · ATRASOS", ["comisiones,"], 46)),
     sc("regla", "s_umbrella", "out", ["Regla"], el("text", "¿NO LO COMPRARÍAS AL CONTADO?", "+0", 50), el("pop", "NO LO NECESITAS AHORA", ["necesitas"], 58, "BLUE"),
        el("text", "ahorra la cuota y compra después", ["ahorra"], 46, "GREEN")),
     share("QUE COMPRA TODO A CUOTAS", "compra"), CTA, pregunta("¿COMPRAS A CUOTAS?", "SÍ", "NO", "cuéntame:")])

S["v-avance"] = (
    "Sacar efectivo del cajero con tu tarjeta de crédito es de las formas más caras de conseguir dinero. Y el cajero no te lo advierte. "
    "Se llama avance de efectivo, y tiene tres costos. Uno: normalmente una comisión por el retiro. Dos: una tasa de interés que suele ser más alta que la de tus compras. "
    "Tres: el interés corre desde el mismo día del retiro, sin periodo de gracia. "
    "Ejemplo: retiras doscientos dólares y pagas el total en tu fecha de pago. Igual pagaste la comisión y los intereses de esos días. "
    "Y el truco extra: busca en tu estado de cuenta la tasa de avance de efectivo. "
    "Si necesitas efectivo, usa tu tarjeta de débito; y si es una emergencia, compara antes el costo con un préstamo personal. "
    "Ojo: aunque salga del mismo plástico, retirar no es una compra normal. "
    "Envíaselo a ese amigo que saca plata del cajero con la tarjeta. " + CIERRE + " Y cuéntame: ¿lo has hecho alguna vez?",
    [sc("hook", "s_tempt", "in", 0, el("text", "EFECTIVO CON TARJETA DE CRÉDITO", 0.05, 46), el("pop", "DE LO MÁS CARO", ["caras"], 70, "RED"),
        el("text", "y el cajero no te lo advierte", ["advierte."], 42, "MUTED")),
     sc("costos", "s_rule", "pan_r", ["Se"], el("text", "AVANCE DE EFECTIVO", "+0", 60, "BLUE"), el("pill", "1. COMISIÓN POR RETIRO", ["comisión"], 46, "WHITE", "RED"),
        el("pill", "2. TASA MÁS ALTA", ["tasa"], 46, "WHITE", "RED")),
     sc("dia1", "s_wait", "in", ["Tres:"], el("pill", "3. INTERÉS DESDE EL DÍA 1", "+0", 48, "WHITE", "RED"), el("text", "sin periodo de gracia", ["gracia."], 48, "MUTED"),
        el("text", "Fuente: CFPB (EE. UU.)", "+1.2", 40, "MUTED")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "RETIRAS $200", "+0", 62), el("text", "y pagas el total a tiempo…", ["pagas"], 46, "MUTED"),
        el("pop", "IGUAL PAGASTE COMISIÓN + INTERÉS", ["Igual"], 46, "RED")),
     extra("s_promise", "BUSCA TU TASA | DE AVANCE", "busca"),
     sc("alternativa", "s_umbrella", "pan_r", ["Si"], el("text", "¿NECESITAS EFECTIVO?", "+0"), el("pill", "USA TU TARJETA DE DÉBITO", ["débito;"], 46, "WHITE", "GREEN"),
        el("text", "emergencia: compara con un préstamo", ["emergencia,"], 44, "BLUE")),
     sc("ojo", "s_hook", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "RETIRAR NO ES UNA COMPRA NORMAL", ["compra"], 46)),
     share("QUE SACA PLATA CON LA DE CRÉDITO", "saca"), CTA, pregunta("¿LO HAS HECHO?", "SÍ", "NO", "cuéntame:")])

S["v-unidad"] = (
    "Hay gente que paga menos en el súper llevando exactamente lo mismo que tú. Y no es por cupones. "
    "El precio que de verdad importa está en letra pequeña: el precio por unidad. Cuánto pagas por cada cien gramos o por cada litro. "
    "Ejemplo: quinientos gramos a tres cincuenta salen setenta centavos por cada cien gramos. El kilo a siete sesenta sale setenta y seis. "
    "El paquete grande es más caro. La cuenta es fácil: precio dividido para la cantidad, con la calculadora del celular. "
    "Y el truco extra: compara también con la marca propia del súper, y mira arriba y abajo en el estante, no solo a la altura de los ojos. "
    "Ojo: el grande solo conviene si sale más barato por unidad y lo vas a usar antes de que se dañe. "
    "Hazlo en tus cinco productos más comprados y vas a ver la diferencia en cada compra. "
    "Envíaselo a ese amigo que siempre compra el tamaño familiar. " + CIERRE + " Y cuéntame: ¿tú revisas el precio por unidad?",
    [sc("hook", "s_tempt", "in", 0, el("text", "PAGAN MENOS EN EL SÚPER", 0.05, 58), el("pop", "LLEVANDO LO MISMO", ["mismo"], 66, "GREEN"),
        el("text", "y no es por cupones", ["cupones."], 46, "MUTED")),
     sc("unidad", "s_rule", "pan_r", ["El"], el("text", "ESTÁ EN LETRA PEQUEÑA", "+0", 56), el("pop", "PRECIO POR UNIDAD", ["unidad."], 66, "BLUE"),
        el("text", "por 100 g o por litro", ["cien"], 48, "MUTED")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("pill", "500 g a $3,50 → $0,70 / 100 g", "+0", 42, "WHITE", "GREEN"),
        el("pill", "1 kg a $7,60 → $0,76 / 100 g", ["kilo"], 42, "WHITE", "RED")),
     sc("caro", "s_wait", "in", ["El"], el("pop", "EL GRANDE ES MÁS CARO", "+0", 64, "RED"), el("text", "precio ÷ cantidad", ["dividido"], 56, "BLUE")),
     extra("s_promise", "COMPARA CON | LA MARCA PROPIA", "marca"),
     sc("estante", "s_adjust", "pan_r", ["mira"], el("text", "MIRA ARRIBA Y ABAJO", "+0", 58), el("text", "no solo a la altura de los ojos", ["altura"], 46, "MUTED")),
     sc("ojo", "s_hook", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "¿MÁS BARATO POR UNIDAD?", ["barato"], 50),
        el("text", "¿lo usarás antes de que se dañe?", ["dañe."], 46, "MUTED")),
     sc("cinco", "s_prompt", "in", ["Hazlo"], el("text", "TUS 5 PRODUCTOS", "+0", 64), el("text", "MÁS COMPRADOS", "+0.3", 56, "BLUE")),
     share("QUE COMPRA EL TAMAÑO FAMILIAR", "tamaño"), CTA, pregunta("¿REVISAS EL PRECIO POR UNIDAD?", "SÍ", "NO", "cuéntame:")])

S["v-aumento"] = (
    "Hay gente que gana más que tú haciendo el mismo trabajo. La diferencia: pidieron el aumento con datos. Y nadie te lo va a ofrecer. "
    "Antes de pedirlo, prepara tres cosas. Uno: tus resultados en números, por ejemplo, reduje el tiempo de entrega en dos días. "
    "Dos: cuánto paga el mercado por tu puesto; busca en bolsas de empleo y pregunta a colegas del sector. Tres: lo que haces hoy que antes no hacías. "
    "Ejemplo: si ganas mil dólares y consigues un ocho por ciento, son ochenta más al mes: casi mil al año. "
    "Y el truco extra: pide un número concreto, no lo que puedan. "
    "Ojo: no amenaces con irte si no estás dispuesto a hacerlo. Si te dicen que no, pregunta qué te falta y acuerda una fecha para volver a hablarlo. "
    "Envíaselo a ese amigo que lleva años esperando que se den cuenta. " + CIERRE + " Y cuéntame: ¿alguna vez has pedido un aumento?",
    [sc("hook", "s_tempt", "in", 0, el("text", "GANAN MÁS QUE TÚ", 0.05, 64), el("text", "HACIENDO EL MISMO TRABAJO", ["mismo"], 52),
        el("pop", "PIDIERON CON DATOS", ["datos."], 62, "GREEN")),
     sc("tres", "s_rule", "pan_r", ["Antes"], el("text", "PREPARA 3 COSAS", "+0", 62, "BLUE"), el("pill", "1. RESULTADOS EN NÚMEROS", ["resultados"], 44, "WHITE", "GREEN"),
        el("text", "“reduje la entrega en 2 días”", ["reduje"], 44, "MUTED")),
     sc("mercado", "s_prompt", "in", ["Dos:"], el("pill", "2. CUÁNTO PAGA EL MERCADO", "+0", 44, "WHITE", "BLUE"),
        el("pill", "3. LO QUE HACES HOY DE MÁS", ["Tres:"], 44, "WHITE", "BLUE")),
     sc("ejemplo", "s_example", "pan_l", ["Ejemplo:"], el("text", "GANAS $1.000 · PIDES 8 %", "+0", 52), el("pill", "+$80 AL MES", ["ochenta"], 52, "WHITE", "GREEN"),
        el("pop", "≈ $1.000 AL AÑO", ["casi"], 64, "GREEN")),
     extra("s_promise", "PIDE UN | NÚMERO CONCRETO", "número"),
     sc("ojo", "s_wait", "in", ["Ojo:"], el("pill", "OJO", "+0", 56, "WHITE", "RED"), el("text", "NO AMENACES CON IRTE", ["amenaces"], 54),
        el("text", "si es no: ¿qué me falta? y una fecha", ["falta"], 42, "BLUE")),
     share("QUE ESPERA QUE SE DEN CUENTA", "esperando"), CTA, pregunta("¿HAS PEDIDO UN AUMENTO?", "SÍ", "NO", "cuéntame:")])

for slug, (script, scenes) in S.items():
    (OUT / f"{slug}.json").write_text(json.dumps({"script": script, "scenes": scenes}, ensure_ascii=False, indent=1))
    print(slug, len(script.split()), "palabras")
