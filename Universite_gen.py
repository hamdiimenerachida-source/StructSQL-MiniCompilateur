import shlex

OPS = {
    "=": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    ">": lambda a, b: a > b,
    "<=": lambda a, b: a <= b,
    ">=": lambda a, b: a >= b,
}


def quote(text):
    if text == "" or any(c.isspace() or c in "\"'\\" for c in text):
        escaped = text.replace("\\", "\\\\").replace('"', '\\"')
        return '"' + escaped + '"'
    return text


def convert(text, type_):
    if type_ == "INTEGER":
        return int(text)
    if type_ == "REAL":
        return float(text)
    return text


def read_rows(table, types):
    rows = []
    with open(table + ".dat", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                parts = shlex.split(line)
                rows.append([convert(p, t) for p, t in zip(parts, types)])
    return rows


def create_table(table):
    open(table + ".dat", "w", encoding="utf-8").close()
    print("Table", table, "creee ->", table + ".dat")


def insert(table, values):
    parts = []
    for v in values:
        if isinstance(v, str):
            parts.append(quote(v))
        else:
            parts.append(str(v))
    with open(table + ".dat", "a", encoding="utf-8") as f:
        f.write(" ".join(parts) + "\n")
    print("1 ligne inseree dans", table)


def select(table, attrs, cols, cond, label):
    names = [a[0] for a in attrs]
    types = [a[1] for a in attrs]
    rows = read_rows(table, types)

    if cond is not None:
        k = names.index(cond[0])
        rows = [r for r in rows if OPS[cond[1]](r[k], cond[2])]

    idx = [names.index(c) for c in cols]
    cells = [[str(r[i]) for i in idx] for r in rows]

    widths = []
    for j, c in enumerate(cols):
        longest = len(c)
        for row in cells:
            longest = max(longest, len(row[j]))
        widths.append(longest)

    print()
    print(label)
    print("  ".join(c.ljust(w) for c, w in zip(cols, widths)))
    print("  ".join("-" * w for w in widths))
    for row in cells:
        print("  ".join(v.ljust(w) for v, w in zip(row, widths)))
    print("(" + str(len(rows)) + " ligne(s))")

SCHEMAS = {
    'Etudiant': [('id', 'INTEGER'), ('nom', 'STRING'), ('age', 'INTEGER'), ('moyenne', 'REAL')],
}
create_table('Etudiant')
insert('Etudiant', [1, 'benali', 21, 14.5])
insert('Etudiant', [2, 'hadjmoussa', 22, 16.0])
insert('Etudiant', [3, 'brahmi', 20, 11.5])
select('Etudiant', SCHEMAS['Etudiant'], ['id', 'nom', 'age', 'moyenne'], None, 'SELECT * FROM Etudiant')
select('Etudiant', SCHEMAS['Etudiant'], ['id', 'moyenne'], None, 'SELECT id, moyenne FROM Etudiant')
select('Etudiant', SCHEMAS['Etudiant'], ['id', 'nom', 'age', 'moyenne'], ('age', '>', 20), 'SELECT * FROM Etudiant WHERE age > 20')
