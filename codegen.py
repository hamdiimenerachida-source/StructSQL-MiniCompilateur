import os

from lexer import tokenize
from parser import parse
from semantic import analyze, find_attr, key

HERE = os.path.dirname(os.path.abspath(__file__))


def py_value(vtype, text, target_type=None):
    if vtype == "STRING":
        return text
    if vtype == "INTEGER":
        if target_type == "REAL":      
            return float(text)
        return int(text)
    return float(text)                


def make_schemas(symtab):
    lines = ["SCHEMAS = {"]
    for t in symtab.values():
        attrs = [(name, type_) for name, type_, _ in t["attrs"]]
        lines.append(f"    {t['name']!r}: {attrs!r},")
    lines.append("}")
    return lines


def make_insert(ins, table):
    values = []
    for (vtype, vvalue), attr in zip(ins["values"], table["attrs"]):
        values.append(py_value(vtype, vvalue, attr[1]))
    return f"insert({table['name']!r}, {values!r})"


def make_select(ins, table):
    if ins["cols"] is None:                     
        cols = [a[0] for a in table["attrs"]]
        shown = "*"
    else:
        cols = [find_attr(table, c)[0] for c in ins["cols"]]
        shown = ", ".join(cols)

    label = f"SELECT {shown} FROM {table['name']}"
    cond = None
    if ins["cond"] is not None:
        attr_name, op, (vtype, vvalue) = ins["cond"]
        attr = find_attr(table, attr_name)
        value = py_value(vtype, vvalue)
        cond = (attr[0], op, value)
        label += f" WHERE {attr[0]} {op} {value!r}"

    return (f"select({table['name']!r}, SCHEMAS[{table['name']!r}], "
            f"{cols!r}, {cond!r}, {label!r})")


def read_runtime():
    with open(os.path.join(HERE, "runtime.py"), encoding="utf-8") as f:
        return f.read()


def generate(program, symtab):
    lines = [read_runtime()]
    lines += make_schemas(symtab)
    
    for c in program["creates"]:
        name = symtab[key(c["table"])]["name"]
        lines.append(f"create_table({name!r})")

    for ins in program["instrs"]:
        table = symtab[key(ins["table"])]
        if ins["kind"] == "insert":
            lines.append(make_insert(ins, table))
        else:
            lines.append(make_select(ins, table))

    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import sys
    path = sys.argv[1] if len(sys.argv) > 1 else "tests/ok_exemple_complet.sql"
    source = open(path, encoding="utf-8").read()

    tokens, lex_errors = tokenize(source)
    program, syn_errors = parse(tokens)
    errors = lex_errors + syn_errors
    symtab = {}
    if not errors:
        symtab, sem_errors = analyze(program)
        errors = sem_errors

    if errors:
        print("Compilation impossible, erreurs :")
        for e in errors:
            print("  -", e)
    else:
        target = f"{program['name']}_gen.py"
        with open(target, "w", encoding="utf-8") as f:
            f.write(generate(program, symtab))
        print("Code genere dans :", target)
        print("Pour l'executer  : python", target)
