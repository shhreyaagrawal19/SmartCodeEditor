# code_generator.py
import re

def generate_assembly(code):
    from tac_generator import generate
    tac = generate(code).split('\n')
    asm = []

    for line in tac:
        line = line.strip()
        if not line or line.startswith("function") or line.startswith("end function"):
            asm.append(f"; {line}")
            continue

        if line.startswith("return"):
            asm.append(f"; {line}")
            continue

        if line.startswith("param") or "call" in line:
            asm.append(f"; {line}")
            continue

        if ' = ' in line:
            lhs, rhs = line.split(' = ')
            tokens = rhs.strip().split()

            if len(tokens) == 3:
                op1, op, op2 = tokens
                asm.append(f"MOV R1, {op1}")
                asm.append(f"{to_asm_op(op)} R1, {op2}")
                asm.append(f"MOV {lhs}, R1")
            else:
                asm.append(f"MOV {lhs}, {rhs}")
        else:
            asm.append(f"; {line}")

    return '\n'.join(asm)

def to_asm_op(op):
    return {
        '+': 'ADD',
        '-': 'SUB',
        '*': 'MUL',
        '/': 'DIV',
        '<<': 'SHL',
        '>>': 'SHR'
    }.get(op, f"; UNKNOWN_OP {op}")

def generate_machine_code(code):
    asm = generate_assembly(code).split('\n')
    machine = []

    opcode_map = {
        'MOV': '01', 'ADD': '02', 'SUB': '03', 'MUL': '04', 'DIV': '05',
        'SHL': '06', 'SHR': '07'
    }

    for line in asm:
        if line.startswith(';'):
            machine.append(line)
            continue

        parts = line.split()
        if len(parts) == 3:
            instr, op1, op2 = parts
            opcode = opcode_map.get(instr, '??')
            machine.append(f"{opcode} {op1},{op2}")
        elif len(parts) == 2:
            instr, op1 = parts
            opcode = opcode_map.get(instr, '??')
            machine.append(f"{opcode} {op1}")
        else:
            machine.append(f"?? {' '.join(parts)}")

    return '\n'.join(machine)
