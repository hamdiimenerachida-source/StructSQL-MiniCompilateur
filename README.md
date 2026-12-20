# StructSQL – Mini-compilateur

Mini-compilateur pour **StructSQL**, un langage simple de type SQL (CREATE TABLE, INSERT, SELECT avec WHERE). Le projet analyse un programme StructSQL, vérifie sa validité, puis génère et exécute un programme Python qui manipule des fichiers `.dat`.

## Fonctionnalités

- Analyse lexicale (découpage en tokens)
- Analyse syntaxique (parser LL(1), descente récursive)
- Analyse sémantique (tables, attributs, types, tailles)
- Génération de code Python
- Exécution du programme généré
- Interface graphique (tkinter)

## Structure du projet

| Fichier | Rôle |
|---|---|
| `lexer.py` | Découpe le texte en tokens |
| `parser.py` | Vérifie la grammaire et construit la structure du programme |
| `semantic.py` | Vérifie le sens (tables, colonnes, types) et crée la table des symboles |
| `codegen.py` | Génère le programme Python |
| `runtime.py` | Fonctions d'exécution copiées dans le programme généré |
| `Gui.py` | Interface graphique |

## Prérequis

- Python 3.10 ou plus
- tkinter (inclus avec Python sur Windows et macOS)

## Lancer le projet

```bash
python Gui.py
```

Puis, dans l'interface :

1. Charger un fichier StructSQL (ou utiliser l'exemple).
2. Lancer l'analyse lexicale, syntaxique ou sémantique.
3. Générer le code Python.
4. Exécuter le programme généré.

## Exemple

```sql
PROGRAMME Universite;
CREATE TABLE Etudiant (id INTEGER, nom STRING[20], age INTEGER, moyenne REAL);
INSERT INTO Etudiant VALUES (1, 'benali', 21, 14.5);
SELECT * FROM Etudiant WHERE age > 20;
FIN
```