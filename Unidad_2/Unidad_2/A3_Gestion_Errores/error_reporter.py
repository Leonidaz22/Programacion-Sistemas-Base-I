from typing import List, Optional
from error_types import CompilerError


class ErrorReporter:
    @staticmethod
    def get_source_line(source_code: str, linea: int) -> Optional[str]:
        lines = source_code.replace('\r\n', '\n').replace('\r', '\n').split('\n')
        if 1 <= linea <= len(lines):
            return lines[linea - 1]
        return None

    @staticmethod
    def build_pointer(context_line: str, columna: int) -> str:
        prefix_chars = context_line[:max(0, columna - 1)]
        pointer_prefix = "".join('\t' if ch == '\t' else ' ' for ch in prefix_chars)
        return pointer_prefix + '^'

    @staticmethod
    def format_error_with_context(error: CompilerError, source_code: str) -> str:
        context_line = ErrorReporter.get_source_line(source_code, error.linea)
        if context_line is None:
            return str(error)
        pointer = ErrorReporter.build_pointer(context_line, error.columna)
        numero = f"{error.linea:>4} | "
        margen = " " * (len(numero) - 2) + "| "
        return f"{error}\n{numero}{context_line}\n{margen}{pointer}"

    @staticmethod
    def print_errors(errores: List[CompilerError], warnings: List[CompilerError],
                     show_warnings: bool = True, source_code: Optional[str] = None):
        if errores:
            print("\n=== ERRORES ===")
            for error in errores:
                if source_code:
                    print(ErrorReporter.format_error_with_context(error, source_code))
                else:
                    print(f" ❌ {error}")

        if warnings and show_warnings:
            print("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                if source_code:
                    print(ErrorReporter.format_error_with_context(warning, source_code))
                else:
                    print(f" ⚠ {warning}")

        print(f"\nResumen: {len(errores)} error(es), {len(warnings)} advertencia(s).")

    @staticmethod
    def generate_error_report(errores: List[CompilerError], warnings: List[CompilerError]) -> str:
        report = []
        if errores:
            report.append("=== ERRORES ===")
            for error in errores:
                report.append(f"[ERROR] {error}")
        if warnings:
            report.append("\n=== ADVERTENCIAS ===")
            for warning in warnings:
                report.append(f"[WARNING] {warning}")
        report.append(f"\nTotal: {len(errores)} error(es), {len(warnings)} advertencia(s).")
        return "\n".join(report)
