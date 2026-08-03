import sys
import unicodedata
import re

files_to_scan = [
    "main.py",
    "utils/constants.py",
    "utils/embeds.py",
    "cogs/admin.py",
    "cogs/entertainment.py",
    "cogs/personality.py",
    "cogs/profile.py",
    "cogs/roleplay.py"
]

# A helper to identify emojis.
# Specifically, we want actual emojis (smiley faces, pictures, symbols commonly called emojis).
# Let's write a robust classifier.
def is_emoji_or_symbol(char):
    cp = ord(char)
    # Check common emoji ranges
    if (0x1F600 <= cp <= 0x1F64F) or \
       (0x1F300 <= cp <= 0x1F5FF) or \
       (0x1F680 <= cp <= 0x1F6FF) or \
       (0x1F900 <= cp <= 0x1F9FF) or \
       (0x1FA70 <= cp <= 0x1FAFF) or \
       (0x2700 <= cp <= 0x27BF) or \
       (0x2600 <= cp <= 0x26FF) or \
       (0x1F1E6 <= cp <= 0x1F1FF) or \
       (0x1F000 <= cp <= 0x1F0FF) or \
       (0x1F100 <= cp <= 0x1F2FF) or \
       (0x1F700 <= cp <= 0x1F77F) or \
       (0x1F780 <= cp <= 0x1F7FF) or \
       (0x1F800 <= cp <= 0x1F8FF) or \
       (0x1FA00 <= cp <= 0x1FA6F):
        return True
    
    # We want to identify specific emojis, but we should be careful not to flag normal punctuation
    # or decorative dashes.
    # In scan_emojis.py output we saw: "────────────────────────────────────────────── -> # ──────────────────────────────────────────────"
    # That is "box drawing" or custom dashes like ─ (cp 0x2500). That's a symbol, but NOT an emoji.
    # So we should exclude standard box drawing and punctuation from is_emoji.
    # Category "So" (Symbol, other) has emojis, but also box drawings and shapes.
    # Let's filter out geometric shapes and box drawing:
    # Box drawings: 2500-257F
    # Block elements: 2580-259F
    # Geometric shapes: 25A0-25FF
    # Let's exclude those ranges:
    if (0x2500 <= cp <= 0x25FF):
        return False
        
    cat = unicodedata.category(char)
    if cat in ("So", "Sk"):
        # Double check it is not a modifier tone or box drawing
        return True
        
    return False

output_path = "/Users/aissa/Documents/bot_discord/.agents/teamwork_preview_explorer_m1/emojis_found.txt"

with open(output_path, "w", encoding="utf-8") as out:
    for file_path in files_to_scan:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
            for idx, line in enumerate(lines, 1):
                emojis_found = []
                for char in line:
                    if is_emoji_or_symbol(char):
                        emojis_found.append(char)
                if emojis_found:
                    out.write(f"{file_path}:{idx}: {''.join(emojis_found)} -> {line.strip()}\n")
        except Exception as e:
            out.write(f"Error reading {file_path}: {e}\n")
            
print("Emoji scanning finished. Results written to", output_path)
