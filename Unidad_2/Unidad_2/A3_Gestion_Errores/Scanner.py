from typing import List, Dict, Any, Optional
from TokenTypes import TokenType
from Token import Token
from error_handler import ErrorHandler


class Scanner:
    def __init__(self, fuente: str, error_handler: Optional[ErrorHandler] = None):
        self.fuente = fuente
        self.tokens: List[Token] = []
        self.inicio = 0
        self.actual = 0
        self.linea = 1
        self.columna = 1
        self.posicion = 0
        self.linea_inicio = 1
        self.columna_inicio = 1

        self.error_handler = error_handler if error_handler is not None else ErrorHandler()

        self.max_identifier_length = 31

        self.escape_sequences: Dict[str, str] = {
            'n': '\n',
            't': '\t',
            '"': '"',
            '\\': '\\',
        }

        self.closing_keywords: Dict[str, TokenType] = {
            'fin_si': TokenType.FIN_SI,
            'fin_mientras': TokenType.FIN_MIENTRAS,
            'fin_para': TokenType.FIN_PARA,
            'fin_repetir': TokenType.FIN_REPETIR,
        }

        self.keywords: Dict[str, TokenType] = {
            'si': TokenType.SI,
            'sino': TokenType.SINO,
            'entonces': TokenType.ENTONCES,
            'mientras': TokenType.MIENTRAS,
            'para': TokenType.PARA,
            'repetir': TokenType.REPETIR,
            'funcion': TokenType.FUNCION,
            'verdadero': TokenType.BOOLEANO,
            'falso': TokenType.BOOLEANO,
            'y': TokenType.AND,
            'o': TokenType.OR,
            **self.closing_keywords,
        }

        self.single_char_tokens: Dict[str, TokenType] = {
            '(': TokenType.PAREN_IZQ,
            ')': TokenType.PAREN_DER,
            '{': TokenType.LLAVE_IZQ,
            '}': TokenType.LLAVE_DER,
            '[': TokenType.CORCHETE_IZQ,
            ']': TokenType.CORCHETE_DER,
            ',': TokenType.COMA,
            '.': TokenType.PUNTO,
            ';': TokenType.PUNTO_COMA,
            ':': TokenType.DOS_PUNTOS,
            '+': TokenType.SUMA,
            '-': TokenType.RESTA,
            '*': TokenType.MULTIPLICACION,
            '%': TokenType.MODULO,
            '?': TokenType.PREGUNTA,
            '&': TokenType.AMPERSAND,
        }

        self.turtle_instructions = {
            'avanzar', 'retroceder', 'derecha', 'izquierda', 'posicionar', 'poner_x', 'poner_y',
            'circulo', 'velocidad', 'bajar_lapiz', 'levantar_lapiz', 'grosor_lapiz', 'color_lapiz',
            'rellenar_color', 'comenzar_relleno', 'terminar_relleno', 'reiniciar', 'limpiar',
            'escribir', 'rotulo', 'mostrar_tortuga', 'ocultar_tortuga', 'forma', 'posicion',
            'coord_x', 'coord_y', 'direccion', 'distancia', 'grados', 'radianes', 'esta_bajado',
            'color', 'es_visible', 'girar', 'grosor'
        }

        self.colors = {
            'rojo', 'azul', 'verde', 'amarillo', 'negro', 'blanco', 'naranja', 'morado', 'rosa',
            'gris', 'marron', 'cyan'
        }

        self.directions = {
            'norte', 'sur', 'este', 'oeste'
        }

    def scan_tokens(self) -> List[Token]:
        while not self.is_at_end():
            self.inicio = self.actual
            self.linea_inicio = self.linea
            self.columna_inicio = self.columna
            self.scan_token()

        self.inicio = self.actual
        self.linea_inicio = self.linea
        self.columna_inicio = self.columna
        self.add_token(TokenType.EOF, "")
        return self.tokens

    def scan_token(self):
        c = self.advance()

        if c in self.single_char_tokens:
            self.add_token(self.single_char_tokens[c])
        elif c == '=':
            self.add_token(TokenType.IGUAL if self.match('=') else TokenType.ASIGNACION)
        elif c == '!':
            self.add_token(TokenType.DIFERENTE if self.match('=') else TokenType.NOT)
        elif c == '<':
            self.add_token(TokenType.MENOR_IGUAL if self.match('=') else TokenType.MENOR)
        elif c == '>':
            self.add_token(TokenType.MAYOR_IGUAL if self.match('=') else TokenType.MAYOR)
        elif c == '/':
            if self.match('/'):
                while self.peek() != '\n' and not self.is_at_end():
                    self.advance()
            else:
                self.add_token(TokenType.DIVISION)
        elif c in ' \t\r':
            pass
        elif c == '\n':
            self.add_token(TokenType.NUEVA_LINEA)
            self.linea += 1
            self.columna = 1
        elif c == '"':
            self.string()
        elif c.isdigit():
            self.number()
        elif c.isalpha() or c == '_':
            self.identifier()
        else:
            self.error_handler.report_unknown_char(c, self.linea_inicio, self.columna_inicio, self.inicio)

    def add_token(self, token_type: TokenType, value: Any = None):
        if value is None:
            value = self.fuente[self.inicio:self.actual]

        self.tokens.append(Token(
            type=token_type,
            value=value,
            linea=self.linea_inicio,
            columna=self.columna_inicio,
            posicion=self.inicio
        ))

    def advance(self) -> str:
        if self.is_at_end():
            return '\0'

        c = self.fuente[self.actual]
        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return c

    def is_at_end(self) -> bool:
        return self.actual >= len(self.fuente)

    def match(self, expected: str) -> bool:
        if self.is_at_end():
            return False
        if self.fuente[self.actual] != expected:
            return False

        self.actual += 1
        self.columna += 1
        self.posicion += 1
        return True

    def peek(self) -> str:
        if self.is_at_end():
            return '\0'
        return self.fuente[self.actual]

    def peek_next(self) -> str:
        if self.actual + 1 >= len(self.fuente):
            return '\0'
        return self.fuente[self.actual + 1]

    def number(self):
        while self.peek().isdigit():
            self.advance()

        if self.peek() == '.' and self.peek_next().isdigit():
            self.advance()
            while self.peek().isdigit():
                self.advance()

        if self.is_invalid_number_continuation():
            while self.is_invalid_number_continuation():
                self.advance()
            text = self.fuente[self.inicio:self.actual]
            self.error_handler.report_invalid_number(
                text, self.linea_inicio, self.columna_inicio, self.inicio
            )
            return

        text = self.fuente[self.inicio:self.actual]
        value = float(text) if '.' in text else int(text)
        self.add_token(TokenType.NUMERO, value)

    def is_invalid_number_continuation(self) -> bool:
        c = self.peek()
        if c.isalnum() or c == '_':
            return True
        return c == '.' and self.peek_next().isdigit()

    def string(self):
        partes: List[str] = []

        while self.peek() != '"' and not self.is_at_end():
            linea_char = self.linea
            columna_char = self.columna
            posicion_char = self.actual
            c = self.advance()

            if c == '\n':
                self.linea += 1
                self.columna = 1
                partes.append(c)
            elif c == '\\':
                if self.is_at_end() or self.peek() == '\n':
                    self.error_handler.report_invalid_escape(
                        '\\', linea_char, columna_char, posicion_char
                    )
                    continue
                siguiente = self.advance()
                if siguiente in self.escape_sequences:
                    partes.append(self.escape_sequences[siguiente])
                else:
                    self.error_handler.report_invalid_escape(
                        '\\' + siguiente, linea_char, columna_char, posicion_char
                    )
            else:
                partes.append(c)

        if self.is_at_end():
            self.error_handler.report_unterminated_string(
                linea=self.linea_inicio,
                columna=self.columna_inicio,
                posicion=self.inicio
            )
            return

        self.advance()
        self.add_token(TokenType.CADENA, "".join(partes))

    def identifier(self):
        while self.peek().isalnum() or self.peek() == '_':
            self.advance()

        text = self.fuente[self.inicio:self.actual]

        if len(text) > self.max_identifier_length:
            self.error_handler.report_long_identifier(
                text, self.max_identifier_length,
                self.linea_inicio, self.columna_inicio, self.inicio
            )

        if text in self.keywords:
            token_type = self.keywords[text]
            if token_type == TokenType.BOOLEANO:
                self.add_token(token_type, text == 'verdadero')
            else:
                self.add_token(token_type, text)
        elif text in self.turtle_instructions:
            self.add_token(TokenType.SENTENCIA, text)
        elif text in self.colors:
            self.add_token(TokenType.COLOR, text)
        elif text in self.directions:
            self.add_token(TokenType.DIRECCION, text)
        else:
            self.add_token(TokenType.ID, text)
