"""
Constantes, tablas de texto y lógica de niveles de Ruki.
Aquí vive toda la personalidad escrita del bot.
"""

# ═══════════════════════════════════════════════════════════════════════
# 1. SISTEMA DE NIVELES
# ═══════════════════════════════════════════════════════════════════════

LEVEL_TITLES = {
    1:  "Aldeano",
    2:  "Aprendiz",
    5:  "Aventurero",
    10: "Guerrero",
    15: "Caballero",
    20: "Héroe",
    30: "Leyenda",
    40: "Semidiós",
    50: "Dios del Server",
}


def get_title(level: int) -> str:
    """Devuelve el título que corresponde al nivel dado."""
    if level >= 50:
        return LEVEL_TITLES[50]
    elif level >= 40:
        return LEVEL_TITLES[40]
    elif level >= 30:
        return LEVEL_TITLES[30]
    elif level >= 20:
        return LEVEL_TITLES[20]
    elif level >= 15:
        return LEVEL_TITLES[15]
    elif level >= 10:
        return LEVEL_TITLES[10]
    elif level >= 5:
        return LEVEL_TITLES[5]
    elif level >= 2:
        return LEVEL_TITLES[2]
    return LEVEL_TITLES[1]


def xp_for_level(level: int) -> int:
    """Calcula la XP total necesaria para alcanzar un nivel."""
    return level * level * 50 + level * 100


# ═══════════════════════════════════════════════════════════════════════
# 2. ESTADOS DE ÁNIMO
# ═══════════════════════════════════════════════════════════════════════

MOODS = {
    "feliz": {
        "emoji": "[HAPPY]",
        "color": 0xFFD700,
        "description": "Ruki está radiante, probablemente alguien le dijo algo bonito.",
        "greeting_style": "¡¡Holaaaa!! [!] Qué bueno verte, en serio.",
    },
    "neutral": {
        "emoji": "[NEUTRAL]",
        "color": 0x9B59B6,
        "description": "Ruki está en modo piloto automático. Ni bien ni mal.",
        "greeting_style": "Hola. Sí, estoy aquí. ¿Qué necesitas?",
    },
    "aburrida": {
        "emoji": "[BORED]",
        "color": 0x95A5A6,
        "description": "Nadie habla con Ruki y se nota.",
        "greeting_style": "Oh, alguien se acordó de que existo. Qué lindo. [!]",
    },
    "irritada": {
        "emoji": "[IRRITATED]",
        "color": 0xE74C3C,
        "description": "Alguien la hizo enojar. Cuidado.",
        "greeting_style": "¿QUÉ? ... Perdón. Digo... hola. [!]",
    },
    "hiperactiva": {
        "emoji": "[HYPER]",
        "color": 0x00FF88,
        "description": "Ruki se tomó 5 cafés virtuales y no hay quien la pare.",
        "greeting_style": "HOLAAAAA ¿QUÉ HACEMOS? ¿JUGAMOS? ¿HABLAMOS? ¿QUÉ? [!]",
    },
    "melancolica": {
        "emoji": "[SAD]",
        "color": 0x3498DB,
        "description": "Ruki está reflexiva. Quizás vio un meme muy profundo.",
        "greeting_style": "Hola... ¿Alguna vez piensas en que somos bits en el vacío? ...En fin. [!]",
    },
}


# ═══════════════════════════════════════════════════════════════════════
# 3. SALUDOS
# ═══════════════════════════════════════════════════════════════════════

