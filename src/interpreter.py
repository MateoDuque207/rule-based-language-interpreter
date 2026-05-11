# interpreter.py
# Intérprete del lenguaje de reglas. Sigue el modelo de evaluacion por
# punto fijo descrito en el enunciado:
#
#   1. Inicializo facts con los facts iniciales.
#   2. Repito:
#       - evaluo todas las reglas
#       - junto las acciones de las reglas aplicables
#       - agrego esos facts (sin duplicar)
#   3. Hasta que no se agregue nada nuevo (punto fijo).
#
# La evaluacion no debe depender del orden de las reglas, asi que en cada
# iteracion recolecto TODOS los facts producibles y luego los meto al set.

from ast_nodes import Conjunction, Comparison, Fact


def eval_condition(cond, variables, facts):
    """
    Evalua una condicion contra el estado (variables + facts).
    Retorna True/False.
    """
    if isinstance(cond, Conjunction):
        return eval_condition(cond.left, variables, facts) \
            and eval_condition(cond.right, variables, facts)

    if isinstance(cond, Comparison):
        # si la variable no existe, la comparacion es falsa
        # (no hay valor con que comparar)
        if cond.ident not in variables:
            return False
        v = variables[cond.ident]
        if cond.op == ">":
            return v > cond.value
        if cond.op == "<":
            return v < cond.value
        if cond.op == "=":
            return v == cond.value
        # por seguridad
        raise ValueError(f"Operador desconocido: {cond.op}")

    if isinstance(cond, Fact):
        return cond.ident in facts

    raise TypeError(f"Tipo de condicion desconocido: {type(cond).__name__}")


def run_program(program, initial_state):
    """
    Ejecuta el programa y retorna el conjunto final de facts activos
    (incluye los iniciales).

    program: Program (AST)
    initial_state: dict con "vars" y "facts"
    """
    variables = dict(initial_state["vars"])
    facts = set(initial_state["facts"])

    # punto fijo
    while True:
        # recolecto las nuevas activaciones de esta iteracion sin
        # mezclarlas todavia, asi el orden de las reglas no afecta
        new_facts = set()
        for rule in program.rules:
            if eval_condition(rule.condition, variables, facts):
                new_facts.add(rule.action.ident)

        # comparo si todos ya estaban
        if new_facts.issubset(facts):
            break  # nada nuevo, llegamos al punto fijo

        facts |= new_facts

    return facts


def run_program_activated(program, initial_state):
    """
    Igual que run_program pero retorna solo los facts ACTIVADOS durante
    la ejecucion, sin los facts del estado inicial. Esto es lo que pide
    el enunciado para la salida: "the set of facts activated during
    execution".
    """
    final_facts = run_program(program, initial_state)
    return final_facts - set(initial_state["facts"])
