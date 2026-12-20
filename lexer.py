KEYWORDS = {"PROGRAMME", "FIN", "CREATE", "TABLE", "INSERT",
            "INTO", "VALUES", "SELECT", "FROM", "WHERE"}
TYPES = {"INTEGER", "REAL", "STRING"}
QUOTES = "'’‘"          
SEPARATORS = ";,()*[]"

class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"({self.type}, {self.value!r}, ligne {self.line})"


def is_letter(c):
    return c.isascii() and c.isalpha()


def is_digit(c):
    return c.isascii() and c.isdigit()


def tokenize(text):
    tokens, errors = [], []
    i, n, line = 0, len(text), 1

    while i < n:
        c = text[i]
        if c == "\n":
            line += 1
            i += 1
        elif c in " \t\r":
            i += 1

        elif is_letter(c):
            start = i
            while i < n and (is_letter(text[i]) or is_digit(text[i])):
                i += 1
            word = text[start:i]
            up = word.upper()
            if up in KEYWORDS:
                tokens.append(Token("KEYWORD", up, line))
            elif up in TYPES:
                tokens.append(Token("TYPE", up, line))
            else:
                tokens.append(Token("IDENT", word, line))

        elif is_digit(c):
            start = i
            while i < n and is_digit(text[i]):
                i += 1
            if i < n and text[i] == ".":
                i += 1
                if i < n and is_digit(text[i]):
                    while i < n and is_digit(text[i]):
                        i += 1
                    if i < n and text[i] == ".":    
                        errors.append(f"Ligne {line} : réel mal formé '{text[start:i + 1]}'")
                        i += 1
                    else:
                        tokens.append(Token("REAL", text[start:i], line))
                else:                                 
                    errors.append(f"Ligne {line} : réel mal formé '{text[start:i]}'")
            else:
                tokens.append(Token("INT", text[start:i], line))
        elif c in QUOTES:
            i += 1
            start = i
            while i < n and text[i] not in QUOTES and text[i] != "\n":
                i += 1
            if i < n and text[i] in QUOTES:
                tokens.append(Token("STRING", text[start:i], line))
                i += 1
            else:
                errors.append(f"Ligne {line} : chaîne non fermée")
        elif c == "=":
            tokens.append(Token("OP", "=", line))
            i += 1
        elif c == "!":
            if i + 1 < n and text[i + 1] == "=":
                tokens.append(Token("OP", "!=", line))
                i += 2
            else:
                errors.append(f"Ligne {line} : '!' seul (attendu '!=')")
                i += 1
        elif c in "<>":
            if i + 1 < n and text[i + 1] == "=":
                tokens.append(Token("OP", c + "=", line))
                i += 2
            else:
                tokens.append(Token("OP", c, line))
                i += 1
        elif c in SEPARATORS:
            tokens.append(Token("SEP", c, line))
            i += 1
        else:
            errors.append(f"Ligne {line} : caractère inconnu '{c}'")
            i += 1
    tokens.append(Token("EOF", "", line))
    return tokens, errors

if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "tests/ok_exemple_complet.sql"
    source = open(path, encoding="utf-8").read()
    toks, errs = tokenize(source)
    for t in toks:
        print(t)
    print("Erreurs :", errs if errs else "aucune")