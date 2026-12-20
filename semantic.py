from lexer import tokenize
from parser import parse

NUMERIC = ("INTEGER", "REAL")


def key(name):
    return name.lower()


def compatible(attr_type, value_type):
    if attr_type == value_type:
        return True
    return attr_type == "REAL" and value_type == "INTEGER"


def comparable(attr_type, value_type):
    if attr_type in NUMERIC:
        return value_type in NUMERIC
    return value_type == "STRING"


def find_attr(table, name):
    for attr in table["attrs"]:
        if key(attr[0]) == key(name):
            return attr
    return None


def analyze(program):
    symtab = {}
    errors = []

    for c in program["creates"]:
        line = c["line"]
        if key(c["table"]) in symtab:
            errors.append(f"Ligne {line} : table '{c['table']}' déjà déclarée")
            continue
        seen = set()
        for name, type_, size in c["attrs"]:
            if key(name) in seen:
                errors.append(f"Ligne {line} : attribut '{name}' déclaré deux fois "
                            f"dans la table '{c['table']}'")
            seen.add(key(name))
            if size is not None and type_ != "STRING":
                errors.append(f"Ligne {line} : la taille [{size}] n'est permise "
                            f"que pour le type STRING (attribut '{name}')")
            if size is not None and size <= 0:
                errors.append(f"Ligne {line} : taille invalide [{size}] pour '{name}'")
        symtab[key(c["table"])] = {"name": c["table"], "attrs": c["attrs"]}

    for ins in program["instrs"]:
        line = ins["line"]
        table = symtab.get(key(ins["table"]))
        if table is None:
            errors.append(f"Ligne {line} : table '{ins['table']}' non déclarée")
            continue

        if ins["kind"] == "insert":
            attrs, values = table["attrs"], ins["values"]
            if len(values) != len(attrs):
                errors.append(f"Ligne {line} : {len(values)} valeur(s) fournie(s), "
                            f"{len(attrs)} attendue(s) pour la table '{table['name']}'")
                continue
            for (name, type_, size), (vtype, vvalue) in zip(attrs, values):
                if not compatible(type_, vtype):
                    errors.append(f"Ligne {line} : l'attribut '{name}' est de type {type_}, "
                                f"valeur reçue {vvalue!r} de type {vtype}")
                elif vtype == "STRING" and size is not None and len(vvalue) > size:
                    errors.append(f"Ligne {line} : la chaîne {vvalue!r} dépasse la taille "
                                f"[{size}] de l'attribut '{name}'")

        else:  
            if ins["cols"] is not None:
                for col in ins["cols"]:
                    if find_attr(table, col) is None:
                        errors.append(f"Ligne {line} : attribut '{col}' inexistant "
                                    f"dans la table '{table['name']}'")
            if ins["cond"] is not None:
                attr_name, op, (vtype, vvalue) = ins["cond"]
                attr = find_attr(table, attr_name)
                if attr is None:
                    errors.append(f"Ligne {line} : attribut '{attr_name}' inexistant "
                                f"dans la table '{table['name']}' (condition WHERE)")
                elif not comparable(attr[1], vtype):
                    errors.append(f"Ligne {line} : condition invalide : '{attr_name}' "
                                f"({attr[1]}) comparé à {vvalue!r} ({vtype})")

    return symtab, errors


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "tests/ok_exemple_complet.sql"
    source = open(path, encoding="utf-8").read()

    tokens, lex_errors = tokenize(source)
    program, syn_errors = parse(tokens)
    print("Erreurs lexicales   :", lex_errors if lex_errors else "aucune")
    print("Erreurs syntaxiques :", syn_errors if syn_errors else "aucune")

    if not lex_errors and not syn_errors:
        symtab, sem_errors = analyze(program)
        print("Erreurs sémantiques :", "aucune" if not sem_errors else "")
        for e in sem_errors:
            print("  -", e)
        print("Table des symboles :")
        for t in symtab.values():
            print("  ", t["name"], t["attrs"])