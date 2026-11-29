from TokenTypes import TokenType
from Token import Token
from Scanner import Scanner
from error_handler import ErrorHandler
from error_reporter import ErrorReporter


resultados = {"ok": 0, "fallo": 0}


def verificar(descripcion: str, condicion: bool):
    if condicion:
        resultados["ok"] += 1
        print(f"  [OK]    {descripcion}")
    else:
        resultados["fallo"] += 1
        print(f"  [FALLO] {descripcion}")


def escanear(codigo: str):
    error_handler = ErrorHandler()
    scanner = Scanner(codigo, error_handler)
    tokens = scanner.scan_tokens()
    return scanner, tokens, error_handler


def sin_especiales(tokens):
    return [t for t in tokens if not t.is_newline() and not t.is_eof()]


def clasificar(token: Token) -> str:
    if token.is_operator():
        return f"operador {token.operator_category()}"
    if token.is_grouping() or token.is_delimiter():
        return f"simbolo de {token.symbol_category()}"
    if token.is_end_block():
        return "palabra clave de cierre"
    if token.is_keyword():
        return "palabra clave"
    if token.is_sentence():
        return "instruccion turtle"
    if token.is_numeric():
        return "numero"
    if token.is_string():
        return "cadena"
    if token.is_boolean():
        return "booleano"
    if token.is_color():
        return "color"
    if token.is_direction():
        return "direccion"
    if token.is_identifier():
        return "identificador"
    if token.is_newline():
        return "nueva linea"
    if token.is_eof():
        return "fin de archivo"
    return "otro"


def prueba_programa_completo():
    print("\n=== 1. ANALISIS LEXICO DE UN PROGRAMA COMPLETO ===")
    codigo = (
        "avanzar 100\n"
        "girar 90\n"
        "color_lapiz rojo\n"
        "si verdadero entonces\n"
        "    rotulo \"Hola Mundo\"\n"
        "fin_si\n"
        "lado = 50\n"
        "mientras lado >= 10 y lado != 0\n"
        "    avanzar(lado * 2)\n"
        "    lado = lado - 10\n"
        "fin_mientras\n"
        "para i = 1; i <= 4; i = i + 1\n"
        "    derecha 90\n"
        "fin_para\n"
        "repetir 3:\n"
        "    lista = [1, 2.5, 3]\n"
        "    resto = lado % 3\n"
        "fin_repetir\n"
        "// comentario ignorado\n"
        "si !falso o x < 5 entonces { izquierda 45 } fin_si\n"
    )
    _, tokens, error_handler = escanear(codigo)

    for token in tokens:
        print(f"{str(token):<70} -> {clasificar(token)}")

    ErrorReporter.print_errors(error_handler.errores, error_handler.warnings, source_code=codigo)
    verificar("El programa completo se analiza sin errores", not error_handler.has_errores)
    verificar("El ultimo token es EOF", tokens[-1].is_eof())
    verificar("'rotulo' se reconoce como instruccion turtle",
              any(t.is_sentence() and t.has_value("rotulo") for t in tokens))
    verificar("'verdadero' se reconoce como booleano True",
              any(t.is_boolean() and t.has_value(True) for t in tokens))
    verificar("Los comentarios '//' no generan tokens",
              not any(t.has_value("comentario") for t in tokens))
    verificar("Linea y columna de 'fin_si' son correctas",
              any(t.is_end_if() and t.linea == 6 and t.columna == 1 for t in tokens))


def prueba_operadores():
    print("\n=== 2. OPERADORES ===")

    print("Aritmeticos:")
    tokens = sin_especiales(escanear("+ - * / %")[1])
    verificar("'+' es suma", tokens[0].is_plus())
    verificar("'-' es resta", tokens[1].is_minus())
    verificar("'*' es multiplicacion", tokens[2].is_multiply())
    verificar("'/' es division", tokens[3].is_divide())
    verificar("'%' es modulo", tokens[4].is_modulo())
    verificar("Todos son operadores aritmeticos", all(t.is_arithmetic_operator() for t in tokens))
    verificar("Ninguno es de comparacion o logico",
              not any(t.is_comparison_operator() or t.is_logical_operator() for t in tokens))

    print("Comparacion:")
    tokens = sin_especiales(escanear("== != < > <= >=")[1])
    verificar("'==' es igual", tokens[0].is_equal())
    verificar("'!=' es diferente", tokens[1].is_not_equal())
    verificar("'<' es menor", tokens[2].is_less())
    verificar("'>' es mayor", tokens[3].is_greater())
    verificar("'<=' es menor o igual", tokens[4].is_less_equal())
    verificar("'>=' es mayor o igual", tokens[5].is_greater_equal())
    verificar("Todos son operadores de comparacion", all(t.is_comparison_operator() for t in tokens))
    verificar("Ninguno es aritmetico o logico",
              not any(t.is_arithmetic_operator() or t.is_logical_operator() for t in tokens))

    print("Logicos:")
    tokens = sin_especiales(escanear("y o !")[1])
    verificar("'y' es AND", tokens[0].is_and())
    verificar("'o' es OR", tokens[1].is_or())
    verificar("'!' es NOT", tokens[2].is_not())
    verificar("Todos son operadores logicos", all(t.is_logical_operator() for t in tokens))

    print("Asignacion:")
    tokens = sin_especiales(escanear("=")[1])
    verificar("'=' es asignacion", tokens[0].is_assignment())
    verificar("'=' no es aritmetico ni de comparacion",
              not tokens[0].is_arithmetic_operator() and not tokens[0].is_comparison_operator())


