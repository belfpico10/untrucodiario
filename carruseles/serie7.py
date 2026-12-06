"""Serie "7 días para ordenar tu dinero" + carrusel Ley de Parkinson.
Fuentes: fondo de emergencia de 3 a 6 meses de gastos esenciales (Fidelity, Chase).
Ley de Parkinson: C. Northcote Parkinson, The Economist, 19-11-1955.
Uso: python carruseles/serie7.py [dia1 ... dia7 parkinson]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit import *  # noqa
import tanda3

T = 8
SERIE = "SERIE · 7 DÍAS"
NEXT = {1: "Los gastos que pagas sin darte cuenta", 2: "Tu sueldo en 5 sobres", 3: "Págate primero",
        4: "Tu fondo de emergencia", 5: "Deudas: cuál pagar primero", 6: "Metas y revisión mensual"}


def scover(day, color, title, sub):
    return cover_big(SERIE, color, f"DÍA {day}", title, sub, T, 210)


def scta(day):
    im, d = canvas()
    if day < 7:
        pill(d, M, 90, f"MAÑANA · DÍA {day + 1} DE 7", 30, WHITE, BLUE)
        y = text(d, (M, 170), NEXT[day], 60, BLUE)
    else:
        pill(d, M, 90, "SERIE COMPLETA", 30, WHITE, GREEN)
        y = text(d, (M, 170), "Guarda los 7 días y empieza hoy", 60, GREEN)
    scene(im, "s_cta", (M, y + 30, W - M, 1010), top=0.19); d = ImageDraw.Draw(im)
    x = pill(d, M, 1040, "GUÁRDALO", 38, INK, AMBER)
    pill(d, x + 20, 1040, "SÍGUEME", 38, WHITE, CTA_RED)
    text(d, (M, 1130), "Plantilla gratis en el enlace de mi perfil.", 36, INK, bold=False)
    footer(d, 7, T); return im


def dia1():
    return [
        scover(1, BLUE, "Radiografía de tus gastos", "no puedes mejorar lo que no mides", ),
        bullets("DÍA 1 DE 7", BLUE, "Por qué empezar aquí", [
            ("Casi nadie sabe en qué se le va el dinero", "Y sin ese dato, cualquier presupuesto es adivinar."),
            ("Hoy no ahorras nada", "Hoy solo miras. Lo demás viene en los próximos días.")], 1, T),
        bullets("EL RETO", BLUE, "Anota TODO durante 7 días", [
            ("Cada gasto, apenas lo haces", "Sí, también el café, el pasaje y el antojo."),
            ("Fecha, qué fue y cuánto", "Con eso basta.")], 2, T),
        bullets("DÓNDE ANOTAR", GREEN, "Elige lo más fácil para ti", [
            ("La plantilla gratis", "Te la dejo en el enlace de mi perfil: Google Sheets, lista para copiar."),
            ("O las notas del celular", "También sirve un chat contigo mismo en WhatsApp.")], 3, T),
        bullets("ORDÉNALOS EN 5 SOBRES", GREEN, "Así los vas a sumar", [
            ("Vivienda · Comida · Transporte", "Lo necesario para vivir."),
            ("Gustos · Ahorro", "Lo que eliges y lo que guardas.")], 4, T),
        bullets("AL FINAL DE LA SEMANA", BLUE, "Suma cada sobre", [
            ("Busca la sorpresa", "Casi siempre hay una categoría mucho más alta de lo que creías.")], 5, T),
        bullets("LA REGLA DE HOY", AMBER, "Mira sin culpa", [
            ("No te juzgues todavía", "El objetivo es ver la foto real, no castigarte.")], 6, T),
        scta(1)]


def _swap(slides, day, color, title, sub):
    slides[0] = scover(day, color, title, sub)
    slides[-1] = scta(day)
    return slides


def dia2():
    return _swap(tanda3.suscripciones(), 2, AMBER, "Estás pagando por algo que no usas", "revisa estos 5 cobros")


def dia3():
    return _swap(tanda3.sobres(), 3, (124, 77, 255), "Tu sueldo en 5 sobres", "así no se te va")


def dia4():
    return _swap(tanda3.pagate(), 4, GREEN, "Si ahorras lo que te sobra", "nunca vas a ahorrar")


def dia5():
    return [
        scover(5, BLUE, "Tu fondo de emergencia", "¿cuántos meses aguantarías sin sueldo?"),
        bullets("DÍA 5 DE 7", BLUE, "Qué es", [
            ("Dinero solo para imprevistos", "Una enfermedad, quedarte sin trabajo, una reparación urgente."),
            ("No es para vacaciones ni ofertas", "Si lo usas, lo repones.")], 1, T),
        bullets("CUÁNTO", BLUE, "De 3 a 6 meses de gastos esenciales", [
            ("Es la recomendación habitual", "Lo indican entidades como Fidelity y Chase."),
            ("Esenciales, no todos tus gastos", "Vivienda, comida, transporte, servicios y deudas.")], 2, T, fill=("s_umbrella", 0.26), min_fill=250),
        table("CÓMO CALCULARLO", BLUE, "Usa tu radiografía del día 1", ("Tus gastos esenciales", "× 3", "× 6"), [
            ["$600 al mes", "$1.800", "$3.600"]], 3, T, widths=[0.5, 0.25, 0.25],
            note="Ejemplo ilustrativo: haz la cuenta con tus números."),
        bullets("DÓNDE GUARDARLO", GREEN, "Separado y a mano", [
            ("En una cuenta aparte", "Que no uses para tus gastos diarios."),
            ("Que puedas sacarlo rápido", "Si lo necesitas, no puede estar atado a plazos largos.")], 4, T),
        bullets("CÓMO EMPEZAR", GREEN, "Paso a paso", [
            ("Primera meta: 1 mes", "Es alcanzable y ya te da tranquilidad."),
            ("Luego 3, luego 6", "Con un monto automático cada vez que cobras.")], 5, T),
        bullets("POR QUÉ ANTES QUE INVERTIR", AMBER, "Tu red de seguridad", [
            ("Sin fondo, un imprevisto te endeuda", "Con fondo, solo es un mal mes.")], 6, T),
        scta(5)]


def dia6():
    return [
        scover(6, RED, "Deudas: ¿cuál pagas primero?", "dos métodos que funcionan"),
        bullets("DÍA 6 DE 7", RED, "Antes de elegir", [
            ("Haz la lista", "Cuánto debes en cada una y qué interés te cobran."),
            ("Paga el mínimo en todas", "Sin atrasarte: los atrasos cuestan caro.")], 1, T),
        bullets("MÉTODO 1", BLUE, "Bola de nieve", [
            ("El extra va a la deuda MÁS PEQUEÑA", "Cuando la terminas, ese pago se suma a la siguiente."),
            ("Ves avances rápido", "Y eso te motiva a seguir.")], 2, T, fill=("s_snowball", 0.25), min_fill=250),
        bullets("MÉTODO 2", GREEN, "Avalancha", [
            ("El extra va a la de INTERÉS MÁS ALTO", "Luego a la siguiente más cara."),
            ("Pagas menos intereses en total", "Aunque tardes más en cerrar la primera.")], 3, T, fill=("s_avalanche", 0.25), min_fill=250),
        bullets("¿CUÁL ELEGIR?", BLUE, "Depende de ti", [
            ("Si necesitas motivación", "Bola de nieve."),
            ("Si eres constante", "Avalancha: es la que más ahorra.")], 4, T),
        bullets("DE DÓNDE SALE EL EXTRA", GREEN, "De lo que ya hiciste esta semana", [
            ("Suscripciones canceladas (día 2)", "Y gastos recortados en tus sobres (día 3).")], 5, T),
        bullets("LA REGLA DE ORO", AMBER, "No sumes deudas nuevas", [
            ("Mientras pagas, no abras otras", "Si no, el plan nunca termina.")], 6, T),
        scta(6)]


def dia7():
    return [
        scover(7, GREEN, "Metas y revisión mensual", "el paso que hace que dure"),
        bullets("DÍA 7 DE 7", GREEN, "Metas con número y fecha", [
            ("No: “quiero ahorrar”", "Sí: “$1.800 de fondo de emergencia para junio”."),
            ("Divide entre los meses", "Así sabes cuánto separar cada vez que cobras.")], 1, T),
        bullets("LA REVISIÓN MENSUAL", BLUE, "20 minutos, una vez al mes", [
            ("Compara tus sobres con lo que gastaste", "¿Dónde te pasaste? ¿Dónde te sobró?"),
            ("Ajusta el próximo mes", "Mueve dinero entre sobres según tu realidad.")], 2, T),
        bullets("PONLA EN EL CALENDARIO", BLUE, "Que no dependa de acordarte", [
            ("El mismo día cada mes", "Por ejemplo, el día después de cobrar.")], 3, T),
        bullets("CELEBRA LOS AVANCES", GREEN, "Aunque sean pequeños", [
            ("Una deuda menos, un mes de fondo", "Lo que se celebra se repite.")], 4, T),
        bullets("RESUMEN DE LA SERIE", BLUE, "Tus 7 pasos", [
            ("1-2-3", "Radiografía · suscripciones · sobres."),
            ("4-5-6-7", "Págate primero · fondo de emergencia · deudas · metas.")], 5, T),
        bullets("TU TAREA", AMBER, "Hoy mismo", [
            ("Copia la plantilla y agenda tu revisión", "Enlace en mi perfil.")], 6, T),
        scta(7)]


def parkinson():
    return [
        cover_big("PRODUCTIVIDAD", RED, "1955", "La ley que explica por qué nunca terminas a tiempo", "la Ley de Parkinson", T, 230),
        bullets("LA LEY", RED, "“El trabajo se expande hasta llenar el tiempo disponible”", [
            ("La escribió C. Northcote Parkinson", "En un ensayo de The Economist, en 1955.")], 1, T),
        bullets("EN LA PRÁCTICA", RED, "Si te das 3 días, tardas 3 días", [
            ("El mismo informe", "Con una semana de plazo lo terminas el último día; con una tarde, en una tarde.")], 2, T),
        bullets("CÓMO USARLA A TU FAVOR", GREEN, "Ponle límite a todo", [
            ("Plazos más cortos", "Decide cuánto debería tomar y ponle hora de fin."),
            ("Bloques en el calendario", "Con inicio y final, no “cuando pueda”.")], 3, T),
        bullets("CON TEMPORIZADOR", GREEN, "Hazlo visible", [
            ("Pon una alarma", "Combínala con la técnica Pomodoro: 25 minutos por bloque.")], 4, T),
        bullets("EN TUS FINANZAS", BLUE, "También aplica al dinero", [
            ("Algo parecido pasa con el sueldo", "Si no separas el ahorro apenas cobras, el gasto suele ocupar todo el espacio.")], 5, T),
        bullets("OJO", AMBER, "Sin exagerar", [
            ("Plazos cortos, no imposibles", "La idea es enfocarte, no vivir estresado.")], 6, T),
        cta("Guárdalo y ponle hora de fin a tu próxima tarea", 7, T)]


ALL = {f"dia{i}": globals()[f"dia{i}"] for i in range(1, 8)}
ALL["parkinson"] = parkinson
if __name__ == "__main__":
    for name in (sys.argv[1:] or ALL):
        print(save(ALL[name](), f"serie_{name}" if name.startswith("dia") else name))
