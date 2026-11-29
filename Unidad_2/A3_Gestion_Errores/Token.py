from dataclasses import dataclass
from typing import Any
from TokenTypes import TokenType


@dataclass
class Token:
    type: TokenType
    value: Any
    linea: int
    columna: int = 1
    posicion: int = 0

    def __str__(self) -> str:
        return f"Token({self.type}, {repr(self.value)}, linea={self.linea}, col={self.columna})"

    def __repr__(self) -> str:
        return (f"Token(type={self.type}, value={self.value!r}, "
                f"linea={self.linea}, columna={self.columna}, posicion={self.posicion})")

    def __eq__(self, other) -> bool:
        if not isinstance(other, Token):
            return False
        return self.type == other.type and self.value == other.value

    def is_type(self, token_type: TokenType) -> bool:
        return self.type == token_type

    def has_value(self, expected_value: Any) -> bool:
        return self.value == expected_value

    def matches(self, token_type: TokenType, value: Any = None) -> bool:
        if value is None:
            return self.is_type(token_type)
        return self.is_type(token_type) and self.has_value(value)

    def is_sentence(self) -> bool:
        return self.is_type(TokenType.SENTENCIA)

    def is_numeric(self) -> bool:
        return self.is_type(TokenType.NUMERO)

    def is_string(self) -> bool:
        return self.is_type(TokenType.CADENA)

    def is_boolean(self) -> bool:
        return self.is_type(TokenType.BOOLEANO)

    def is_identifier(self) -> bool:
        return self.is_type(TokenType.ID)

    def is_function(self) -> bool:
        return self.is_type(TokenType.FUNCION)

    def is_color(self) -> bool:
        return self.is_type(TokenType.COLOR)

    def is_direction(self) -> bool:
        return self.is_type(TokenType.DIRECCION)

    def is_comment(self) -> bool:
        return self.is_type(TokenType.COMENTARIO)

    def is_newline(self) -> bool:
        return self.is_type(TokenType.NUEVA_LINEA)

    def is_eof(self) -> bool:
        return self.is_type(TokenType.EOF)

    def is_keyword(self) -> bool:
        return self.type in [
            TokenType.SI,
            TokenType.ENTONCES,
            TokenType.SINO,
            TokenType.FIN_SI,
            TokenType.MIENTRAS,
            TokenType.FIN_MIENTRAS,
            TokenType.PARA,
            TokenType.FIN_PARA,
            TokenType.REPETIR,
            TokenType.FIN_REPETIR,
            TokenType.FUNCION,
        ]

    def is_assignment(self) -> bool:
        return self.is_type(TokenType.ASIGNACION)

    def is_plus(self) -> bool:
        return self.matches(TokenType.SUMA, "+")

    def is_minus(self) -> bool:
        return self.matches(TokenType.RESTA, "-")

    def is_multiply(self) -> bool:
        return self.matches(TokenType.MULTIPLICACION, "*")

    def is_divide(self) -> bool:
        return self.matches(TokenType.DIVISION, "/")

    def is_modulo(self) -> bool:
        return self.matches(TokenType.MODULO, "%")

    def is_arithmetic_operator(self) -> bool:
        return self.type in [
            TokenType.SUMA,
            TokenType.RESTA,
            TokenType.MULTIPLICACION,
            TokenType.DIVISION,
            TokenType.MODULO,
        ]

    def is_equal(self) -> bool:
        return self.matches(TokenType.IGUAL, "==")

    def is_not_equal(self) -> bool:
        return self.matches(TokenType.DIFERENTE, "!=")

    def is_less(self) -> bool:
        return self.matches(TokenType.MENOR, "<")

    def is_greater(self) -> bool:
        return self.matches(TokenType.MAYOR, ">")

    def is_less_equal(self) -> bool:
        return self.matches(TokenType.MENOR_IGUAL, "<=")

    def is_greater_equal(self) -> bool:
        return self.matches(TokenType.MAYOR_IGUAL, ">=")

    def is_comparison_operator(self) -> bool:
        return self.type in [
            TokenType.IGUAL,
            TokenType.DIFERENTE,
            TokenType.MENOR,
            TokenType.MAYOR,
            TokenType.MENOR_IGUAL,
            TokenType.MAYOR_IGUAL,
        ]

    def is_and(self) -> bool:
        return self.matches(TokenType.AND, "y")

    def is_or(self) -> bool:
        return self.matches(TokenType.OR, "o")

    def is_not(self) -> bool:
        return self.matches(TokenType.NOT, "!")

    def is_logical_operator(self) -> bool:
        return self.type in [
            TokenType.AND,
            TokenType.OR,
            TokenType.NOT,
        ]

    def is_operator(self) -> bool:
        return (self.is_assignment()
                or self.is_arithmetic_operator()
                or self.is_comparison_operator()
                or self.is_logical_operator())

    def operator_category(self) -> str:
        if self.is_arithmetic_operator():
            return "aritmetico"
        if self.is_comparison_operator():
            return "comparacion"
        if self.is_logical_operator():
            return "logico"
        if self.is_assignment():
            return "asignacion"
        return ""

    def is_left_paren(self) -> bool:
        return self.matches(TokenType.PAREN_IZQ, "(")

    def is_right_paren(self) -> bool:
        return self.matches(TokenType.PAREN_DER, ")")

    def is_left_brace(self) -> bool:
        return self.matches(TokenType.LLAVE_IZQ, "{")

    def is_right_brace(self) -> bool:
        return self.matches(TokenType.LLAVE_DER, "}")

    def is_left_bracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_IZQ, "[")

    def is_right_bracket(self) -> bool:
        return self.matches(TokenType.CORCHETE_DER, "]")

    def is_comma(self) -> bool:
        return self.matches(TokenType.COMA, ",")

    def is_dot(self) -> bool:
        return self.matches(TokenType.PUNTO, ".")

    def is_semicolon(self) -> bool:
        return self.matches(TokenType.PUNTO_COMA, ";")

    def is_colon(self) -> bool:
        return self.matches(TokenType.DOS_PUNTOS, ":")

    def is_delimiter(self) -> bool:
        return self.type in [
            TokenType.COMA,
            TokenType.PUNTO,
            TokenType.PUNTO_COMA,
            TokenType.DOS_PUNTOS,
        ]

    def is_grouping(self) -> bool:
        return self.type in [
            TokenType.PAREN_IZQ,
            TokenType.PAREN_DER,
            TokenType.LLAVE_IZQ,
            TokenType.LLAVE_DER,
            TokenType.CORCHETE_IZQ,
            TokenType.CORCHETE_DER,
        ]

    def is_opening_grouping(self) -> bool:
        return self.type in [
            TokenType.PAREN_IZQ,
            TokenType.LLAVE_IZQ,
            TokenType.CORCHETE_IZQ,
        ]

    def is_closing_grouping(self) -> bool:
        return self.type in [
            TokenType.PAREN_DER,
            TokenType.LLAVE_DER,
            TokenType.CORCHETE_DER,
        ]

    def symbol_category(self) -> str:
        if self.is_grouping():
            return "agrupacion"
        if self.is_delimiter():
            return "delimitador"
        return ""

    def is_if(self) -> bool:
        return self.matches(TokenType.SI, "si")

    def is_then(self) -> bool:
        return self.matches(TokenType.ENTONCES, "entonces")

    def is_else(self) -> bool:
        return self.matches(TokenType.SINO, "sino")

    def is_while(self) -> bool:
        return self.matches(TokenType.MIENTRAS, "mientras")

    def is_for(self) -> bool:
        return self.matches(TokenType.PARA, "para")

    def is_repeat(self) -> bool:
        return self.matches(TokenType.REPETIR, "repetir")

    def is_end_if(self) -> bool:
        return self.matches(TokenType.FIN_SI, "fin_si")

    def is_end_while(self) -> bool:
        return self.matches(TokenType.FIN_MIENTRAS, "fin_mientras")

    def is_end_for(self) -> bool:
        return self.matches(TokenType.FIN_PARA, "fin_para")

    def is_end_repeat(self) -> bool:
        return self.matches(TokenType.FIN_REPETIR, "fin_repetir")

    def is_end_block(self) -> bool:
        return (self.is_end_if()
                or self.is_end_while()
                or self.is_end_for()
                or self.is_end_repeat())

    def is_block_start(self) -> bool:
        return (self.is_if()
                or self.is_while()
                or self.is_for()
                or self.is_repeat())