def prueba_simbolos():
    print("\n=== 3. SIMBOLOS DELIMITADORES Y DE AGRUPACION ===")
    tokens = sin_especiales(escanear("( ) { } [ ] , . ; :")[1])
    verificar("'(' es parentesis izquierdo", tokens[0].is_left_paren())
    verificar("')' es parentesis derecho", tokens[1].is_right_paren())
    verificar("'{' es llave izquierda", tokens[2].is_left_brace())
    verificar("'}' es llave derecha", tokens[3].is_right_brace())
    verificar("'[' es corchete izquierdo", tokens[4].is_left_bracket())
    verificar("']' es corchete derecho", tokens[5].is_right_bracket())
    verificar("',' es coma", tokens[6].is_comma())
    verificar("'.' es punto", tokens[7].is_dot())
    verificar("';' es punto y coma", tokens[8].is_semicolon())
    verificar("':' es dos puntos", tokens[9].is_colon())
    verificar("( ) { } [ ] son de agrupacion", all(t.is_grouping() for t in tokens[:6]))
    verificar(", . ; : son delimitadores", all(t.is_delimiter() for t in tokens[6:]))
    verificar("Los simbolos de agrupacion no son delimitadores",
              not any(t.is_delimiter() for t in tokens[:6]))
    verificar("Apertura y cierre se distinguen",
              all(t.is_opening_grouping() for t in tokens[0:6:2])
              and all(t.is_closing_grouping() for t in tokens[1:6:2]))


def prueba_palabras_cierre():
    print("\n=== 4. PALABRAS CLAVE DE CIERRE ===")
    esperado = {
        "fin_si": (TokenType.FIN_SI, "is_end_if"),
        "fin_mientras": (TokenType.FIN_MIENTRAS, "is_end_while"),
        "fin_para": (TokenType.FIN_PARA, "is_end_for"),
        "fin_repetir": (TokenType.FIN_REPETIR, "is_end_repeat"),
    }
    scanner = Scanner("")

    for palabra, (tipo, metodo) in esperado.items():
        verificar(f"'{palabra}' registrada en keywords -> {tipo.name}",
                  scanner.keywords.get(palabra) == tipo)
        token = sin_especiales(escanear(palabra)[1])[0]
        verificar(f"'{palabra}' se escanea como {tipo.name}", token.is_type(tipo))
        verificar(f"Token.{metodo}() valida '{palabra}'", getattr(token, metodo)())
        verificar(f"'{palabra}' es palabra clave y cierre de bloque",
                  token.is_keyword() and token.is_end_block())
        otros = [m for _, m in esperado.values() if m != metodo]
        verificar(f"'{palabra}' no es validado por otro metodo de cierre",
                  not any(getattr(token, m)() for m in otros))

    tokens = sin_especiales(escanear("fin_sii fin fin_ si")[1])
    verificar("Variantes mal escritas no se reconocen como cierre",
              not any(t.is_end_block() for t in tokens))


def prueba_errores():
    print("\n=== 5. MANEJO DE ERRORES LEXICOS ===")
    codigo = "avanzar 10 @\nrotulo \"sin cerrar\n"
    _, tokens, error_handler = escanear(codigo)
    ErrorReporter.print_errors(error_handler.errores, error_handler.warnings, source_code=codigo)
    verificar("Se detectan 2 errores lexicos", error_handler.get_error_count() == 2)
    verificar("Carácter '@' reportado en linea 1, columna 12",
              error_handler.errores[0].linea == 1 and error_handler.errores[0].columna == 12)
    verificar("Cadena sin cerrar reportada en linea 2, columna 8",
              error_handler.errores[1].linea == 2 and error_handler.errores[1].columna == 8)
    verificar("El scanner continua y termina en EOF", tokens[-1].is_eof())


def main():
    print("--- INICIANDO ANALISIS LEXICO ---")
    prueba_programa_completo()
    prueba_operadores()
    prueba_simbolos()
    prueba_palabras_cierre()
    prueba_errores()

    total = resultados["ok"] + resultados["fallo"]
    print(f"\n=== RESUMEN: {resultados['ok']}/{total} pruebas correctas ===")
    if resultados["fallo"] == 0:
        print("✅ Analizador lexico validado con exito.")
    else:
        print(f"⚠ {resultados['fallo']} prueba(s) fallaron.")


if __name__ == "__main__":
    main()
