# lexer.py
# Analizador léxico hecho a mano. No uso regex porque el enunciado pide
# que el parser sea propio, y aunque el lexer no lo prohibe explícitamente,
# prefiero hacerlo a mano para que todo sea coherente.
#
# La idea: voy recorriendo el texto caracter por caracter y voy armando
# tokens. Salto espacios y comentarios (no hay comentarios en este lenguaje
# pero igual ignoro espacios "extra" como pide el enunciado).

from tokens import Token, TokenType


# Palabras reservadas. Son case-sensitive según el enunciado.
KEYWORDS = {
    "rule": TokenType.RULE,
    "if": TokenType.IF,
    "then": TokenType.THEN,
    "AND": TokenType.AND,
}


class LexerError(Exception):
    """Error léxico (carácter inválido, etc)."""
    pass


class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.tokens = []

    # --- helpers ---

    def _peek(self, offset=0):
        # devuelve el caracter en pos+offset o '' si me salgo
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return ""

    def _advance(self):
        c = self.source[self.pos]
        self.pos += 1
        if c == "\n":
            self.line += 1
        return c

    def _is_id_start(self, c):
        # según enunciado: lowercase letters, debe empezar con letra
        return "a" <= c <= "z"

    def _is_id_part(self, c):
        # letras minusculas, digitos o guion bajo
        return ("a" <= c <= "z") or ("0" <= c <= "9") or c == "_"

    def _is_digit(self, c):
        return "0" <= c <= "9"

    # --- lectura de tokens "compuestos" ---

    def _read_identifier_or_keyword(self):
        start = self.pos
        line = self.line
        while self.pos < len(self.source) and self._is_id_part(self._peek()):
            self._advance()
        lexeme = self.source[start:self.pos]

        # AND es palabra reservada pero está en mayúsculas, así que cuando
        # leo un identificador en minúsculas no puede ser AND. Aun así
        # uso el dict por uniformidad.
        if lexeme in KEYWORDS:
            return Token(KEYWORDS[lexeme], lexeme, line)
        return Token(TokenType.ID, lexeme, line)

    def _read_AND(self):
        # Caso especial: AND empieza con A mayúscula, que no es id válido.
        # Lo manejo aparte.
        start = self.pos
        line = self.line
        # consumo letras mayúsculas mientras hayan
        while self.pos < len(self.source) and "A" <= self._peek() <= "Z":
            self._advance()
        lexeme = self.source[start:self.pos]
        if lexeme == "AND":
            return Token(TokenType.AND, lexeme, line)
        # Si no es AND, es un error (no hay otros tokens en mayúsculas)
        raise LexerError(
            f"Token desconocido '{lexeme}' en linea {line}. "
            f"Solo 'AND' es valida en mayusculas."
        )

    def _read_number(self):
        start = self.pos
        line = self.line
        while self.pos < len(self.source) and self._is_digit(self._peek()):
            self._advance()
        lexeme = self.source[start:self.pos]
        return Token(TokenType.VALUE, lexeme, line)

    # --- método principal ---

    def tokenize(self):
        while self.pos < len(self.source):
            c = self._peek()

            # saltos de linea: los emito como NEWLINE porque son utiles
            # para separar reglas/estado, pero el parser puede colapsarlos.
            if c == "\n":
                self._advance()
                # solo emito un NEWLINE si el último no fue NEWLINE,
                # asi colapso lineas en blanco automaticamente
                if self.tokens and self.tokens[-1].type != TokenType.NEWLINE:
                    self.tokens.append(Token(TokenType.NEWLINE, "\\n", self.line - 1))
                continue

            # espacios y tabs => ignorar
            if c == " " or c == "\t" or c == "\r":
                self._advance()
                continue

            # identificador o palabra reservada (minusculas)
            if self._is_id_start(c):
                self.tokens.append(self._read_identifier_or_keyword())
                continue

            # AND (mayusculas)
            if "A" <= c <= "Z":
                self.tokens.append(self._read_AND())
                continue

            # numero
            if self._is_digit(c):
                self.tokens.append(self._read_number())
                continue

            # simbolos de un caracter
            line = self.line
            if c == ":":
                self._advance()
                self.tokens.append(Token(TokenType.COLON, ":", line))
                continue
            if c == ">":
                self._advance()
                self.tokens.append(Token(TokenType.GT, ">", line))
                continue
            if c == "<":
                self._advance()
                self.tokens.append(Token(TokenType.LT, "<", line))
                continue
            if c == "=":
                self._advance()
                self.tokens.append(Token(TokenType.EQ, "=", line))
                continue

            # cualquier otra cosa => error
            raise LexerError(f"Caracter invalido '{c}' en linea {self.line}")

        # quito un NEWLINE final si quedó al final, para que el EOF
        # no quede precedido por uno
        while self.tokens and self.tokens[-1].type == TokenType.NEWLINE:
            self.tokens.pop()

        self.tokens.append(Token(TokenType.EOF, "", self.line))
        return self.tokens
