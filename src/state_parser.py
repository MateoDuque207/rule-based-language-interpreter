# state_parser.py
# Parser del estado inicial. El formato es muy simple:
#
#   id = entero       -> asignacion de variable
#   id                -> fact activo
#
# Una linea por elemento. Reuso el lexer porque ya sabe leer ids y numeros.
#
# Devuelvo un dict con dos cosas:
#   - "vars": dict {id: int}
#   - "facts": set de ids inicialmente activos

from tokens import TokenType
from lexer import Lexer


class StateParseError(Exception):
    pass


def parse_state(text):
    if text is None or text.strip() == "":
        return {"vars": {}, "facts": set()}

    variables = {}
    facts = set()

    # voy linea por linea
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if line == "":
            continue

        # uso el lexer en la linea sola
        toks = Lexer(line).tokenize()
        # quito NEWLINEs (no deberia haber pero por si acaso) y EOF
        toks = [t for t in toks if t.type not in (TokenType.NEWLINE, TokenType.EOF)]

        if len(toks) == 1 and toks[0].type == TokenType.ID:
            facts.add(toks[0].lexeme)
        elif (len(toks) == 3
              and toks[0].type == TokenType.ID
              and toks[1].type == TokenType.EQ
              and toks[2].type == TokenType.VALUE):
            variables[toks[0].lexeme] = int(toks[2].lexeme)
        else:
            raise StateParseError(
                f"Linea de estado invalida: {raw_line!r}. "
                f"Se esperaba 'id' o 'id = entero'."
            )

    return {"vars": variables, "facts": facts}
