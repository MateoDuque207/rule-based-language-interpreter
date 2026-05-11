# ast_nodes.py
# Aqui defino los nodos del AST. Sigo la estructura canonica del enunciado:
#
#   Program  -> lista de Rule
#   Rule     -> (id, Condition, Action)
#   Condition -> Conjunction(c1, c2)  o  Atomic
#   Atomic   -> Comparison(id, op, value) o Fact(id)
#   Action   -> id  (que activa un fact)
#
# Uso clases simples. Podria usar dataclasses pero asi es mas explicito y
# no me complico con dependencias.


class Program:
    def __init__(self, rules):
        self.rules = rules  # lista de Rule

    def __repr__(self):
        return f"Program(rules={self.rules})"


class Rule:
    def __init__(self, name, condition, action, line=None):
        self.name = name            # string, nombre de la regla
        self.condition = condition  # Condition
        self.action = action        # Action
        self.line = line            # para mensajes de error

    def __repr__(self):
        return f"Rule({self.name}, {self.condition}, {self.action})"


# --- Condiciones ---

class Conjunction:
    """Condicion 'c1 AND c2'."""
    def __init__(self, left, right):
        self.left = left
        self.right = right

    def __repr__(self):
        return f"And({self.left}, {self.right})"


class Comparison:
    """Condicion atomica de comparacion: id op value."""
    def __init__(self, ident, op, value):
        self.ident = ident   # string
        self.op = op         # ">", "<", "="
        self.value = value   # int

    def __repr__(self):
        return f"Cmp({self.ident}, {self.op}, {self.value})"


class Fact:
    """Condicion atomica que es solo un identificador (un fact activo)."""
    def __init__(self, ident):
        self.ident = ident

    def __repr__(self):
        return f"Fact({self.ident})"


# --- Accion ---

class Action:
    """Accion: activa un fact."""
    def __init__(self, ident):
        self.ident = ident

    def __repr__(self):
        return f"Act({self.ident})"