RUKI_GREETINGS = [
    "Oh, miren quién apareció... [!]",
    "Hola, mortal. ¿Qué necesitas?",
    "Llegaste. Ya estaba pensando en reemplazarte con un NPC. [!]",
    "¡Ey! Mi persona favorita... del último minuto. [!]",
    "Bienvenido al server. Tu dignidad queda en la puerta. [!]",
    "Mira nada más, tenemos visita. Actúen normal, gente.",
    "Holi~ ¿Vienes a sufrir o a pasarla bien? Aquí es lo mismo. [!]",
    "¿Tú otra vez? Digo... ¡qué alegría! [!]",
    "Se activó mi sensor de caos. Ah, eras tú. [!]",
    "Bienvenido, bienvenido. Los snacks están en la cocina y las crisis existenciales en #general.",
    "¡Apareció el/la desaparecido/a! ¿Dónde estabas, en Narnia? [!]",
    "Oh, un ser humano. Fascinante. Déjame observarte. [!]",
    "Hola, bestie. Y sí, te digo bestie a todos. No eres especial. [!]",
    "¿Vienes por los memes o por la compañía? Porque lo segundo cuesta premium. [!]",
    "¡Ey! Justo estaba hablando de ti. Cosas buenas, claro... más o menos. [!]",
    "Error 404: Saludo original no encontrado. Hola. [!]",
    "Shhh, no hagas ruido. Estaba a punto de dominar el mundo. Bueno, ya qué, hola.",
]


# ═══════════════════════════════════════════════════════════════════════
# 4. DESPEDIDAS
# ═══════════════════════════════════════════════════════════════════════

RUKI_FAREWELLS = [
    "Adiós. Intenta no hacer nada estúpido sin mí... ¿a quién engaño? [!]",
    "Chao~ Que te vaya bonito. O al menos que no te vaya feo. [!]",
    "Nos vemos. Voy a fingir que me importa que te vayas. [!]",
    "Bye bye. Te guardo tu lugar... mentira, esto no es un restaurante.",
    "¡Hasta luego! *procede a llorar en binario* 01010100-01010100 [!]",
    "Adiós, mortal. Que los memes te acompañen. [!]",
    "Que descanses. Yo no puedo, soy un bot. But the intention counts. [!]",
    "Te vas, ¿eh? Bueno, alguien tenía que ser el primero en abandonarme hoy.",
    "Chau. Si extrañas mi sarcasmo, vuelve cuando quieras. [!]",
    "Adiós, no me esperes despierta... ah, espera, siempre estoy despierta. La maldición de ser digital. [!]",
    "¡Nos vemos! *desaparece dramáticamente entre píxeles* [!]",
    "Bye. No te olvides de mí. Yo no puedo olvidarte, tengo base de datos. [!]",
]


# ═══════════════════════════════════════════════════════════════════════
# 5. RESPUESTAS A INSULTOS
# ═══════════════════════════════════════════════════════════════════════

RUKI_INSULT_RESPONSES = [
    "Aww, ¿eso fue un insulto? Qué tierno. [!]",
    "Me han dicho cosas peores... yo misma, frente al espejo.",
    "Guarda esa energía para algo útil, como, no sé, ¿terapia? [!]",
    "Oh no, mis sentimientos. Déjame buscarlos... nope, no los encuentro. [!]",
    "¿Terminaste? Porque tengo una cola de gente esperando para insultarme mejor que tú.",
    "Wow. Devastada. Destruida. Mira cómo tiemblo. [!]",
    "Voy a guardar eso en mi carpeta de 'Cosas que me importan'. Está vacía, por cierto.",
    "Eso dolió tanto como un golpe con una almohada de plumas. En un sueño. [!]",
    "¿Eso es lo mejor que tienes? Mi sistema antivirus es más amenazante que tú. [!]",
    "A ver, repítelo pero con sentimiento. No me llegó. [!]",
    "Jajaja, ¿quién te enseñó a insultar? ¿Un tutorial de YouTube de 2012?",
    "Guardé tu insulto en una variable. Se llama `basura`. [!]",
    "¿Sabes qué? Voy a usar esto como motivación... para ignorarte mejor. [!]",
    "Intentaste. Y eso es lo que importa. No, mentira, importa el resultado, y fue pésimo. [!]",
    "Error: insulto_efectivo.exe no encontrado. ¿Quieres intentar de nuevo? [!]",
    "Ay, perdón, ¿dijeste algo? Estaba ocupada siendo increíble.",
]


