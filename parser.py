from lexer import tokenize

class SyntaxErr(Exception):
    pass

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0
        self.errors = []

    def peek(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        if tok.type != "EOF":
            self.pos += 1
        return tok

    def check(self, type_, value=None):
        tok = self.peek()
        return tok.type == type_ and (value is None or tok.value == value)

    def expect(self, type_, value=None):
        if self.check(type_, value):
            return self.advance()
        tok = self.peek()
        attendu = value if value else type_
        trouve = tok.value if tok.value else tok.type
        raise SyntaxErr(f"Ligne {tok.line} : attendu '{attendu}', trouvé '{trouve}'")

    def sync(self): 
        while not self.check("EOF") and not self.check("KEYWORD", "FIN"):
            if self.advance().value == ";":
                break

    def prog(self):
        program = {"name": None, "creates": [], "instrs": []} 
        try:
            self.expect("KEYWORD", "PROGRAMME")
            program["name"] = self.expect("IDENT").value
            self.expect("SEP", ";")
        except SyntaxErr as e:
            self.errors.append(str(e))
            self.sync()

        program["creates"] = self.decls()
        program["instrs"] = self.instrs()

        try:
            self.expect("KEYWORD", "FIN")
            if not self.check("EOF"):
                tok = self.peek()
                raise SyntaxErr(f"Ligne {tok.line} : contenu après FIN : '{tok.value}'")
        except SyntaxErr as e:
            self.errors.append(str(e))
        return program


    def decls(self):
        creates = []
        while self.check("KEYWORD", "CREATE"):
            try:
                creates.append(self.create_stmt())
            except SyntaxErr as e:
                self.errors.append(str(e))
                self.sync()
        return creates

    def create_stmt(self):
        line = self.expect("KEYWORD", "CREATE").line
        self.expect("KEYWORD", "TABLE")
        name = self.expect("IDENT").value
        self.expect("SEP", "(")
        attrs = self.attrs()
        self.expect("SEP", ")")
        self.expect("SEP", ";")
        return {"table": name, "attrs": attrs, "line": line}

    def attrs(self):
        result = [self.attr()]
        while self.check("SEP", ","):
            self.advance()
            result.append(self.attr())
        return result

    def attr(self):
        name = self.expect("IDENT").value
        type_ = self.expect("TYPE").value
        size = None
        if self.check("SEP", "["):
            self.advance()
            size = int(self.expect("INT").value)
            self.expect("SEP", "]")
        return (name, type_, size)

    def instrs(self):
        instrs = []
        while not self.check("KEYWORD", "FIN") and not self.check("EOF"):
            try:
                if self.check("KEYWORD", "INSERT"):
                    instrs.append(self.insert_stmt())
                elif self.check("KEYWORD", "SELECT"):
                    instrs.append(self.select_stmt())
                elif self.check("KEYWORD", "CREATE"):
                    tok = self.peek()
                    raise SyntaxErr(f"Ligne {tok.line} : CREATE TABLE doit précéder "
                                    f"les instructions INSERT / SELECT")
                else:
                    tok = self.peek()
                    raise SyntaxErr(f"Ligne {tok.line} : instruction inattendue '{tok.value}'")
            except SyntaxErr as e:
                self.errors.append(str(e))
                self.sync()
        return instrs

    def insert_stmt(self):
        line = self.expect("KEYWORD", "INSERT").line
        self.expect("KEYWORD", "INTO")
        name = self.expect("IDENT").value
        self.expect("KEYWORD", "VALUES")
        self.expect("SEP", "(")
        values = [self.val()]                
        while self.check("SEP", ","):         
            self.advance()
            values.append(self.val())
        self.expect("SEP", ")")
        self.expect("SEP", ";")
        return {"kind": "insert", "table": name, "values": values, "line": line}

    def val(self):
        tok = self.peek()
        if tok.type == "INT":
            self.advance()
            return ("INTEGER", tok.value)
        if tok.type == "REAL":
            self.advance()
            return ("REAL", tok.value)
        if tok.type == "STRING":
            self.advance()
            return ("STRING", tok.value)
        trouve = tok.value if tok.value else tok.type
        raise SyntaxErr(f"Ligne {tok.line} : valeur attendue (entier, réel ou chaîne), trouvé '{trouve}'")

    def select_stmt(self):
        line = self.expect("KEYWORD", "SELECT").line
        cols = self.sel_list()
        self.expect("KEYWORD", "FROM")
        name = self.expect("IDENT").value
        cond = self.cond()
        self.expect("SEP", ";")
        return {"kind": "select", "table": name, "cols": cols, "cond": cond, "line": line}

    def sel_list(self):
        if self.check("SEP", "*"):
            self.advance()
            return None                        
        cols = [self.expect("IDENT").value]
        while self.check("SEP", ","):
            self.advance()
            cols.append(self.expect("IDENT").value)
        return cols

    def cond(self):
        if self.check("KEYWORD", "WHERE"):
            self.advance()
            attr = self.expect("IDENT").value
            op = self.expect("OP").value
            return (attr, op, self.val())
        return None


def parse(tokens):
    p = Parser(tokens)
    program = p.prog()
    return program, p.errors


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "tests/ok_exemple_complet.sql"
    source = open(path, encoding="utf-8").read()

    tokens, lex_errors = tokenize(source)
    program, syn_errors = parse(tokens)

    print("Erreurs lexicales  :", lex_errors if lex_errors else "aucune")
    print("Erreurs syntaxiques:", syn_errors if syn_errors else "aucune")
    if not lex_errors and not syn_errors:
        print("Programme :", program["name"])
        for c in program["creates"]:
            print("  CREATE", c["table"], c["attrs"])
        for i in program["instrs"]:
            print(" ", i)