import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog
from PIL import Image, ImageTk
import os
from external_checker import check_with_clang
import lexer, parser, symbol_table, tac_generator, optimizer, code_generator, error_handler
import utils.ast as ast
import utils.dag as dag

class CompilerGUI:
    def __init__(self, root):
        self.root = root
        root.title("✨ Interactive C Compiler")
        root.geometry("1280x900")

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)

        self.font = ("Consolas", 11)
        self.theme = 'light'

        self.create_widgets()
        self.apply_theme()

    def create_widgets(self):
        header_frame = tk.Frame(self.root)
        header_frame.grid(row=0, column=0, columnspan=2, sticky="ew")
        self.toggle_btn = tk.Button(header_frame, text="🌗 Toggle Theme", command=self.toggle_theme)
        self.toggle_btn.pack(pady=5)

        code_frame = ttk.LabelFrame(self.root, text="Code Editor", padding=10)
        code_frame.grid(row=1, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.code_input = scrolledtext.ScrolledText(code_frame, font=self.font, wrap=tk.WORD, height=15, width=140)
        self.code_input.pack(fill=tk.BOTH, expand=True)

        button_frame = tk.Frame(self.root)
        button_frame.grid(row=2, column=0, columnspan=2, pady=10)

        buttons = [
            ("🧩 Tokenize", self.display_tokens),
            ("📋 Symbol Table", self.display_symbol_table),
            ("📐 TAC", self.display_tac),
            ("⚙️ Assembly", self.display_assembly),
            ("🚫 Errors", self.display_errors),
            ("🌳 AST", self.display_ast),
            ("📉 DAG", self.display_dag),
            ("🔧 Auto-Recover", self.auto_recover),
            ("🗑️ Reset", self.reset_code),
            ("📂 Open File", self.open_file)
        ]

        for i, (text, cmd) in enumerate(buttons):
            ttk.Button(button_frame, text=text, command=cmd).grid(row=0, column=i, padx=5)

        output_frame = ttk.LabelFrame(self.root, text="Output Console", padding=10)
        output_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

        self.output = scrolledtext.ScrolledText(output_frame, font=self.font, wrap=tk.WORD, height=15, width=140)
        self.output.pack(fill=tk.BOTH, expand=True)

        self.root.grid_rowconfigure(3, weight=1)
        self.root.grid_columnconfigure(1, weight=1)

    def get_code(self):
        return self.code_input.get("1.0", tk.END)

    def toggle_theme(self):
        self.theme = 'dark' if self.theme == 'light' else 'light'
        self.apply_theme()

    def apply_theme(self):
        if self.theme == 'dark':
            bg = '#1e1e1e'
            fg = '#dcdcdc'
            insert_bg = 'white'
        else:
            bg = 'white'
            fg = 'black'
            insert_bg = 'black'

        self.code_input.config(bg=bg, fg=fg, insertbackground=insert_bg)
        self.output.config(bg=bg, fg=fg, insertbackground=insert_bg)
        self.toggle_btn.config(bg=bg, fg=fg)
        self.root.config(bg=bg)

    def clear_output(self):
        self.output.delete("1.0", tk.END)

    def reset_code(self):
        self.code_input.delete("1.0", tk.END)
        self.clear_output()

    def open_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("C Files", "*.c"), ("All Files", "*.*")])
        if file_path:
            with open(file_path, 'r') as f:
                code = f.read()
                self.code_input.delete("1.0", tk.END)
                self.code_input.insert(tk.END, code)

    def display_tokens(self):
        self.clear_output()
        tokens = lexer.tokenize(self.get_code())
        for tok in tokens:
            self.output.insert(tk.END, f"{tok}\n")

    def display_symbol_table(self):
        self.clear_output()
        try:
            table = symbol_table.generate(self.get_code())
            self.output.insert(tk.END, table)
        except Exception as e:
            self.output.insert(tk.END, f"Symbol table error: {e}")

    def display_tac(self):
        self.clear_output()
        try:
            tac = tac_generator.generate(self.get_code())
            if 'TAC generation failed' in tac:
                self.output.insert(tk.END, tac)
                return
            optimized = optimizer.optimize(tac)
            self.output.insert(tk.END, optimized)
        except Exception as e:
            self.output.insert(tk.END, f"TAC error: {e}")

    def display_assembly(self):
        self.clear_output()
        try:
            asm = code_generator.generate_assembly(self.get_code())
            self.output.insert(tk.END, asm)
        except Exception as e:
            self.output.insert(tk.END, f"Assembly error: {e}")

    def display_errors(self):
        self.clear_output()
        code = self.get_code()
        try:
            # Step 1: Clang output
            clang_output = check_with_clang(code)
            from error_handler import categorize_clang_output  # import here to avoid circular dependency
            formatted_clang_output = categorize_clang_output(clang_output)
            self.output.insert(tk.END, "🔍 Clang Analysis:\n")
            self.output.insert(tk.END, formatted_clang_output + "\n")

            # Step 2: AST-based semantic errors
            self.output.insert(tk.END, "\n🧠 Semantic Analysis:\n")
            import utils.ast as ast  # Local import to avoid GUI startup errors
            import error_handler
            ast_root = ast.build_ast(code)
            semantic_issues = error_handler.analyze_ast_errors(ast_root)
            for issue in semantic_issues:
                self.output.insert(tk.END, issue + "\n")

        except Exception as e:
            self.output.insert(tk.END, f"❌ Error running analysis: {e}")


    def display_ast(self):
        self.clear_output()
        result = ast.generate_ast(self.get_code())
        self.output.insert(tk.END, result)
        if os.path.exists("ast_output.png"):
            self.show_image("ast_output.png", "AST Tree")

    def display_dag(self):
        self.clear_output()
        try:
            result = dag.generate_dag(self.get_code())
            self.output.insert(tk.END, result)
            if os.path.exists("dag_output.png"):
                self.show_image("dag_output.png", "DAG Graph")
        except Exception as e:
            self.output.insert(tk.END, f"DAG error: {e}")

    def auto_recover(self):
        self.clear_output()
        code = self.get_code()

        import re
        lines = code.splitlines()
        recovered_lines = []
        declared_vars = set()
        brace_balance = 0
        warnings = []

        for i, line in enumerate(lines):
            original_line = line
            stripped = line.strip()

        # Fix == to = if not in if/while/for
            if "==" in stripped and not any(keyword in stripped for keyword in ["if", "while", "for"]):
                line = line.replace("==", "=  // fixed ==")
                warnings.append(f"Line {i+1}: Replaced '==' with '='")

        # Fix incomplete assignment (e.g., a = ;)
            if re.search(r'=\s*;', line):
                line = re.sub(r'=\s*;', '= 0;  // inserted missing RHS', line)
                warnings.append(f"Line {i+1}: Inserted missing RHS in assignment")

        # Fix return with no value
            if re.match(r'\s*return\s*$', stripped):
                line = "return 0;  // inserted missing return value"
                warnings.append(f"Line {i+1}: Inserted return value")

        # Fix missing semicolon at end of line
            if (
                stripped and
                not stripped.startswith("//") and
                not stripped.endswith(";") and
                not stripped.endswith("{") and
                not stripped.endswith("}") and
                ('=' in stripped or stripped.startswith("return") or re.match(r'\w+\s+\w+', stripped))
            ):
                line += ";  // inserted ;"
                warnings.append(f"Line {i+1}: Added missing semicolon")

        # Declare undeclared variable if assigning to it
            if '=' in line and ';' in line:
                lhs_part = line.split('=')[0].strip()
                var_candidate = lhs_part.split()[-1]
                if var_candidate.isidentifier() and var_candidate not in declared_vars and not any(
                    f"{var_candidate};" in s or f"{var_candidate} =" in s for s in recovered_lines
                ):
                    recovered_lines.append(f"int {var_candidate};  // inserted declaration")
                    declared_vars.add(var_candidate)
                    warnings.append(f"Line {i+1}: Declared undeclared variable '{var_candidate}'")

        # Track brace balance
            brace_balance += line.count("{") - line.count("}")

        # Fix unclosed conditions (if(x > 5)
            if re.match(r'^\s*(if|while|for)\s*\(.*[^)]$', stripped):
                line += ") {  // inserted missing ) and block"
                brace_balance += 1
                warnings.append(f"Line {i+1}: Closed unbalanced conditional/loop block")

            recovered_lines.append(line)

    # Add missing closing braces
        if brace_balance > 0:
            for b in range(brace_balance):
                recovered_lines.append("}  // inserted closing brace")
                warnings.append(f"Line EOF: Inserted missing '}}'")

        fixed_code = "\n".join(recovered_lines)

    # Show recovery report
        self.output.insert(tk.END, "✅ Full Recovery Applied:\n\n")
        self.output.insert(tk.END, "📌 Warnings & Fixes:\n")
        if warnings:
            for w in warnings:
                self.output.insert(tk.END, f"⚠️ {w}\n")
        else:
            self.output.insert(tk.END, "✅ No syntax issues found to fix.\n")

        self.output.insert(tk.END, "\n🛠️ Recovered Code:\n\n")
        self.output.insert(tk.END, fixed_code)

    def show_image(self, path, title="Graph"):
        try:
            top = tk.Toplevel(self.root)
            top.title(title)
            img = Image.open(path).resize((900, 600), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            label = tk.Label(top, image=photo)
            label.image = photo
            label.pack()
        except Exception as e:
            self.output.insert(tk.END, f"Image display error: {e}")

if __name__ == "__main__":
    root = tk.Tk()
    gui = CompilerGUI(root)
    root.mainloop()