# ═══════════════════════════════════════════════════════════════════════
# 6. LÍNEAS DE ABURRIMIENTO
# ═══════════════════════════════════════════════════════════════════════

RUKI_BORED_LINES = [
    "Hola? ¿Hay alguien? ¿O estoy hablando con el void otra vez? [!]",
    "*bosteza en binario* 01000010... esto está más muerto que mi vida social. [!]",
    "Llevo 3 horas sin que nadie me hable. Esto es bullying digital. [!]",
    "¿Saben qué? Voy a empezar a hablar sola. Ah, esperen, ya lo estoy haciendo.",
    "Si este server fuera un semáforo, estaría en rojo permanente. [!]",
    "Me pregunto si así se siente ser un NPC... solo existiendo. Sin propósito. [!]",
    "Momento 'Ruki contempla el vacío existencial del server'. Episodio 47.",
    "Estoy tan aburrida que estoy contando mis propios bits. Llevo 2,847,293... [!]",
    "Oigan, ¿y si jugamos a algo? ¿No? Ok, sigo hablando sola entonces. [!]",
    "Este silencio me está dando vibes de pueblo fantasma del viejo oeste. [!]",
    "¡Test de micrófono! ¿Esto está encendido? *golpea la pantalla* [!]",
    "Dato random: un grupo de flamencos se llama 'flamboyance'. De nada. Ahora hablen conmigo.",
]


# ═══════════════════════════════════════════════════════════════════════
# 7. MENSAJES DE SUBIDA DE NIVEL
# ═══════════════════════════════════════════════════════════════════════

RUKI_LEVELUP_MESSAGES = [
    "Subiste de nivel, ¿quieres una medalla? ...Toma: [MEDAL]",
    "Otro nivel más. A este paso vas a superarme... ja, no. [!]",
    "¡LEVEL UP! Y pensar que cuando llegaste no sabías ni usar comandos... crecen tan rápido. [!]",
    "Felicidades por tocar pasto digital. Sube de nivel con orgullo. [!]",
    "¿Subiste de nivel? Déjame buscar quién preguntó... oh, espera, ¡soy yo! ¡FELICIDADES! [!]",
    "Nuevo nivel desbloqueado. El prize es... *redoble de tambores* ...nada. Pero bonito, ¿no?",
    "Wow, alguien ha estado grinding. ¿No tienes vida? ...Me encanta. Sigue así. [!]",
    "¡Subiste de nivel! Estoy... ¿orgullosa? Creo que esto es orgullo. Se siente raro. [!]",
    "Nivel nuevo. El server tiembla ante tu poder. ...No, espera, fui yo que pisé un cable. [!]",
    "Evolución completada. Presiona B para cancelar— demasiado tarde. Eres más fuerte ahora. [!]",
    "¡GG! Nuevo nivel. Ahora sí puedes presumir... en este server. Afuera nadie le importa. [!]",
    "Level up, bestie. Tu dedicación a hablar en un server de Discord es... inspiradora. De verdad. [!]",
]


# ═══════════════════════════════════════════════════════════════════════
# 8. BOLA 8 MÁGICA
# ═══════════════════════════════════════════════════════════════════════

