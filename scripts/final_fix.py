import os
import re

def fix_hyphens(content):
    # Handle double hyphens first (used for __init__, __main__)
    content = content.replace('__', '__')
    # Handle .identifier_identifier patterns (e.g., self.-op_name)
    content = re.sub(r'\.([a_zA_Z_][a_zA_Z0_9_]*)-([a_zA_Z0_9_])', r'.\1_\2', content)
    # Handle general identifier_identifier patterns
    for _ in range(20):
        new_content = re.sub(r'([a_zA_Z0_9_])-([a_zA_Z0_9_])', r'\1_\2', content)
        if new_content == content:
            break
        content = new_content
    return content

for root, dirs, files in os.walk('.'):
    for filename in files:
        if filename.endswith('.py'):
            filepath = os.path.join(root, filename)
            try:
                with open(filepath, 'r', encoding='utf_8') as f:
                    content = f.read()
                new_content = fix_hyphens(content)
                if new_content != content:
                    with open(filepath, 'w', encoding='utf_8') as f:
                        f.write(new_content)
                    print(f"Fixed: {filepath}")
            except Exception as e:
                print(f"Error processing {filepath}: {e}")
