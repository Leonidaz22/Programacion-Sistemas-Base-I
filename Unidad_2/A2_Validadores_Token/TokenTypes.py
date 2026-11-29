from enum import Enum, auto


class TokenType(Enum):
    SENTENCIA = auto()

    NUMERO = auto()
    CADENA = auto()
    BOOLEANO = auto()

    COMA = auto()
    DOS_PUNTOS = auto()
    PUNTO = auto()
    PUNTO_COMA = auto()

    SUMA = auto()
    RESTA = auto()
    MULTIPLICACION = auto()
    DIVISION = auto()
    MODULO = auto()
    ASIGNACION = auto()

    IGUAL = auto()
    DIFERENTE = auto()
    MENOR = auto()
    MAYOR = auto()
    MENOR_IGUAL = auto()
    MAYOR_IGUAL = auto()

    AND = auto()
    OR = auto()
    NOT = auto()

    SI = auto()
    ENTONCES = auto()
    SINO = auto()
    FIN_SI = auto()
    MIENTRAS = auto()
    FIN_MIENTRAS = auto()
    PARA = auto()
    FIN_PARA = auto()
    REPETIR = auto()
    FIN_REPETIR = auto()

    LLAVE_IZQ = auto()
    LLAVE_DER = auto()
    CORCHETE_IZQ = auto()
    CORCHETE_DER = auto()
    PAREN_IZQ = auto()
    PAREN_DER = auto()

    ID = auto()
    FUNCION = auto()

    COLOR = auto()
    DIRECCION = auto()

    COMENTARIO = auto()
    NUEVA_LINEA = auto()
    INDENT = auto()
    DEDENT = auto()
    EOF = auto()

    PREGUNTA = auto()
    AMPERSAND = auto()