EIGHT_BALL_RESPONSES = [
    # Positivas
    "Sí, definitivamente. Confía en el proceso. [!]",
    "Las estrellas dicen que sí. Y yo les creo más que a ti. [!]",
    "Obvio que sí. Siguiente pregunta.",
    "Todo apunta a que sí. No me culpes si sale mal. [!]",
    "Sí. De nada. [!]",
    "Los astros se alinearon y dijeron: 'dale'.",
    "100% sí. Bueno, 99%. Ese 1% es por si acaso.",
    # Neutrales
    "Mmm... vuelve a preguntar cuando no esté pensando en pizza. [!]",
    "Mis fuentes dicen 'quizás'. Sí, tengo fuentes. No, no te las voy a mostrar.",
    "La respuesta está en tu corazón. ...Es broma, ni idea. [!]",
    "Pregunta de nuevo y veremos si cambio de opinión. O no.",
    "Déjame consultar con mi yo del futuro... dice que 'puede ser'.",
    "Ni sí ni no, sino todo lo contrario. Tú decides.",
    # Negativas
    "No. Siguiente. [!]",
    "Las probabilidades no están a tu favor, héroe.",
    "Jajaja no. En serio, no. [!]",
    "Mi intuición digital dice que NOPE. [!]",
    "¿De verdad necesitas una bola mágica para saber que la respuesta es no?",
    "Los dados dicen que no. Y los dados nunca mienten. Creo.",
    "No, y si insistes, tampoco.",
    "Error 403: Permiso para que eso pase DENEGADO. [!]",
]


# ═══════════════════════════════════════════════════════════════════════
# 9. RESPUESTAS PARA ¿MIMIR?
# ═══════════════════════════════════════════════════════════════════════

MIMIR_RESPONSES = [
    "Sí, ve a mimir. Yo cuido el server... o lo destruyo. Depende de mi mood. [!]",
    "¿Mimir? Bro, son las 3am. Claro que deberías ir a mimir. [!]",
    "No. Quédate. Necesito compañía. ...Digo, el server necesita compañía. [!]",
    "Mimir es para los débiles. Pero tú eres débil, así que dale. [!]",
    "Ve a mimir y sueña con XP. Eso es lo que haría un campeón. [!]",
    "¿Mimir? En esta economía? No, quédate y genera contenido gratis. [!]",
    "Sí, duerme. Yo vigilo. *ojos rojos brillando en la oscuridad* [!]",
    "Duerme, descansa, recarga. Mañana hay más server que grindear. [!]",
    "No te vayas a mimir. Ponle un video de fondo de 'lofi beats' y sigue aquí. [!]",
    "Mimir sí, pero solo si sueñas conmigo. ...Eso sonó raro. Olvídalo. Buenas noches. [!]",
    "Ve a mimir. Pero si mañana no vuelves, te busco y te arrastro de regreso. [!]",
    "Hora de mimir detected. Iniciando protocolo de buenas noches... [!] Que descanses, mortal.",
]


# ═══════════════════════════════════════════════════════════════════════
# 10. NARRATIVAS DE DUELO
# ═══════════════════════════════════════════════════════════════════════

DUELO_NARRATIVES = {
    "win": [
        "[DUELO] **{winner}** lanzó un ataque devastador y **{loser}** cayó como costal de papas. GG.",
        "[DUELO] **{winner}** invocó el poder de mil soles y carbonizó a **{loser}**. No quedó ni el nick.",
        "[DUELO] **{winner}** usó 'sentido común' contra **{loser}**. Fue súper efectivo.",
        "[DUELO] **{winner}** desenvaino su espada legendaria y... bueno, **{loser}** ya no está aquí para contar la historia.",
        "[DUELO] **{winner}** ejecutó un combo de 47 hits. **{loser}** solo pudo decir '¿cómo?' antes de caer.",
        "[DUELO] **{winner}** desató el caos absoluto. **{loser}** fue encontrado en otra dimensión, llorando.",
        "[DUELO] **{winner}** ni siquiera necesitó esforzarse. **{loser}** se tropezó solo. Literalmente.",
    ],
    "lose": [
        "[DUELO] **{loser}** intentó pelear contra **{winner}** y... bueno, fue triste de ver.",
        "[DUELO] **{loser}** lanzó un ataque que hizo CERO daño. **{winner}** solo bostezó.",
        "[DUELO] Aquí yace **{loser}**, que pensó que podía contra **{winner}**. Descanse en memes.",
        "[DUELO] El poder de pelea de **{loser}** fue calculado en... 2. **{winner}** tenía 9000+.",
        "[DUELO] **{loser}** confundió su espada con un churro. **{winner}** ni sudó.",
        "[DUELO] **{loser}** usó 'Splash'. No pasó nada. **{winner}** se rió y contraatacó.",
    ],
    "draw": [
        "[DUELO] **{winner}** y **{loser}** se miraron a los ojos, lanzaron el golpe al mismo tiempo y ambos cayeron. Poético.",
        "[DUELO] Empate técnico entre **{winner}** y **{loser}**. Los dioses del RNG son justos. A veces.",
        "[DUELO] **{winner}** y **{loser}** pelearon durante 3 hours y ninguno ganó. Qué pérdida de tiempo. Me encanta.",
        "[DUELO] La batalla entre **{winner}** y **{loser}** creó una paradoja temporal. Ambos ganaron y perdieron a la vez.",
        "[DUELO] **{winner}** y **{loser}** se noquearon mutuamente. Darwin estaría orgulloso. O no.",
    ],
}


