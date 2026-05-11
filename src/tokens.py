# tokens.py
# Aquí defino los tipos de token que el lexer va a producir.
# Lo separo en su propio archivo para no llenar el lexer de cosas.

from enum import Enum


class TokenType(Enum):
    # Palabras reservadas
    RULE = "RULE"
    IF = "IF"
    THEN = "THEN"
    AND = "AND"

    # Símbolos
    COLON = "COLON"      # :
    GT = "GT"            # >
    LT = "LT"            # <
    EQ = "EQ"            # =

    # Literales / nombres
    ID = "ID"
    VALUE = "VALUE"      # entero

    # Especiales
    NEWLINE = "NEWLINE"  # útil para separar reglas y estado
    EOF = "EOF"


class Token:
    """
    Representa un token: tipo, lexema, y la línea donde aparece
    (la columna no la guardo porque para los mensajes de error con la
    línea me alcanza).
    """

    def __init__(self, type_, lexeme, line):
        self.type = type_
        self.lexeme = lexeme
        self.line = line

    def __repr__(self):
        return f"Token({self.type.value}, {self.lexeme!r}, line={self.line})"
