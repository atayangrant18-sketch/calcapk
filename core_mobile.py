"""Вычислительное ядро для мобильной версии: счёт, алгебра (SymPy) и геометрия 2D/3D."""

from __future__ import annotations

import math
import re
from typing import Any

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)

from i18n import detect_command, tr

_TRANSFORMS = standard_transformations + (implicit_multiplication_application, convert_xor)


class CalcError(ValueError):
    """Ошибка вычисления."""


class MobileMathEngine:
    """Лёгкое ядро для обычных вычислений и символьной алгебры."""

    def __init__(self, angle_mode: str = "DEG") -> None:
        self.angle_mode = angle_mode
        self.ans = 0.0

    def toggle_angle(self) -> str:
        self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
        return self.angle_mode

    def _preprocess(self, expr: str) -> str:
        s = expr.strip()
        if not s:
            raise CalcError("Пустое выражение")
        if "__" in s or "import" in s or "eval" in s or "exec" in s:
            raise CalcError("Недопустимый ввод")
        # Нормализация армянского десятичного/символов и распространённых знаков
        for old, new in (("×", "*"), ("÷", "/"), ("−", "-"), ("–", "-"), ("π", "pi"), ("√", "sqrt"), (",", ".")):
            s = s.replace(old, new)
        s = re.sub(r"(\d+(?:\.\d+)?)\s*!", r"factorial(\1)", s)
        return s

    def _trig(self, fn: Any, inv: bool = False) -> Any:
        def wrap(arg: Any) -> Any:
            if not inv:
                return fn(arg * sp.pi / 180) if self.angle_mode == "DEG" else fn(arg)
            res = fn(arg)
            return res * 180 / sp.pi if self.angle_mode == "DEG" else res

        return wrap

    def evaluate(self, expr: str) -> str:
        cleaned = self._preprocess(expr)
        ns: dict[str, Any] = {
            "pi": sp.pi,
            "e": sp.E,
            "ANS": sp.Float(self.ans),
            "sin": self._trig(sp.sin),
            "cos": self._trig(sp.cos),
            "tan": self._trig(sp.tan),
            "asin": self._trig(sp.asin, inv=True),
            "acos": self._trig(sp.acos, inv=True),
            "atan": self._trig(sp.atan, inv=True),
            "sinh": sp.sinh,
            "cosh": sp.cosh,
            "tanh": sp.tanh,
            "ln": sp.log,
            "log": lambda x: sp.log(x, 10),
            "sqrt": sp.sqrt,
            "abs": sp.Abs,
            "exp": sp.exp,
            "factorial": sp.factorial,
        }
        try:
            val = parse_expr(cleaned, local_dict=ns, transformations=_TRANSFORMS, evaluate=True)
            if val in (sp.oo, -sp.oo, sp.zoo, sp.nan):
                raise CalcError("Деление на ноль или неопределённость")
            num = float(val.evalf(20))
            if math.isnan(num) or math.isinf(num):
                raise CalcError("Переполнение")
            self.ans = num
            if abs(num) < 1e-14:
                return "0"
            if num.is_integer() and abs(num) < 1e15:
                return str(int(round(num)))
            return f"{num:.10g}"
        except CalcError:
            raise
        except Exception as exc:
            raise CalcError(str(exc)) from exc

    def _parse_sym(self, expr: str, var_name: str = "x") -> sp.Expr:
        x = sp.Symbol(var_name)
        ns = {
            var_name: x,
            "pi": sp.pi,
            "e": sp.E,
            "sin": sp.sin,
            "cos": sp.cos,
            "tan": sp.tan,
            "cot": sp.cot,
            "asin": sp.asin,
            "acos": sp.acos,
            "atan": sp.atan,
            "sinh": sp.sinh,
            "cosh": sp.cosh,
            "tanh": sp.tanh,
            "ln": sp.log,
            "log": lambda v: sp.log(v, 10),
            "sqrt": sp.sqrt,
            "abs": sp.Abs,
            "exp": sp.exp,
        }
        return parse_expr(self._preprocess(expr), local_dict=ns, transformations=_TRANSFORMS, evaluate=True)

    def run_algebra(self, op: str, raw_expr: str, lang: str = "ru") -> str:
        detected, cleaned = detect_command(raw_expr)
        eff_op = detected or op
        x = sp.Symbol("x")
        try:
            if eff_op == "solve":
                if "=" in cleaned:
                    left_s, right_s = cleaned.split("=", 1)
                    eq = sp.Eq(self._parse_sym(left_s), self._parse_sym(right_s))
                else:
                    eq = sp.Eq(self._parse_sym(cleaned), 0)
                roots = sp.solve(eq, x)
                if not roots:
                    return tr(lang, "no_roots")
                lines = [f"{tr(lang, 'roots')}:"]
                for r in roots:
                    try:
                        num = f" ≈ {float(r.evalf()):.6g}"
                    except (TypeError, ValueError):
                        num = ""
                    lines.append(f"  x = {r}{num}")
                return "\n".join(lines)
            expr = self._parse_sym(cleaned)
            if eff_op == "diff":
                ans = sp.diff(expr, x)
                return f"d/dx ({expr}) =\n{ans}"
            if eff_op == "int":
                ans = sp.integrate(expr, x)
                return f"∫ ({expr}) dx =\n{ans} + C"
            if eff_op == "simp":
                return f"{sp.simplify(expr)}"
            if eff_op == "factor":
                return f"{sp.factor(expr)}"
            if eff_op == "expand":
                return f"{sp.expand(expr)}"
            raise CalcError(f"Unknown op: {eff_op}")
        except CalcError:
            raise
        except Exception as exc:
            raise CalcError(str(exc)) from exc


