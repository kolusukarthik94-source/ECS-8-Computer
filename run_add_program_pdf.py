from fpdf import FPDF

class ECSPDF(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'ECS-8: Adding New Program - Instruction Guide', ln=True, align='C')
        self.ln(20)
    
    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', align='C')

pdf = ECSPDF()
pdf.alias_nb_pages()
pdf.add_page()
pdf.set_font("Arial", size=12)

# Title
pdf.set_font("Arial", "B", 14)
pdf.cell(0, 10, "ECS-8: Adding a New Program", ln=True, align="C")
pdf.ln(5)

# Introduction
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, "This document describes how to add a new program to the ECS-8 8-bit educational computer project.")
pdf.ln(5)

# Step 1
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Step 1: Create the Assembly File (.asm)", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
1. Create a new .asm file in the programs/ directory
2. Use valid ECS-8 mnemonics: LDI, ADD, SUB, AND, OR, NOT, LW, SW, BEQ, BGT, JMP, HLT
3. Use registers R0-R3
4. Labels use uppercase letters followed by colons (e.g.: LOOP)
5. Comments start with semicolon (;)
""")
pdf.ln(5)

# Step 2
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Step 2: Assemble the Program", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
1. Run: python3 src/assembler.py programs/yourprogram.asm programs/yourprogram.hex
2. The assembler converts .asm to .hex (machine code)
3. Verify no errors appear in the output
""")
pdf.ln(5)

# Step 3
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Step 3: Add to server.py PROGRAMS Dict", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
1. Open server.py
2. Locate the PROGRAMS dictionary (around line 48)
3. Add a new entry with this format:

   \"yourprogram\": {
       \"name\": \"Your Program Name\",
       \"description\": \"Brief description\",
       \"kind\": \"asm\",  /* or \"vm\" for VM code */
       \"asm\": \"programs/yourprogram.asm\",
   }
""")
pdf.ln(5)

# Step 4
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Step 4: Test the Program", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
1. Test via CLI:
   python3 src/assembler.py programs/yourprogram.asm programs/yourprogram.hex
   python3 src/cpu_simulator.py programs/yourprogram.hex

2. Test via API:
   python3 -m uvicorn server:app --port 8000
   GET http://127.0.0.1:8000/api/run/yourprogram
""")
pdf.ln(5)

# Example program
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Example: Simple Counter Program", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
; Simple Counter - counts from 1 to 8
LDI R1, 1      ; counter = 1
LDI R2, 8      ; limit = 8
LOOP:
ADD R1, R1, R1 ; double counter (R1 = R1 * 2)
BEQ R1, R0, DONE ; if R1 == 0 (overflow), done
JMP LOOP
DONE:
HLT
""")
pdf.ln(5)

# Final notes
pdf.set_font("Arial", "B", 12)
pdf.cell(0, 8, "Additional Notes", ln=True)
pdf.set_font("Arial", size=12)
pdf.multi_cell(0, 8, """
- Programs can also use VM code (.vm files) - set \"kind\": \"vm\" and provide the .vm path
- The CPU simulator shows cycle-accurate datapath visualization
- All programs must end with HLT instruction
- Memory is 256 bytes (unified instruction + data)
- R0 is hardwired to zero for move/copy operations
""")

output_path = "docs/ADD_PROGRAM_GUIDE.pdf"
pdf.output(output_path)
print(f"PDF created: {output_path}")