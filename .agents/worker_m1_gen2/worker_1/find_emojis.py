import os

spanish = set('áéíóúüñÁÉÍÓÚÜÑ¡¿«»“”‘’')
files = [
    'main.py',
    'utils/constants.py',
    'utils/embeds.py',
    'cogs/admin.py',
    'cogs/entertainment.py',
    'cogs/personality.py',
    'cogs/profile.py',
    'cogs/roleplay.py'
]

has_emojis = False
for f in files:
    path = os.path.join('/Users/aissa/Documents/bot_discord', f)
    if not os.path.exists(path):
        print(f"File not found: {path}")
        continue
    with open(path, 'r', encoding='utf-8') as file:
        for idx, line in enumerate(file, 1):
            for c in line:
                o = ord(c)
                if (0x2600 <= o <= 0x27BF or 0x1F300 <= o <= 0x1F9FF or 0x1FA00 <= o <= 0x1FAFF or o >= 0x1F000) and c not in spanish:
                    print(f'{f}:{idx}: {repr(c)} - {line.strip()}')
                    has_emojis = True
                    break
if not has_emojis:
    print('No emojis found!')
