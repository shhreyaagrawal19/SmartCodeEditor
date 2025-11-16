import re

def constant_folding(tac_lines):
    optimized = []
    for line in tac_lines:
        match = re.match(r'(t\d+) = (\d+) ([+\-*/]) (\d+)', line)
        if match:
            temp, val1, op, val2 = match.groups()
            val1, val2 = int(val1), int(val2)
            if op == '+': result = val1 + val2
            elif op == '-': result = val1 - val2
            elif op == '*': result = val1 * val2
            elif op == '/': result = val1 // val2 if val2 != 0 else 0
            optimized.append(f"{temp} = {result}")
        else:
            optimized.append(line)
    return optimized

def strength_reduction(tac_lines):
    optimized = []
    for line in tac_lines:
        line = line.replace('* 2', '<< 1').replace('* 4', '<< 2')
        optimized.append(line)
    return optimized

def peephole_optimization(tac_lines):
    optimized = []
    i = 0
    while i < len(tac_lines) - 1:
        curr = tac_lines[i]
        next_line = tac_lines[i + 1]

        match_curr = re.match(r'(\w+) = (\w+)', curr)
        match_next = re.match(r'(\w+) = (\w+)', next_line)

        if match_curr and match_next:
            if match_curr.group(1) == match_next.group(2) and match_curr.group(2) == match_next.group(1):
                # Redundant swap, skip next_line
                optimized.append(curr)
                i += 2
                continue

        optimized.append(curr)
        i += 1

    if i < len(tac_lines):
        optimized.append(tac_lines[-1])

    return optimized

def common_subexpr_elimination(tac_lines):
    expr_map = {}
    optimized = []

    for line in tac_lines:
        match = re.match(r'(t\d+) = (.+)', line)
        if match:
            temp, expr = match.groups()
            if expr in expr_map:
                optimized.append(f"{temp} = {expr_map[expr]}")
            else:
                expr_map[expr] = temp
                optimized.append(line)
        else:
            optimized.append(line)
    return optimized

def dead_code_elimination(tac_lines):
    assigned = set()
    used = set()
    for line in tac_lines:
        match = re.match(r'(\w+)\s*=\s*(.*)', line)
        if match:
            lhs, rhs = match.groups()
            assigned.add(lhs.strip())
            for var in re.findall(r'\b[a-zA-Z_]\w*\b', rhs):
                used.add(var)

    optimized = []
    for line in tac_lines:
        match = re.match(r'(\w+)\s*=', line)
        if match:
            var = match.group(1)
            if var.startswith('t') and var not in used:
                continue  # Remove dead temp assignment
        optimized.append(line)
    return optimized



def optimize(tac_code):
    lines = tac_code.strip().split('\n')

    # Preserve non-TAC lines (like function, end function, return, param)
    preprocessed = []
    pure_tac = []

    for line in lines:
        if line.startswith("function") or line.startswith("end function") or line.startswith("return") or line.startswith("param") or line.startswith(";"):
            preprocessed.append((line, False))
        else:
            preprocessed.append((line, True))
            pure_tac.append(line)

    # Apply TAC optimizations only to pure TAC
    pure_tac = constant_folding(pure_tac)
    pure_tac = strength_reduction(pure_tac)
    pure_tac = peephole_optimization(pure_tac)
    pure_tac = common_subexpr_elimination(pure_tac)
    pure_tac = dead_code_elimination(pure_tac)

    # Recombine all lines in correct order
    final_output = []
    tac_index = 0
    for line, is_tac in preprocessed:
        if is_tac:
            if tac_index < len(pure_tac):
                final_output.append(pure_tac[tac_index])
                tac_index += 1
        else:
            final_output.append(line)

    return '\n'.join(final_output)
