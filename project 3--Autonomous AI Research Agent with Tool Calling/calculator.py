"""Tool 2: safe mathematical calculator.

SECURITY: we never call eval()/exec(). The expression is parsed into an
Abstract Syntax Tree (AST) and we walk it ourselves, allowing ONLY numbers,
basic operators and a whitelist of math functions. Anything else (names,
attributes, imports, strings, ...) is rejected.
"""

import ast
import math
import operator

from langchain_core.tools import tool

MAX_EXPRESSION_LENGTH = 200
MAX_EXPONENT = 1000  # blocks things like 9**9**9 that would hang the program


class CalculatorError(Exception):
    """Raised for invalid or unsafe expressions."""


def percent_change(old: float, new: float) -> float:
    """Percentage change from `old` to `new`."""
    if old == 0:
        raise CalculatorError("Percentage change is undefined when the starting value is 0.")
    return (new - old) / abs(old) * 100


def percent_of(percent: float, value: float) -> float:
    """`percent` percent of `value` (e.g. percent_of(20, 150) = 30)."""
    return percent / 100 * value


_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPS = {ast.UAdd: operator.pos, ast.USub: operator.neg}

_FUNCTIONS = {
    "sqrt": math.sqrt, "abs": abs, "round": round,
    "log": math.log, "log10": math.log10, "exp": math.exp,
    "sin": math.sin, "cos": math.cos, "tan": math.tan,
    "floor": math.floor, "ceil": math.ceil,
    "min": min, "max": max,
    "percent_change": percent_change, "percent_of": percent_of,
}
_CONSTANTS = {"pi": math.pi, "e": math.e}


def _eval_node(node: ast.AST) -> float:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)

    if isinstance(node, ast.Constant):
        if isinstance(node.value, bool) or not isinstance(node.value, (int, float)):
            raise CalculatorError("Only numbers are allowed in expressions.")
        return node.value

    if isinstance(node, ast.Name):
        if node.id in _CONSTANTS:
            return _CONSTANTS[node.id]
        raise CalculatorError(f"Unknown name '{node.id}'.")

    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left, right = _eval_node(node.left), _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > MAX_EXPONENT:
            raise CalculatorError(f"Exponent too large (limit is {MAX_EXPONENT}).")
        return _BINARY_OPS[type(node.op)](left, right)

    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))

    if isinstance(node, ast.Call):
        if not isinstance(node.func, ast.Name) or node.func.id not in _FUNCTIONS:
            raise CalculatorError("Function not allowed. Allowed: " + ", ".join(sorted(_FUNCTIONS)))
        if node.keywords:
            raise CalculatorError("Keyword arguments are not supported.")
        return _FUNCTIONS[node.func.id](*[_eval_node(arg) for arg in node.args])

    raise CalculatorError("Unsupported or unsafe expression.")


def safe_calculate(expression: str) -> float:
    """Evaluate a math expression safely. Raises CalculatorError on any problem."""
    expression = (expression or "").strip().replace("^", "**").replace("×", "*").replace("÷", "/")
    if not expression:
        raise CalculatorError("The expression was empty.")
    if len(expression) > MAX_EXPRESSION_LENGTH:
        raise CalculatorError("The expression is too long.")

    try:
        tree = ast.parse(expression, mode="eval")
        return _eval_node(tree)
    except CalculatorError:
        raise
    except ZeroDivisionError:
        raise CalculatorError("Division by zero is not allowed.")
    except SyntaxError:
        raise CalculatorError("Invalid syntax. Example of a valid expression: (750 - 500) / 500 * 100")
    except OverflowError:
        raise CalculatorError("The result is too large to compute.")
    except (ValueError, TypeError) as exc:
        raise CalculatorError(f"Invalid math operation: {exc}")
    except RecursionError:
        raise CalculatorError("The expression is too deeply nested.")


def _format_number(value: float) -> str:
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.10g}"
    return str(value)


@tool("calculator")
def calculator_tool(expression: str) -> str:
    """Evaluate a mathematical expression and return the numeric result.

    Supports + - * / // % (modulo) ** (or ^) for powers, parentheses, constants
    pi and e, and functions: sqrt, abs, round, log, log10, exp, sin, cos, tan,
    floor, ceil, min, max, percent_change(old, new), percent_of(percent, value).

    Examples:
      "(750 - 500) / 500 * 100"   -> percentage increase from 500 to 750
      "percent_change(500, 750)"  -> 50
      "percent_of(15, 200)"       -> 30
      "2 ** 10"                   -> 1024
    Use this for ALL arithmetic instead of calculating in your head.
    """
    try:
        return f"Result: {_format_number(safe_calculate(expression))}"
    except CalculatorError as exc:
        return f"Error: {exc}"