class GeometrySolver:
    """Расчёт 2D и 3D фигур с формулами и ответами на RU / HY / EN."""

    SHAPES = [
        "triangle",
        "right_triangle",
        "rectangle",
        "square",
        "circle",
        "trapezoid",
        "cube",
        "box",
        "sphere",
        "cylinder",
        "cone",
        "pyramid",
    ]

    @staticmethod
    def solve(shape: str, a: float, b: float = 0.0, c: float = 0.0, h: float = 0.0, lang: str = "ru") -> str:
        t = lambda k: tr(lang, k)
        if shape == "triangle":
            if a <= 0 or b <= 0 or c <= 0 or a + b <= c or a + c <= b or b + c <= a:
                raise CalcError("Невозможный треугольник (проверь неравенство сторон)")
            p = a + b + c
            s = p / 2
            area = math.sqrt(s * (s - a) * (s - b) * (s - c))
            return f"{t('perimeter')}: {p:.6g}\n{t('area')}: {area:.6g}\n(p = {s:.6g}, √(p(p-a)(p-b)(p-c)))"

        if shape == "right_triangle":
            if a <= 0 or b <= 0:
                raise CalcError("Катеты должны быть > 0")
            hyp = math.hypot(a, b)
            area = 0.5 * a * b
            p = a + b + hyp
            return f"{t('hypotenuse')}: {hyp:.6g}\n{t('area')}: {area:.6g}\n{t('perimeter')}: {p:.6g}"

        if shape == "rectangle":
            if a <= 0 or b <= 0:
                raise CalcError("Стороны должны быть > 0")
            return f"{t('area')}: {a * b:.6g}\n{t('perimeter')}: {2 * (a + b):.6g}\n(d = {math.hypot(a, b):.6g})"

        if shape == "square":
            if a <= 0:
                raise CalcError("Сторона должна быть > 0")
            return f"{t('area')}: {a * a:.6g}\n{t('perimeter')}: {4 * a:.6g}\n(d = {a * math.sqrt(2):.6g})"

        if shape == "circle":
            if a <= 0:
                raise CalcError("Радиус должен быть > 0")
            return f"{t('area')}: {math.pi * a * a:.6g}\n{t('circumference')}: {2 * math.pi * a:.6g}"

        if shape == "trapezoid":
            if a <= 0 or b <= 0 or h <= 0:
                raise CalcError("Основания и высота должны быть > 0")
            return f"{t('area')}: {0.5 * (a + b) * h:.6g}\n((a + b) / 2 · h)"

        if shape == "cube":
            if a <= 0:
                raise CalcError("Ребро должно быть > 0")
            return f"{t('volume')}: {a ** 3:.6g}\n{t('surface')}: {6 * a * a:.6g}"

        if shape == "box":
            if a <= 0 or b <= 0 or c <= 0:
                raise CalcError("Стороны должны быть > 0")
            vol = a * b * c
            surf = 2 * (a * b + a * c + b * c)
            return f"{t('volume')}: {vol:.6g}\n{t('surface')}: {surf:.6g}"

        if shape == "sphere":
            if a <= 0:
                raise CalcError("Радиус должен быть > 0")
            return f"{t('volume')}: {(4 / 3) * math.pi * a ** 3:.6g}\n{t('surface')}: {4 * math.pi * a * a:.6g}"

        if shape == "cylinder":
            if a <= 0 or h <= 0:
                raise CalcError("Радиус и высота должны быть > 0")
            vol = math.pi * a * a * h
            surf = 2 * math.pi * a * (a + h)
            return f"{t('volume')}: {vol:.6g}\n{t('surface')}: {surf:.6g}"

        if shape == "cone":
            if a <= 0 or h <= 0:
                raise CalcError("Радиус и высота должны быть > 0")
            slant = math.hypot(a, h)
            vol = (1 / 3) * math.pi * a * a * h
            surf = math.pi * a * (a + slant)
            return f"{t('volume')}: {vol:.6g}\n{t('surface')}: {surf:.6g}\n(l = {slant:.6g})"

        if shape == "pyramid":
            if a <= 0 or h <= 0:
                raise CalcError("Площадь основания и высота должны быть > 0")
            return f"{t('volume')}: {(1 / 3) * a * h:.6g}\n(⅓ · S · h)"

        raise CalcError(f"Unknown shape: {shape}")
