import customtkinter as ctk
from tkinter import scrolledtext, PanedWindow, HORIZONTAL
import math, sympy as sp, re, statistics as stats
from datetime import datetime

ctk.set_default_color_theme("blue") 

class NexusTitanV5:
    def __init__(self, root):
        self.root = root
        self.root.title(" CS-PRO CALCULATOR")
        self.root.geometry("420x580") 
        self.root.configure(fg_color="#050505")
        
        self.PI_VAL = str(math.pi)
        self.history_visible = False
        self.trig_mode = "Deg"
        self.current_mode = "Dark"
        
        self.theme = {
            "Dark": {
                "bg": "#020617", "panel": "#0F172A", "acc": "#2DD4BF", 
                "err": "#F43F5E", "txt": "#F8FAFC", "dim": "#1E293B", "num": "#0F172A"
            },
            "Light": {
                "bg": "#F8FAFC", "panel": "#FFFFFF", "acc": "#6366F1", 
                "err": "#E11D48", "txt": "#698EEB", "dim": "#F1F5F9", "num": "#FFFFFF"
            }
        }

        ctk.set_appearance_mode("Dark")
        self.colors = self.theme["Dark"]

        self.header = ctk.CTkFrame(self.root, fg_color="transparent")
        self.header.pack(fill="x", pady=(5, 0))
        self.brand_lbl = ctk.CTkLabel(self.header, text="The Next Generation Multi-Utility Computational Engine", font=("Impact", 12), text_color="#444")
        self.brand_lbl.pack()

        self.paned_window = PanedWindow(self.root, orient=HORIZONTAL, bg="#050505", bd=0, sashwidth=4)
        self.paned_window.pack(fill="both", expand=True)

        self.calc_area = ctk.CTkFrame(self.paned_window, fg_color="transparent", width=420)
        self.paned_window.add(self.calc_area)
        self.calc_area.pack_propagate(False)

        self.hist_panel = ctk.CTkFrame(self.paned_window, fg_color=self.colors["panel"])

        self.display = ctk.CTkEntry(self.calc_area, font=("Consolas", 28), height=60, corner_radius=0, 
                                    fg_color="transparent", border_width=0, justify="right")
        self.display.pack(fill="x", padx=15, pady=10)
        
        self.root.bind('<Return>', self.smart_enter)

        self.tab_container = ctk.CTkFrame(self.calc_area, fg_color="transparent")
        self.tab_container.pack(fill="x", padx=10)
        self.row1 = ctk.CTkFrame(self.tab_container, fg_color="transparent"); self.row1.pack(fill="x")
        self.row2 = ctk.CTkFrame(self.tab_container, fg_color="transparent"); self.row2.pack(fill="x", pady=1)
        
        self.modes = ["Basic", "Sci", "Algebra", "Bank", "Stats", "Health", "Units", "ML"]
        self.mode_btns = {}
        for i, m in enumerate(self.modes):
            target_row = self.row1 if i < 4 else self.row2
            b = ctk.CTkButton(target_row, text=m, width=95, height=26, font=("Arial", 10, "bold"), command=lambda mode=m: self.switch_mode(mode))
            b.pack(side="left", padx=1, expand=True)
            self.mode_btns[m] = b

        self.grid_frame = ctk.CTkFrame(self.calc_area, fg_color="transparent")
        self.grid_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.bottom_nav = ctk.CTkFrame(self.root, fg_color=self.colors["panel"], height=35)
        self.bottom_nav.pack(fill="x", side="bottom")
        self.theme_btn = ctk.CTkButton(self.bottom_nav, text="🌓 THEME", width=100, height=28, command=self.toggle_theme)
        self.theme_btn.pack(side="left", padx=15, pady=3)
        self.hist_btn = ctk.CTkButton(self.bottom_nav, text="LOG", width=80, height=28, command=self.toggle_history)
        self.hist_btn.pack(side="right", padx=15, pady=3)

        self.switch_mode("Basic")
        self.update_styles()

    def update_styles(self):
        self.root.configure(fg_color=self.colors["bg"])
        self.paned_window.configure(bg=self.colors["bg"])
        self.bottom_nav.configure(fg_color=self.colors["panel"])
        self.display.configure(text_color=self.colors["txt"])
        self.theme_btn.configure(fg_color=self.colors["dim"], text_color=self.colors["acc"])
        self.hist_btn.configure(fg_color=self.colors["dim"], text_color=self.colors["acc"])
        if hasattr(self, 'hist_log'):
            self.hist_log.configure(bg=self.colors["panel"], fg=self.colors["txt"] if self.current_mode == "Light" else self.colors["acc"])

    def switch_mode(self, mode):
        self.active_calc_mode = mode
        for m, b in self.mode_btns.items():
            is_active = (m == mode)
            b.configure(fg_color=self.colors["acc"] if is_active else self.colors["dim"], 
                        text_color="#FFFFFF" if is_active else self.colors["txt"])

        for w in self.grid_frame.winfo_children(): w.destroy()
        for i in range(4): self.grid_frame.grid_columnconfigure(i, weight=1, uniform="equal")

        layout = {
            "Basic": [('C', 'DEL', '%', '/'), ('7', '8', '9', '*'), ('4', '5', '6', '-'), ('1', '2', '3', '+'), ('π', '0', '.', '=')],
            "Sci": [('sin', 'cos', 'tan', self.trig_mode), ('log', 'ln', '√', '∛'), ('!', '(', ')', '^'), ('7', '8', '9', 'C'), ('4', '5', '6', 'DEL'), ('1', '2', '3', '0'), ('.', '+', '-', '=')],
            "Algebra": [('x', 'LCM', 'HCF', 'FACTORS'), ('7', '8', '9', 'MULTIPLES'), ('4', '5', '6', 'SOLVE'), ('1', '2', '3', 'SIMP'), (',', '(', ')', 'C'), ('DEL', '^', '', '=')],
            "Bank": [('ROI', 'SIP', 'RD', 'EX'), ('7', '8', '9', 'C'), ('4', '5', '6', 'DEL'), ('1', '2', '3', '0'), ('.', ',', '(', ')')],
            "Stats": [('MEAN', 'MEDIAN', 'MODE', 'SD'), ('7', '8', '9', 'C'), ('4', '5', '6', 'DEL'), ('1', '2', '3', '0'), ('.', ',', '', 'EX')],
            "Health": [('BMI', 'BMR', 'EX', 'C'), ('7', '8', '9', 'DEL'), ('4', '5', '6', ','), ('1', '2', '3', '0'), ('.', '', '', '')],
            "Units": [('m⇄km', 'mm⇄m', '°C⇄°F', 'C'), ('7', '8', '9', 'DEL'), ('4', '5', '6', 'sec⇄min'), ('1', '2', '3', 'min⇄hr'), ('°C⇄K', '0', '.', '=')],
            "ML": [('BIN', 'HEX', 'OCT', 'DEC'), ('7', '8', '9', 'C'), ('4', '5', '6', 'DEL'), ('1', '2', '3', '0'), ('.', '(', ')', '=')]
        }

        for r, row in enumerate(layout.get(mode, [])):
            for c, txt in enumerate(row):
                if not txt: continue
                is_num = txt.isdigit() or txt == '.'
                bg = self.colors["num"] if is_num else self.colors["dim"]
                btn_txt_color = self.colors["txt"]
                if txt in ['=', 'SOLVE', 'SIMP', 'MEAN', 'MEDIAN', 'MODE', 'SD', 'ROI', 'SIP', 'RD', 'BMI', 'BMR', 'LCM', 'HCF', 'FACTORS', 'MULTIPLES', 'DEC'] or '⇄' in txt: 
                    bg = self.colors["acc"]; btn_txt_color = "#FFFFFF"
                elif txt in ['C', 'DEL']: 
                    bg = self.colors["err"]; btn_txt_color = "#FFFFFF"
                btn = ctk.CTkButton(self.grid_frame, text=txt, font=("Arial", 12, "bold"), fg_color=bg, text_color=btn_txt_color, height=42, command=lambda t=txt: self.handle(t))
                btn.grid(row=r, column=c, padx=2, pady=2, sticky="nsew")

    def handle(self, t):
        if t == "C": self.display.delete(0, "end")
        elif t == "DEL": self.display.delete(len(self.display.get())-1)
        elif t == "=": self.smart_enter(None)
        elif "⇄" in t: self.unit_convert(t)
        elif t in ["Deg", "Rad"]:
            self.trig_mode = "Rad" if self.trig_mode == "Deg" else "Deg"
            self.switch_mode("Sci")
        elif t in ["sin", "cos", "tan", "log", "ln", "√", "∛"]: self.display.insert("end", f"{t}(")
        elif t in ["ROI", "SIP", "RD", "MEAN", "MEDIAN", "MODE", "SD", "BIN", "HEX", "OCT", "DEC", "BMI", "BMR", "LCM", "HCF", "FACTORS", "MULTIPLES"]: 
            if self.active_calc_mode == "Algebra": self.solve_algebra(t.lower())
            else: self.execute_logic(t)
        elif t in ["SOLVE", "SIMP"]: self.solve_algebra(t.lower())
        elif t == "EX": self.show_instructions()
        else: self.display.insert("end", t)

    def calculate(self):
        raw = self.display.get()
        if not raw: return
        try:
            expr = raw.replace('log(', 'math.log10(').replace('ln(', 'math.log(')
            expr = expr.replace('%', '/100').replace('^', '**').replace('π', self.PI_VAL).replace('√', 'math.sqrt').replace('∛', 'math.cbrt')
            if '!' in expr: expr = re.sub(r'(\d+)!', r'math.factorial(\1)', expr)
            for f in ['sin', 'cos', 'tan']:
                if self.trig_mode == "Deg": expr = re.sub(rf'{f}\(([^)]+)\)', rf'math.{f}(math.radians(\1))', expr)
                else: expr = expr.replace(f, f"math.{f}")
            res = eval(expr, {"math": math, "__builtins__": None})
            self.log_history(raw, round(res, 8) if isinstance(res, float) else res)
        except Exception: self.log_history(raw, "Error")

    def unit_convert(self, op):
        """OPERATIONAL UNIT CONVERTER LOGIC"""
        try:
            val = float(self.display.get())
            res = 0
            if op == 'm⇄km': res = val / 1000
            elif op == 'mm⇄m': res = val / 1000
            elif op == '°C⇄°F': res = (val * 9/5) + 32
            elif op == '°C⇄K': res = val + 273.15
            elif op == 'sec⇄min': res = val / 60
            elif op == 'min⇄hr': res = val / 60
            
            self.log_history(f"{val} ({op})", round(res, 4))
        except: 
            self.log_history("Unit Error", "Invalid Input")

    def solve_algebra(self, mode="simp"):
        try:
            raw = self.display.get()
            clean = raw.replace('^', '**')
            clean = re.sub(r'(\d)([a-zA-Z])', r'\1*\2', clean)
            if mode == "solve":
                if '=' in clean:
                    parts = clean.split('=')
                    eq = sp.Eq(sp.sympify(parts[0]), sp.sympify(parts[1]))
                else: eq = sp.Eq(sp.sympify(clean), 0)
                res = sp.solve(eq)
                self.log_history(f"SOLVE: {raw}", res)
            elif mode == "simp":
                res = sp.simplify(sp.sympify(clean))
                self.log_history(f"SIMP: {raw}", str(res).replace('**', '^').replace('*', ''))
            elif mode == "factors":
                if clean.isdigit():
                    num = int(clean)
                    f_dict = sp.factorint(num)
                    res = []
                    for p, e in f_dict.items(): res.extend([p] * e)
                else: res = sp.factor(sp.sympify(clean))
                self.log_history(f"FACTOR: {raw}", res)
            elif mode == "multiples":
                expr = sp.sympify(clean)
                res = [expr * i for i in range(1, 16)]
                self.log_history(f"MULTIPLES (1-15): {raw}", res)
            elif mode in ["lcm", "hcf"]:
                exprs = [sp.sympify(e.strip()) for e in clean.split(',')]
                res = sp.gcd(exprs) if mode == "hcf" else sp.lcm(exprs)
                self.log_history(f"{mode.upper()}: {raw}", res)
        except Exception: self.log_history("Algebra Error", "Syntax Error")

    def execute_logic(self, t):
        try:
            raw_input = self.display.get()
            if t == "DEC":
                if raw_input.startswith("0b"): res = int(raw_input, 2)
                elif raw_input.startswith("0x"): res = int(raw_input, 16)
                elif raw_input.startswith("0o"): res = int(raw_input, 8)
                else: res = int(raw_input)
            else:
                vals = [float(x) for x in raw_input.split(',')]
                res = 0
                if t == "ROI": res = round((vals[0] * vals[1] * vals[2]) / 100, 2)
                elif t == "SIP":
                    p, ann_rate, yrs = vals[0], vals[1], vals[2]
                    i = (ann_rate / 100) / 12; n = yrs * 12
                    res = round(p * (((1 + i)**n - 1) / i) * (1 + i), 2)
                elif t == "RD":
                    p, ann_rate, yrs = vals[0], vals[1], vals[2]
                    n_q = (yrs * 12) / 3; i = ann_rate / 400
                    res = round(p * ((pow(1 + i, n_q) - 1) / (1 - pow(1 + i, -1/3))), 2)
                elif t == "BMR":
                    w, h, a, g = vals[0], vals[1], vals[2], vals[3]
                    res = round((88.362 + (13.397 * w) + (4.799 * h) - (5.677 * a)) if g == 1 else (447.593 + (9.247 * w) + (3.098 * h) - (4.330 * a)), 2)
                elif t == "BMI": res = round(vals[1] / ((vals[0]/100)**2), 2)
                elif t in ["MEAN", "MEDIAN", "MODE", "SD"]:
                    if t == "MEAN": res = stats.mean(vals)
                    elif t == "MEDIAN": res = stats.median(vals)
                    elif t == "MODE": res = stats.multimode(vals)
                    elif t == "SD": res = round(stats.stdev(vals), 4) if len(vals) > 1 else 0
                elif t == "BIN": res = bin(int(vals[0]))
                elif t == "HEX": res = hex(int(vals[0]))
                elif t == "OCT": res = oct(int(vals[0]))
            
            self.log_history(t, res)
        except Exception: self.log_history(t, "Input Error")

    def log_history(self, tag, res):
        self.display.delete(0, "end"); self.display.insert(0, str(res))
        if hasattr(self, 'hist_log'):
            time_now = datetime.now().strftime("%H:%M:%S")
            self.hist_log.insert("end", f"[{time_now}] {tag}:\n{res}\n{'-'*30}\n")
            self.hist_log.see("end")

    def show_instructions(self):
        manuals = {"Bank": "ROI: P, R, T\nSIP/RD: Monthly, Rate, Years", "ML": "DEC: Auto-detects 0b, 0x, 0o prefixes.", "Stats": "MEAN/MEDIAN/MODE/SD: Enter comma-separated numbers"}
        content = manuals.get(self.active_calc_mode, "BMI:Height = height (in cm),\n Weight = body weight (in kg),Age = age (in years)\n BMR:Height = height (in cm),\nWeight = body weight (in kg),\n Age = age (in years),\n Gender = 1 for male, 0 for female")
        self.log_history("MANUAL", content)

    def toggle_theme(self):
        self.current_mode = "Light" if self.current_mode == "Dark" else "Dark"; ctk.set_appearance_mode(self.current_mode)
        self.colors = self.theme[self.current_mode]; self.update_styles(); self.switch_mode(self.active_calc_mode)

    def toggle_history(self):
        if not self.history_visible:
            self.root.geometry("820x580"); self.paned_window.add(self.hist_panel)
            self.hist_log = scrolledtext.ScrolledText(self.hist_panel, font=("Consolas", 10), borderwidth=0, bg=self.colors["panel"], fg=self.colors["txt"] if self.current_mode == "Light" else self.colors["acc"])
            self.hist_log.pack(fill="both", expand=True, padx=2, pady=2)
        else: self.paned_window.forget(self.hist_panel); self.root.geometry("420x580")
        self.history_visible = not self.history_visible

    def smart_enter(self, event):
        if self.active_calc_mode == "Algebra": self.solve_algebra(mode="solve")
        else: self.calculate()

if __name__ == "__main__":
    root = ctk.CTk(); app = NexusTitanV5(root); root.mainloop()