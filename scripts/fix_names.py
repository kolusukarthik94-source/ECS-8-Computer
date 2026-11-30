import os
names = [
    'OP_HLT','OP_LDI','OP_ADD','OP_SUB','OP_AND','OP_OR','OP_NOT',
    'OP_LW','OP_SW','OP_BEQ','OP_JMP','OP_BGT',
    'ALU_ADD','ALU_SUB','ALU_AND','ALU_OR','ALU_NOT','ALU_PASS',
    'REG_NAMES','MAX_CYCLES','MEMORY_SIZE'
]
for root, dirs, files in os.walk('.'):
    for filename in files:
        if filename.endswith('.py'):
            filepath = os.path.join(root, filename)
            try:
                with open(filepath, 'r', encoding='utf_8') as f:
                    content = f.read()
                original = content
                for name in names:
                    content = content.replace(name.replace('_', '-'), name)
                if content != original:
                    with open(filepath, 'w', encoding='utf_8') as f:
                        f.write(content)
                    print('Fixed: ' + filepath)
            except Exception as e:
                print('Error in ' + filepath + ': ' + str(e))