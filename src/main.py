# main.py
# Punto de entrada del proyecto.
#
# Uso:
#   python main.py <archivo_reglas> [archivo_estado]
#
# Si no se da archivo de estado, se asume estado vacio.
#
# Tambien acepto un solo archivo "combinado" donde reglas y estado vienen
# en el mismo archivo separados por la palabra "State:" en una linea sola
# (es lo que usan los casos de prueba del enunciado, asi me es comodo).
# Para usar este modo:
#   python main.py --combined <archivo>

import sys

from lexer import Lexer, LexerError
from parser import Parser, ParseError
from state_parser import parse_state, StateParseError
from interpreter import run_program_activated
from static_analysis import analyze


def split_combined(text):
    """
    Separa un archivo combinado en (texto_reglas, texto_estado).
    Busca una linea que sea exactamente 'State:' (con o sin espacios).
    Si no la encuentra, todo es reglas y el estado va vacio.
    """
    lines = text.splitlines()
    rules_lines = []
    state_lines = []
    in_state = False
    for line in lines:
        if line.strip() == "State:":
            in_state = True
            continue
        if in_state:
            state_lines.append(line)
        else:
            rules_lines.append(line)
    return "\n".join(rules_lines), "\n".join(state_lines)


def run(rules_text, state_text):
    """
    Ejecuta el pipeline completo y retorna (lineas_de_salida).
    """
    # lexer
    tokens = Lexer(rules_text).tokenize()
    # parser
    program = Parser(tokens).parse_program()
    # estado
    state = parse_state(state_text)
    # ejecucion: la salida son los facts activados POR LAS REGLAS
    # (no se incluyen los facts del estado inicial).
    facts = run_program_activated(program, state)

    # --- salida de ejecucion ---
    out_lines = []
    for f in sorted(facts):
        out_lines.append(f)

    # --- analisis estatico ---
    analysis_lines = analyze(program, state)

    # Si no se activo ningun fact y tampoco hay mensajes de analisis,
    # entonces la salida debe ser exactamente "(no output)".
    # Si hay mensajes de analisis, los imprimo despues de los facts (y
    # si no hay facts, simplemente arranco con el analisis: "(no output)"
    # cuando ya hay otro output seria redundante).
    if not facts and not analysis_lines:
        out_lines.append("(no output)")

    out_lines.extend(analysis_lines)

    return out_lines


def main(argv):
    if len(argv) < 2:
        print("Uso: python main.py <archivo_reglas> [archivo_estado]", file=sys.stderr)
        print("     python main.py --combined <archivo>", file=sys.stderr)
        return 1

    try:
        if argv[1] == "--combined":
            if len(argv) < 3:
                print("Falta el archivo despues de --combined", file=sys.stderr)
                return 1
            with open(argv[2], "r", encoding="utf-8") as f:
                text = f.read()
            rules_text, state_text = split_combined(text)
        else:
            with open(argv[1], "r", encoding="utf-8") as f:
                rules_text = f.read()
            if len(argv) >= 3:
                with open(argv[2], "r", encoding="utf-8") as f:
                    state_text = f.read()
            else:
                state_text = ""

        out_lines = run(rules_text, state_text)
        for line in out_lines:
            print(line)
        return 0

    except LexerError as e:
        print(f"Error lexico: {e}", file=sys.stderr)
        return 2
    except ParseError as e:
        print(f"Error de parsing: {e}", file=sys.stderr)
        return 2
    except StateParseError as e:
        print(f"Error en estado inicial: {e}", file=sys.stderr)
        return 2
    except FileNotFoundError as e:
        print(f"No se encontro el archivo: {e.filename}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
