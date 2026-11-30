import os
replacements = {
    '\u2192': '->', '\u2190': '<-', '\u2013': '-', '\u2014': '__',
    '\u2026': '...', '\u00d7': 'x', '\u00f7': '/', '\u2022': '*',
    '\u2191': '^', '\u2193': 'v', '\u2264': '<=', '\u2265': '>=',
    '\u2260': '!=', '\u00b1': '+/-',
}
for root, dirs, files in os.walk('.'):
    for filename in files:
        if filename.endswith('.py'):
            filepath = os.path.join(root, filename)
            try:
                with open(filepath, 'r', encoding='utf_8') as f:
                    content = f.read()
                original = content
                for old_char, new_char in replacements.items():
                    content = content.replace(old_char, new_char)
                if content != original:
                    with open(filepath, 'w', encoding='utf_8') as f:
                        f.write(content)
                    print('Fixed: ' + filepath)
            except:
                pass