# parser.py
# Parser LL(1) implementado por descenso recursivo (recursive descent).
#
# La gramatica original del enunciado no es LL(1):
#
#   Cond -> Cond AND Cond | Atom
#
# tiene recursion izquierda. La transformo eliminandola:
#
#   Cond  -> Atom Cond'
#   Cond' -> AND Atom Cond' | epsilon
#
# Esto la vuelve LL(1) y ademas hace que AND sea asociativo a la izquierda
# (que es lo que uno esperaria). El AST resultante para "a AND b AND c"
# queda como And(And(a,b), c).
#
# Tambien hay que factorizar Atom porque "id" y "id RelOp value" comparten
# el prefijo id:
#
#   Atom     -> id AtomTail
#   AtomTail -> RelOp value | epsilon
#
# Asi ya queda LL(1). Lo verifique calculando FIRST y FOLLOW a mano:
#
#   FIRST(Program)  = {rule, epsilon}
#   FIRST(RuleList) = {rule, epsilon}
#   FIRST(Rule)     = {rule}
#   FIRST(Cond)     = FIRST(Atom) = {id}
#   FIRST(Cond')    = {AND, epsilon}
#   FIRST(Atom)     = {id}
#   FIRST(AtomTail) = {>, <, =, epsilon}
#   FIRST(RelOp)    = {>, <, =}
#   FIRST(Action)   = {id}
#
#   FOLLOW(Cond)    = {then}
#   FOLLOW(Cond')   = FOLLOW(Cond) = {then}
#   FOLLOW(Atom)    = {AND, then}
#   FOLLOW(AtomTail)= {AND, then}
#
# Las intersecciones FIRST/FIRST y FIRST/FOLLOW estan vacias en cada
# produccion con alternativas, asi que es LL(1). Listo.

from tokens import TokenType
from ast_nodes import (
    Program, Rule, Conjunction, Comparison, Fact, Action,
)


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        # Filtro NEWLINEs porque para la gramatica de reglas no son
        # significativos (el lexer ya los uso solo para colapsar espacios).
        # El enunciado dice que hay que ignorar whitespace extra.
        self.tokens = [t for t in tokens if t.type != TokenType.NEWLINE]
        self.pos = 0

    # --- helpers ---

    def _peek(self, offset=0):
        return self.tokens[self.pos + offset]

    def _current(self):
        return self.tokens[self.pos]

    def _advance(self):
        t = self.tokens[self.pos]
        self.pos += 1
        return t

    def _check(self, type_):
        return self._current().type == type_

    def _expect(self, type_, message=None):
        if not self._check(type_):
            cur = self._current()
            msg = message or f"se esperaba {type_.value}, pero llego '{cur.lexeme}' ({cur.type.value})"
            raise ParseError(f"Error de sintaxis en linea {cur.line}: {msg}")
        return self._advance()

    # --- producciones ---

    # Program -> RuleList EOF
    def parse_program(self):
        rules = self._parse_rule_list()
        self._expect(TokenType.EOF, "se esperaba fin de archivo")
        return Program(rules)

    # RuleList -> Rule RuleList | epsilon
    def _parse_rule_list(self):
        rules = []
        while self._check(TokenType.RULE):
            rules.append(self._parse_rule())
        return rules

    # Rule -> rule id : if Cond then Action
    def _parse_rule(self):
        rule_tok = self._expect(TokenType.RULE)
        name_tok = self._expect(TokenType.ID, "se esperaba nombre de regla despues de 'rule'")
        self._expect(TokenType.COLON, "se esperaba ':' despues del nombre de la regla")
        self._expect(TokenType.IF, "se esperaba 'if' despues de ':'")
        cond = self._parse_cond()
        self._expect(TokenType.THEN, "se esperaba 'then' despues de la condicion")
        action = self._parse_action()
        return Rule(name_tok.lexeme, cond, action, line=rule_tok.line)

    # Cond -> Atom Cond'
    # Cond' -> AND Atom Cond' | epsilon
    # (asociatividad a izquierda: voy construyendo Conjunction mientras consumo)
    def _parse_cond(self):
        left = self._parse_atom()
        while self._check(TokenType.AND):
            self._advance()  # consumo AND
            right = self._parse_atom()
            left = Conjunction(left, right)
        return left

    # Atom     -> id AtomTail
    # AtomTail -> RelOp value | epsilon
    def _parse_atom(self):
        ident_tok = self._expect(TokenType.ID, "se esperaba un identificador en la condicion")
        ident = ident_tok.lexeme

        if self._check(TokenType.GT) or self._check(TokenType.LT) or self._check(TokenType.EQ):
            op_tok = self._advance()
            value_tok = self._expect(TokenType.VALUE, "se esperaba un valor entero despues del operador")
            try:
                value = int(value_tok.lexeme)
            except ValueError:
                raise ParseError(f"Valor entero invalido '{value_tok.lexeme}' en linea {value_tok.line}")
            return Comparison(ident, op_tok.lexeme, value)
        else:
            # epsilon: es un fact
            return Fact(ident)

    # Action -> id
    def _parse_action(self):
        ident_tok = self._expect(TokenType.ID, "se esperaba el identificador de la accion")
        return Action(ident_tok.lexeme)
