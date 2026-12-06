"""Tanda 3: 10 carruseles. Uso: python carruseles/tanda3.py [nombre ...]
Fuentes: Pomodoro (Francesco Cirillo, fines de los 80; 25 min + pausa corta) — Wikipedia / Duke ARC.
Regla de 2 minutos — David Allen, "Getting Things Done" (citado por TIME y Todoist).
Ejemplos numéricos marcados como ilustrativos.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa

T = 8
PURPLE = (124, 77, 255)
ILU = "Ejemplo ilustrativo: revisa la tasa y las condiciones reales de tu tarjeta o tienda."


def cuotas():
    r, n, P = 0.02, 12, 500
    c = P * r / (1 - (1 + r) ** -n)
    return [
        cover_big("DINERO", RED, "$500 ≠ $500", "Comprar en 12 cuotas no cuesta lo mismo", "mira la tasa antes de aceptar", T, 170),
        bullets("LA TRAMPA", RED, "La cuota se ve pequeña…", [
            ("…pero se suma intereses", "Si las cuotas tienen interés, terminas pagando más que el precio de la etiqueta."),
            ("“Sin intereses” no siempre lo es", "Revisa si hay comisiones, seguros o cargos por pago tardío.")], 1, T),
        table("EN EL EJEMPLO", RED, "$500 en 12 cuotas", ("Forma de pago", "Cuota", "Total"), [
            ["Contado", "—", "$500"], ["Sin interés", "$41,67", "$500"], ["Al 2% mensual", f"${c:,.2f}".replace(".", ","), f"${c * n:,.2f}".replace(".", ",")]],
            2, T, widths=[0.5, 0.22, 0.28], note=f"Pagas ${c * n - P:,.0f} más por la misma compra.".replace(",", "."), highlight=2),
        bullets("ANTES DE DECIR SÍ", BLUE, "3 preguntas", [
            ("¿Cuál es la tasa?", "Pídela por escrito: mensual y anual."),
            ("¿Cuánto pago en total?", "Multiplica la cuota por el número de meses."),
            ("¿Lo compraría al contado?", "Si no, probablemente no lo necesitas ahora.")], 3, T),
        bullets("CUÁNDO SÍ CONVIENE", GREEN, "Las cuotas no son malas si…", [
            ("Son de verdad sin intereses", "Y pagas cada cuota a tiempo."),
            ("Es algo que necesitas", "Y ya estaba en tu presupuesto.")], 4, T),
        bullets("EL TRUCO", GREEN, "Hazlo a tu favor", [
            ("Ahorra primero, compra después", "Separa la cuota cada mes y compra al contado cuando completes."),
            ("Pide descuento por contado", "Muchas tiendas lo tienen y no lo anuncian.")], 5, T),
        bullets("OJO", AMBER, "Revisa siempre", [
            ("La tasa real", ILU),
            ("Tu capacidad de pago", "Suma todas tus cuotas: si pasan de lo que puedes pagar cómodo, frena.")], 6, T),
        cta("Guárdalo para tu próxima compra", 7, T)]


def suscripciones():
    return [
        cover_big("DINERO", AMBER, "5 cobros", "Estás pagando por algo que no usas", "revísalos hoy en tu estado de cuenta", T, 200),
        bullets("REVISA", AMBER, "1 y 2", [
            ("1. Streaming", "Series, música, videos: ¿los usaste este mes?"),
            ("2. Apps y juegos", "Pruebas gratis que se volvieron cobro mensual.")], 1, T),
        bullets("REVISA", AMBER, "3 y 4", [
            ("3. Gimnasio o clases", "Si fuiste menos de 4 veces, quizá conviene pagar por clase."),
            ("4. Almacenamiento en la nube", "Planes más grandes de lo que ocupas.")], 2, T),
        bullets("REVISA", AMBER, "5", [
            ("5. Seguros y servicios duplicados", "Coberturas repetidas o servicios que ya incluye tu banco o tu plan de celular.")], 3, T),
        bullets("CÓMO HACERLO", BLUE, "En 10 minutos", [
            ("1. Abre tu estado de cuenta", "Busca cobros que se repiten cada mes."),
            ("2. Márcalos: uso / no uso", "Sé honesto con lo que de verdad usas."),
            ("3. Cancela o baja de plan", "Hazlo hoy, no “después”.")], 4, T),
        bullets("PARA QUE NO VUELVA", GREEN, "Evita nuevas sorpresas", [
            ("Prueba gratis = alarma", "Pon un recordatorio 2 días antes de que empiece a cobrar."),
            ("Una tarjeta para suscripciones", "Así las ves todas juntas en un solo lugar.")], 5, T),
        bullets("Y ESE DINERO…", GREEN, "Dale un trabajo", [
            ("Muévelo al ahorro", "Lo que cancelaste ya no te hace falta: que no se pierda en otros gastos.")], 6, T),
        cta("Guárdalo y revisa tu estado de cuenta hoy", 7, T)]


def unidad():
    return [
        cover_big("DINERO", BLUE, "¿Grande = barato?", "El paquete grande no siempre es más barato", "compara el precio por unidad", T, 120),
        bullets("LA IDEA", BLUE, "Compara lo mismo con lo mismo", [
            ("Precio por unidad", "Cuánto pagas por cada 100 g, cada litro o cada unidad."),
            ("Muchas veces viene en la etiqueta", "En letra pequeña debajo del precio.")], 1, T),
        table("EN EL EJEMPLO", BLUE, "Mismo producto, dos tamaños", ("Tamaño", "Precio", "Por 100 g"), [
            ["500 g", "$3,50", "$0,70"], ["1 kg", "$7,60", "$0,76"]], 2, T,
            note="El grande sale más caro por cada 100 g.", highlight=1),
        bullets("CÓMO CALCULAR", GREEN, "En 5 segundos", [
            ("Precio ÷ cantidad", "$3,50 ÷ 5 (cientos de gramos) = $0,70 por 100 g."),
            ("Usa la calculadora del celular", "No hace falta hacerlo de memoria.")], 3, T),
        bullets("CUÁNDO SÍ CONVIENE EL GRANDE", GREEN, "Cuando se cumplen las dos", [
            ("Sale más barato por unidad", "Ya lo comprobaste con la cuenta."),
            ("Lo vas a usar antes de que se dañe", "Si se vence, el ahorro se pierde.")], 4, T),
        bullets("OTROS TRUCOS", BLUE, "En el supermercado", [
            ("Mira arriba y abajo", "Lo más caro suele estar a la altura de los ojos."),
            ("Las ofertas 2x1 también se calculan", "Precio total ÷ unidades.")], 5, T),
        bullets("OJO", AMBER, "Ejemplo ilustrativo", [
            ("Los precios cambian", "Haz la cuenta con los precios de tu tienda.")], 6, T),
        cta("Guárdalo para tu próxima compra", 7, T)]


def pagate():
    return [
        cover("DINERO", GREEN, "Si ahorras lo que te sobra", "nunca vas a ahorrar", "s_hook", 0.18, T),
        bullets("EL ERROR", RED, "Gastar primero, ahorrar al final", [
            ("Siempre aparece un gasto", "Y a fin de mes no queda nada para ahorrar.")], 1, T),
        bullets("LA REGLA", GREEN, "Págate primero", [
            ("El ahorro es tu primer gasto", "Apenas cobras, separas tu ahorro."),
            ("Vives con el resto", "Te ajustas a lo que queda, no al revés.")], 2, T),
        bullets("PASO A PASO", BLUE, "Cómo hacerlo", [
            ("1. Elige un monto fijo", "Aunque sea pequeño: lo importante es el hábito."),
            ("2. Hazlo automático", "Transferencia programada el día de cobro."),
            ("3. Usa otra cuenta", "Que no la veas todos los días.")], 3, T),
        bullets("SI NO TE ALCANZA", AMBER, "Empieza más pequeño", [
            ("Un monto que no duela", "Y súbelo cada vez que tengas un ingreso extra o un aumento.")], 4, T),
        bullets("¿PARA QUÉ AHORRAR?", GREEN, "En este orden", [
            ("1. Fondo de emergencia", "Para no endeudarte ante un imprevisto."),
            ("2. Metas", "Viajes, estudios, una compra grande, tu futuro.")], 5, T),
        bullets("EL TRUCO", BLUE, "Que no dependa de tu fuerza de voluntad", [
            ("Automatiza", "Lo que pasa solo no se olvida ni se negocia.")], 6, T),
        cta("Guárdalo y prográmalo este mes", 7, T)]


def aumento():
    return [
        cover("TRABAJO", BLUE, "No pidas un aumento", "sin estos 3 datos", "s_promise", 0.22, T),
        bullets("DATO 1", BLUE, "Tus resultados, en números", [
            ("Qué lograste", "Ventas, ahorros, proyectos entregados, clientes atendidos."),
            ("Con cifras", "“Reduje el tiempo de entrega en 2 días” pesa más que “trabajo mucho”.")], 1, T),
        bullets("DATO 2", BLUE, "Cuánto paga el mercado", [
            ("Investiga tu puesto", "Bolsas de empleo, colegas del sector, encuestas salariales."),
            ("Un rango, no un número", "Te da margen para negociar.")], 2, T),
        bullets("DATO 3", BLUE, "Tus nuevas responsabilidades", [
            ("Qué haces hoy que antes no", "Tareas, personas a cargo, proyectos nuevos.")], 3, T),
        bullets("EL MOMENTO", GREEN, "Cuándo pedirlo", [
            ("Después de un buen resultado", "Cuando tu aporte está fresco."),
            ("Con reunión agendada", "No en un pasillo ni por chat.")], 4, T),
        bullets("CÓMO DECIRLO", GREEN, "Una estructura simple", [
            ("1. Lo que lograste", "Con tus números."),
            ("2. Lo que pides", "Un monto o un rango concreto."),
            ("3. Lo que vas a aportar", "Tu plan para los próximos meses.")], 5, T),
        bullets("SI TE DICEN QUE NO", AMBER, "No termines ahí", [
            ("Pregunta qué falta", "Y acuerda una fecha para volver a conversarlo."),
            ("Negocia otras cosas", "Capacitación, horario flexible, más días libres.")], 6, T),
        cta("Guárdalo para tu próxima conversación", 7, T)]


def sobres():
    im, d = canvas()
    pill(d, M, 90, "LA IDEA", 30, WHITE, BLUE)
    text(d, (M, 170), "Cada sobre tiene un trabajo", 60)
    env = [("Vivienda", BLUE), ("Comida", GREEN), ("Transporte", AMBER), ("Gustos", PURPLE), ("Ahorro", RED)]
    for i, (n, c) in enumerate(env):
        x = M + (i % 3) * 310; y = 400 + (i // 3) * 330
        d.rounded_rectangle((x, y, x + 280, y + 260), radius=24, fill=c)
        d.polygon([(x, y), (x + 140, y + 110), (x + 280, y)], fill=tuple(min(255, v + 40) for v in c))
        d.text((x + 140, y + 190), n, font=f(36), fill=WHITE, anchor="mm")
    text(d, (M, 1090), "Cuando un sobre se vacía, ese gasto se acaba hasta el próximo mes.", 38, INK)
    footer(d, 1, T)
    return [
        cover_big("DINERO", PURPLE, "5 sobres", "Tu sueldo en 5 sobres", "así no se te va", T, 200),
        im,
        bullets("PASO 1", BLUE, "Define tus sobres", [
            ("Pocos y claros", "Vivienda, comida, transporte, gustos y ahorro."),
            ("Ajusta a tu vida", "Si tienes hijos o deudas, dales su propio sobre.")], 2, T),
        bullets("PASO 2", BLUE, "Llénalos el día de cobro", [
            ("Primero el ahorro", "Como en “págate primero”."),
            ("Luego lo fijo y lo variable", "Lo que sobre va a gustos.")], 3, T),
        bullets("PASO 3", BLUE, "Gasta solo de cada sobre", [
            ("Si se acaba, se acaba", "No le quites a otro sobre, salvo una emergencia real.")], 4, T),
        bullets("SIN EFECTIVO", GREEN, "Versión digital", [
            ("Subcuentas o “bolsillos”", "Muchos bancos y apps permiten separar el dinero en apartados."),
            ("O una hoja de cálculo", "Una columna por sobre.")], 5, T),
        bullets("EL BENEFICIO", GREEN, "Por qué funciona", [
            ("Ves tus límites", "Sabes cuánto te queda en cada categoría."),
            ("Decides antes de gastar", "No a fin de mes cuando ya no hay.")], 6, T),
        cta("Guárdalo y arma tus sobres este mes", 7, T)]


def dos_min():
    return [
        cover_big("PRODUCTIVIDAD", GREEN, "2 MIN", "Si toma menos de 2 minutos", "no lo anotes: hazlo", T, 230),
        bullets("LA REGLA", GREEN, "De “Getting Things Done”", [
            ("Viene de David Allen", "Si una acción toma menos de 2 minutos, hazla en el momento."),
            ("Anotarla cuesta más", "Apuntarla, revisarla y recordarla toma más tiempo que hacerla.")], 1, T),
        bullets("EJEMPLOS", BLUE, "En el trabajo", [
            ("Responder un correo corto", "Un sí, un no, una confirmación."),
            ("Archivar un documento", "En su carpeta, no en el escritorio."),
            ("Agendar una reunión", "En vez de “luego te escribo”.")], 2, T),
        bullets("EJEMPLOS", BLUE, "En tus finanzas", [
            ("Pagar una factura en la app", "Antes de que se te olvide."),
            ("Anotar un gasto", "Apenas lo haces.")], 3, T),
        bullets("EL LÍMITE", AMBER, "No abuses", [
            ("No es para todo", "Si son 20 tareas de 2 minutos, ya es una hora: agéndala."),
            ("No interrumpas el foco", "Si estás concentrado, anótalas y hazlas en bloque.")], 4, T),
        bullets("CÓMO EMPEZAR", GREEN, "Mañana mismo", [
            ("Revisa tu lista", "Haz ya todo lo que tome menos de 2 minutos."),
            ("Lo demás, al calendario", "Con día y hora.")], 5, T),
        bullets("EL EFECTO", GREEN, "Por qué funciona", [
            ("Menos pendientes en la cabeza", "Lo pequeño deja de acumularse y estorbar.")], 6, T),
        cta("Guárdalo y pruébalo mañana", 7, T)]


def decir_no():
    return [
        cover("PRODUCTIVIDAD", PURPLE, "3 frases para decir que no", "sin quedar mal", "s_wait", 0.26, T),
        bullets("POR QUÉ", PURPLE, "Cada sí es un no a otra cosa", [
            ("Tu tiempo es limitado", "Si aceptas todo, lo importante queda para después.")], 1, T),
        bullets("FRASE 1", PURPLE, "Cuando no tienes espacio", [
            ("“Hoy no puedo, ¿te sirve el jueves?”", "Dices que no ahora, pero ofreces otra opción.")], 2, T),
        bullets("FRASE 2", PURPLE, "Cuando te piden algo de tu jefe", [
            ("“Puedo hacerlo. ¿Qué dejo de lado para entregarlo?”", "Haces visible la prioridad sin negarte.")], 3, T),
        bullets("FRASE 3", PURPLE, "Cuando no es tu tema", [
            ("“No es mi fuerte, pero te recomiendo a…”", "Ayudas sin cargar con la tarea.")], 4, T),
        bullets("EL TONO", GREEN, "Claro y amable", [
            ("Agradece primero", "“Gracias por pensar en mí”."),
            ("Sin excusas largas", "Mientras más explicas, más se negocia.")], 5, T),
        bullets("EL TRUCO", GREEN, "Gana tiempo", [
            ("“Déjame revisar mi agenda y te confirmo”", "Así no dices sí por reflejo.")], 6, T),
        cta("Guárdalo para la próxima vez", 7, T)]


def pomodoro():
    return [
        cover_big("PRODUCTIVIDAD", RED, "25:00", "25 minutos de foco", "la técnica Pomodoro", T, 230),
        bullets("QUÉ ES", RED, "Un método con temporizador", [
            ("Creado por Francesco Cirillo", "A fines de los años 80, con un temporizador de cocina con forma de tomate."),
            ("“Pomodoro” = tomate", "En italiano.")], 1, T),
        bullets("CÓMO FUNCIONA", RED, "4 pasos", [
            ("1. Elige una tarea", "Solo una."),
            ("2. Pon 25 minutos", "Y trabaja sin interrupciones."),
            ("3. Pausa corta", "Unos 5 minutos al sonar."),
            ("4. Repite", "Cada 4 ciclos, una pausa más larga.")], 2, T),
        bullets("DURANTE LOS 25", BLUE, "Reglas de oro", [
            ("Celular lejos", "Y notificaciones apagadas."),
            ("Si te acuerdas de algo, anótalo", "Y vuelve a la tarea.")], 3, T),
        bullets("EN LA PAUSA", GREEN, "Descansa de verdad", [
            ("Levántate y estira", "Toma agua, mira lejos de la pantalla."),
            ("Evita las redes", "Te sacan del ritmo.")], 4, T),
        bullets("ADÁPTALO", BLUE, "No es rígido", [
            ("Si 25 es mucho, empieza con 15", "Lo importante es el bloque sin interrupciones."),
            ("Úsalo en lo que más postergas", "Ahí es donde más ayuda.")], 5, T),
        bullets("PARA EMPEZAR", GREEN, "Solo necesitas", [
            ("El temporizador del celular", "O cualquier app gratuita de Pomodoro.")], 6, T),
        cta("Guárdalo y haz tu primer pomodoro hoy", 7, T)]


def noche():
    return [
        cover_big("PRODUCTIVIDAD", BLUE, "5 min", "5 minutos en la noche", "para un mañana sin caos", T, 230),
        bullets("LA IDEA", BLUE, "Decide hoy lo de mañana", [
            ("En la mañana decides peor", "Con prisas y correos encima."),
            ("En la noche, con calma", "Sabes qué quedó pendiente.")], 1, T),
        bullets("PASO 1", BLUE, "Elige tus 3 prioridades", [
            ("Solo 3", "Lo que sí o sí tiene que pasar mañana.")], 2, T),
        bullets("PASO 2", BLUE, "Revisa tu agenda", [
            ("Reuniones y horarios", "Para saber cuánto tiempo libre real tienes.")], 3, T),
        bullets("PASO 3", BLUE, "Deja todo listo", [
            ("Lo que necesitas a mano", "Documentos, ropa, almuerzo, cargador.")], 4, T),
        bullets("PASO 4", GREEN, "Cierra el día", [
            ("Anota lo que quedó en tu cabeza", "Así no lo piensas en la noche.")], 5, T),
        bullets("EL RESULTADO", GREEN, "Al día siguiente", [
            ("Empiezas por lo importante", "No por lo urgente de otros.")], 6, T),
        cta("Guárdalo y pruébalo esta noche", 7, T)]


ALL = {"cuotas": cuotas, "suscripciones": suscripciones, "unidad": unidad, "pagate": pagate, "aumento": aumento,
       "sobres": sobres, "dos_min": dos_min, "decir_no": decir_no, "pomodoro": pomodoro, "noche": noche}
if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        print(save(ALL[name](), name))
