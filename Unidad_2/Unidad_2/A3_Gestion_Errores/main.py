from Scanner import Scanner
from error_handler import ErrorHandler
from error_reporter import ErrorReporter
from error_types import ERRORES_SEMANTICOS, NivelError, FatalCompilerError


def analizar(titulo: str, code: str) -> bool:
    print("\n" + "=" * 70)
    print(f"--- INICIANDO ANÁLISIS LÉXICO: {titulo} ---")
    print("=" * 70)

    error_handler = ErrorHandler()

    scanner = Scanner(code, error_handler)

    tokens = scanner.scan_tokens()

    print("\n=== TOKENS GENERADOS ===")
    for token in tokens:
        print(token)

    ErrorReporter.print_errors(
        error_handler.errores,
        error_handler.warnings,
        source_code=code
    )

    if error_handler.has_errores:
        print("\n⚠ El análisis léxico encontró errores. La ejecución posterior se ha detenido.")
        return False

    if error_handler.has_warnings:
        print("\n✅ Análisis léxico completado con advertencias.")
    else:
        print("\n✅ Análisis léxico completado sin errores.")
    print("➡ Se puede continuar con la fase de análisis sintáctico.")
    return True


def prueba_error_fatal():
    print("\n" + "=" * 70)
    print("--- PRUEBA DEL MECANISMO DE ERRORES FATALES ---")
    print("=" * 70)

    code = "resultado = 10 / 0\n"
    error_handler = ErrorHandler()
    scanner = Scanner(code, error_handler)
    tokens = scanner.scan_tokens()

    try:
        for i, token in enumerate(tokens):
            if token.is_divide() and tokens[i + 1].is_numeric() and tokens[i + 1].has_value(0):
                error_handler.report(
                    ERRORES_SEMANTICOS["DIVISION_BY_ZERO"],
                    "No se puede dividir entre cero",
                    tokens[i + 1].linea,
                    tokens[i + 1].columna,
                    tokens[i + 1].posicion,
                    token=tokens[i + 1]
                )
        print("No se detectaron errores fatales.")
    except FatalCompilerError as fatal:
        print("\n=== ERROR FATAL ===")
        print(ErrorReporter.format_error_with_context(fatal.error, code))
        print("\n⛔ Compilación abortada inmediatamente por un error fatal.")

    return error_handler


def verificar_resultados():
    print("\n" + "=" * 70)
    print("--- VERIFICACIÓN DEL MÓDULO DE GESTIÓN DE ERRORES ---")
    print("=" * 70)
    resultados = {"ok": 0, "fallo": 0}

    def verificar(descripcion: str, condicion: bool):
        if condicion:
            resultados["ok"] += 1
            print(f"  [OK]    {descripcion}")
        else:
            resultados["fallo"] += 1
            print(f"  [FALLO] {descripcion}")

    def escanear(code: str):
        handler = ErrorHandler()
        tokens = Scanner(code, handler).scan_tokens()
        return tokens, handler

    tokens, handler = escanear("avanzar 10 @")
    verificar("Carácter desconocido se reporta sin lanzar excepción", handler.get_error_count() == 1)
    verificar("Código L001 en línea 1, columna 12",
              handler.errores[0].error_codigo.codigo == "L001"
              and handler.errores[0].linea == 1 and handler.errores[0].columna == 12)
    verificar("El scanner continúa hasta EOF tras el error", tokens[-1].is_eof())

    tokens, handler = escanear('rotulo "sin cerrar\navanzar 5')
    verificar("Cadena sin terminar se reporta como L002",
              handler.get_error_count() == 1 and handler.errores[0].error_codigo.codigo == "L002")
    verificar("L002 apunta a la comilla de apertura (línea 1, columna 8)",
              handler.errores[0].linea == 1 and handler.errores[0].columna == 8)

    tokens, handler = escanear("avanzar 12.5.3\ngirar 45abc")
    verificar("Números mal formados se reportan como L003",
              handler.get_error_count() == 2
              and all(e.error_codigo.codigo == "L003" for e in handler.errores))
    verificar("No se generan tokens NUMERO para números inválidos",
              not any(t.is_numeric() for t in tokens))

    tokens, handler = escanear('rotulo "linea\\nnueva \\"ok\\" \\q"')
    verificar("Escapes válidos se convierten correctamente",
              any(t.is_string() and t.has_value('linea\nnueva "ok" ') for t in tokens))
    verificar("Escape inválido '\\q' se reporta como L004 en columna 29",
              handler.get_error_count() == 1
              and handler.errores[0].error_codigo.codigo == "L004"
              and handler.errores[0].columna == 29)

    nombre_largo = "a" * 40
    tokens, handler = escanear(f"{nombre_largo} = 1")
    verificar("Identificador largo genera advertencia, no error",
              handler.get_warning_count() == 1 and not handler.has_errores)
    verificar("La advertencia tiene nivel WARNING",
              handler.warnings[0].error_codigo.nivel == NivelError.WARNING)

    code = "si verdadero entonces\n\t\tavanzar $\nfin_si"
    tokens, handler = escanear(code)
    formato = ErrorReporter.format_error_with_context(handler.errores[0], code)
    linea_puntero = formato.split("\n")[2]
    verificar("El puntero preserva los tabuladores de la línea",
              linea_puntero.endswith("\t\t        ^"))

    handler = ErrorHandler()
    handler.report_unknown_char("#", 1, 1, 0)
    handler.clear()
    verificar("clear() reinicia errores y banderas",
              handler.get_error_count() == 0 and not handler.has_errores)

    handler = ErrorHandler()
    try:
        handler.report(ERRORES_SEMANTICOS["DIVISION_BY_ZERO"], "x / 0", 1, 1)
        lanzo = False
    except FatalCompilerError:
        lanzo = True
    verificar("Un error FATAL detiene la ejecución con FatalCompilerError",
              lanzo and handler.has_fatal and handler.get_error_count() == 1)

    total = resultados["ok"] + resultados["fallo"]
    print(f"\n=== RESUMEN: {resultados['ok']}/{total} pruebas correctas ===")
    return resultados["fallo"] == 0


def main():
    code_correcto = (
        "avanzar 100\n"
        "girar 90\n"
        "si verdadero entonces\n"
        "    rotulo \"Hola Mundo\"\n"
        "fin_si\n"
    )

    code_con_errores = (
        "avanzar 100 @\n"
        "girar 12.5.3\n"
        "si verdadero entonces\n"
        "\trotulo \"Hola \\q Mundo\"\n"
        "\t\tcolor_lapiz rojo #\n"
        "fin_si\n"
        "identificador_con_un_nombre_demasiado_largo = 5\n"
        "rotulo \"cadena sin cerrar\n"
    )

    analizar("CÓDIGO CORRECTO", code_correcto)
    analizar("CÓDIGO CON ERRORES", code_con_errores)
    prueba_error_fatal()

    if verificar_resultados():
        print("✅ Módulo de gestión de errores integrado correctamente.")
    else:
        print("⚠ Algunas pruebas del módulo de errores fallaron.")


if __name__ == "__main__":
    main()
