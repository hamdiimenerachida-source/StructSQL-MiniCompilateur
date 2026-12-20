import os
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, scrolledtext, ttk

from lexer import tokenize
from parser import parse
from semantic import analyze
from codegen import generate

HERE = os.path.dirname(os.path.abspath(__file__))

EXEMPLE = "\n".join([
    "PROGRAMME Universite;",
    "CREATE TABLE Etudiant (id INTEGER, nom string[20], age INTEGER, moyenne REAL);",
    "INSERT INTO Etudiant VALUES (1,'benali', 21, 14.5);",
    "INSERT INTO Etudiant VALUES (2,'hadjmoussa', 22, 16.0);",
    "INSERT INTO Etudiant VALUES (3,'brahmi', 20, 11.5);",
    "SELECT * FROM Etudiant;",
    "SELECT id, moyenne FROM Etudiant;",
    "SELECT * FROM Etudiant WHERE age > 20;",
    "FIN",
    "",
])


def read_source(path):
    try:
        with open(path, encoding="utf-8-sig") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(path, encoding="cp1252") as f:
            return f.read()


class App:
    def __init__(self, root):
        self.root = root
        root.title("Mini-compilateur StructSQL")
        root.geometry("1200x680")
        root.minsize(1100, 500)

        self.workdir = HERE          
        self.program = None          
        self.symtab = None           
        self.generated_file = None   
        self.generated_from = None  

        self.make_buttons()
        self.make_text_areas()

    def make_buttons(self):
        bar = tk.Frame(self.root)
        bar.pack(fill="x", padx=8, pady=6)
        buttons = [
            ("1. Charger un fichier", self.load),
            ("2. Analyse lexicale", self.do_lex),
            ("3. Analyse syntaxique", self.do_syntax),
            ("4. Analyse semantique", self.do_semantic),
            ("5. Generer le code", self.do_generate),
            ("6. Executer", self.do_run),
        ]
        for text, command in buttons:
            tk.Button(bar, text=text, command=command).pack(side="left", padx=3)

    def make_text_areas(self):
        paned = tk.PanedWindow(self.root, orient="horizontal", sashrelief="raised")
        paned.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        left = tk.Frame(paned)
        tk.Label(left, text="Fichier source StructSQL", anchor="w").pack(fill="x")
        self.source = scrolledtext.ScrolledText(
            left, width=58, font=("Consolas", 11), undo=True, wrap="word")
        self.source.pack(fill="both", expand=True)
        self.source.insert("1.0", EXEMPLE)
        paned.add(left, minsize=380)

        right = tk.Frame(paned)
        self.nb = ttk.Notebook(right)
        self.nb.pack(fill="both", expand=True)
        self.messages = scrolledtext.ScrolledText(
            self.nb, width=70, font=("Consolas", 10), wrap="none")
        self.code = scrolledtext.ScrolledText(
            self.nb, width=70, font=("Consolas", 10), wrap="none")
        self.nb.add(self.messages, text="Messages")
        self.nb.add(self.code, text="Code généré")
        paned.add(right, minsize=420)

        self.messages.tag_config("err", foreground="#c0392b")
        self.messages.tag_config("ok", foreground="#1e8449")
        self.messages.tag_config("title", font=("Consolas", 10, "bold"))

    def get_source(self):
        return self.source.get("1.0", "end-1c")

    def clear(self):
        self.messages.delete("1.0", "end")
        self.nb.select(0)

    def say(self, text="", tag=None):
        self.messages.insert("end", text + "\n", tag)
        self.messages.see("end")

    def show_errors(self, title, errors):
        self.say(f"{title} ({len(errors)}) :", "err")
        for e in errors:
            self.say("  - " + e, "err")

    def analyse(self, until):
        """Lance les phases jusqu'a 'syntax' ou 'semantic'.
        Affiche les erreurs et renvoie False si une phase echoue."""
        tokens, lex_errors = tokenize(self.get_source())
        if lex_errors:
            self.show_errors("Erreurs lexicales", lex_errors)
            return False

        program, syn_errors = parse(tokens)
        if syn_errors:
            self.show_errors("Erreurs syntaxiques", syn_errors)
            return False
        self.program = program
        if until == "syntax":
            return True

        symtab, sem_errors = analyze(program)
        if sem_errors:
            self.show_errors("Erreurs semantiques", sem_errors)
            return False
        self.symtab = symtab
        return True

    def load(self):
        path = filedialog.askopenfilename(
            title="Charger un fichier StructSQL",
            filetypes=[("Fichiers StructSQL", "*.sql *.txt"), ("Tous les fichiers", "*.*")])
        if not path:
            return
        self.source.delete("1.0", "end")
        self.source.insert("1.0", read_source(path))
        self.workdir = os.path.dirname(os.path.abspath(path))
        self.clear()
        self.say(f"Fichier chargé : {path}", "ok")

    def do_lex(self):
        self.clear()
        tokens, errors = tokenize(self.get_source())
        self.say(f"Analyse lexicale : {len(tokens) - 1} token(s) reconnu(s)", "title")
        self.say(f"{'Ligne':>5}  {'Type':<8}  Valeur")
        for t in tokens:
            self.say(f"{t.line:>5}  {t.type:<8}  {t.value}")
        self.say()
        if errors:
            self.show_errors("Erreurs lexicales", errors)
        else:
            self.say("Aucune erreur lexicale.", "ok")

    def do_syntax(self):
        self.clear()
        self.say("Analyse syntaxique (LL(1), descente récursive)", "title")
        if self.analyse("syntax"):
            p = self.program
            self.say("Aucune erreur syntaxique : la structure est correcte.", "ok")
            self.say(f"Programme {p['name']} : {len(p['creates'])} table(s), "
                     f"{len(p['instrs'])} instruction(s) de manipulation.")

    def do_semantic(self):
        self.clear()
        self.say("Analyse sémantique", "title")
        if self.analyse("semantic"):
            self.say("Aucune erreur sémantique.", "ok")
            self.say()
            self.say("Table des symboles :", "title")
            for t in self.symtab.values():
                self.say(f"  {t['name']}")
                for name, type_, size in t["attrs"]:
                    taille = f"[{size}]" if size else ""
                    self.say(f"      {name:<12} {type_}{taille}")

    def do_generate(self):
        self.clear()
        self.say("Génération du code (langage cible : Python)", "title")
        if not self.analyse("semantic"):
            self.say()
            self.say("Génération impossible : corrigez les erreurs ci-dessus.", "err")
            return

        code = generate(self.program, self.symtab)
        target = os.path.join(self.workdir, f"{self.program['name']}_gen.py")
        with open(target, "w", encoding="utf-8") as f:
            f.write(code)

        self.generated_file = target
        self.generated_from = self.get_source()
        self.code.delete("1.0", "end")
        self.code.insert("1.0", code)
        self.say(f"Code généré : {target}", "ok")
        self.say("(voir l'onglet « Code généré »)")

    def do_run(self):
        self.clear()
        self.say("Exécution du programme généré", "title")
        if self.generated_file is None:
            self.say("Générez d'abord le code (bouton 5).", "err")
            return
        if self.generated_from != self.get_source():
            self.say("Le source a changé depuis la dernière génération : "
                     "cliquez d'abord sur « Générer le code ».", "err")
            return

        env = dict(os.environ, PYTHONIOENCODING="utf-8")
        try:
            result = subprocess.run(
                [sys.executable, self.generated_file], cwd=self.workdir,
                capture_output=True, text=True, encoding="utf-8",
                errors="replace", env=env, timeout=30)
        except subprocess.TimeoutExpired:
            self.say("Temps d'exécution dépassé (30 s).", "err")
            return

        self.say(result.stdout.rstrip())
        if result.returncode != 0 or result.stderr.strip():
            self.say()
            self.say(result.stderr.rstrip(), "err")

        for t in self.symtab.values():
            dat = os.path.join(self.workdir, t["name"] + ".dat")
            if os.path.exists(dat):
                self.say()
                self.say(f"Contenu de {t['name']}.dat :", "title")
                with open(dat, encoding="utf-8") as f:
                    self.say(f.read().rstrip())


if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()