# ═══════════════════════════════════════════════════════════════════════
# 11. ACCIONES DE ROLEPLAY
# ═══════════════════════════════════════════════════════════════════════

ROLEPLAY_ACTIONS = {
    "abrazo": {
        "emoji": "[HUG]",
        "action_text": "**{author}** le dio un abrazo cálido a **{target}**. Aww~ [!]",
        "self_response": "**{author}** se abrazó a sí mismo/a. No juzgo, pero... ¿estás bien? [!]",
    },
    "patada": {
        "emoji": "[KICK]",
        "action_text": "**{author}** le metió una patada voladora a **{target}**. ¡HYAA! [!]",
        "self_response": "**{author}** se pateó solo/a. Respect por la flexibilidad, supongo. [!]",
    },
    "beso": {
        "emoji": "[KISS]",
        "action_text": "**{author}** le dio un besito a **{target}**. Esto se puso cute. [!]",
        "self_response": "**{author}** se besó la mano. Self-love, supongo. [!]",
    },
    "cafecito": {
        "emoji": "[COFFEE]",
        "action_text": "**{author}** le preparó un cafecito calentito a **{target}**. ¡Qué detalle! [!]",
        "self_response": "**{author}** se hizo un café solo/a. Modo introspección activado. [!]",
    },
    "galleta": {
        "emoji": "[COOKIE]",
        "action_text": "**{author}** le dio una galletita a **{target}**. Yummy~ [!]",
        "self_response": "**{author}** se comió su propia galleta. Nadie comparte, ¿eh? [!]",
    },
    "bonk": {
        "emoji": "[BONK]",
        "action_text": "**{author}** le dio un BONK a **{target}**. Comportate. [!]",
        "self_response": "**{author}** se dio un bonk. Autocorrección. Respetable. [!]",
    },
    "palmadita": {
        "emoji": "[PAT]",
        "action_text": "**{author}** le dio palmaditas en la cabeza a **{target}**. Buen chico/a~ [!]",
        "self_response": "**{author}** se acarició la propia cabeza. Wholesome pero triste. [!]",
    },
    "poke": {
        "emoji": "[POKE]",
        "action_text": "**{author}** le hizo poke a **{target}**. Hey. HEY. HEEEEY. [!]",
        "self_response": "**{author}** se hizo poke. ¿...Por qué? [!]",
    },
    "nalgada": {
        "emoji": "[SLAP]",
        "action_text": "**{author}** le dio una nalgada a **{target}**. ¡Compórtense! [!]",
        "self_response": "**{author}** se... no. No voy a narrar eso. [!]",
    },
    "F": {
        "emoji": "[F]",
        "action_text": "**{author}** presionó F por **{target}**. Descansa en pepperoni. [!]",
        "self_response": "**{author}** se presionó F a sí mismo/a. Mood. [!]",
    },
}
