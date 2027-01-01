"""Мобильное приложение «Калькулятор» (Kivy) — готово к сборке в Android APK."""

from __future__ import annotations

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.tabbedpanel import TabbedPanel, TabbedPanelItem
from kivy.uix.textinput import TextInput

from core_mobile import CalcError, GeometrySolver, MobileMathEngine
from i18n import LANG_NAMES, LANG_ORDER, tr

BG_COLOR = (0.07, 0.08, 0.11, 1)
SURFACE_COLOR = (0.14, 0.16, 0.21, 1)
ACCENT_COLOR = (0.66, 0.78, 0.98, 1)
ACCENT_TEXT = (0.06, 0.09, 0.15, 1)
DANGER_COLOR = (0.95, 0.72, 0.71, 1)


class CalculatorApp(App):
    def __init__(self, **kwargs) -> None:
        super().__init__(**kwargs)
        self.lang = "ru"
        self.engine = MobileMathEngine(angle_mode="DEG")
        self.title = tr(self.lang, "app_title")

    def build(self) -> BoxLayout:
        Window.clearcolor = BG_COLOR
        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        # Шапка: «Калькулятор», DEG/RAD, переключатель языка RU/ՀԱՅ/EN
        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        self.header_title = Label(
            text=tr(self.lang, "app_title"),
            font_size=dp(22),
            bold=True,
            color=ACCENT_COLOR,
            halign="left",
            valign="middle",
        )
        self.header_title.bind(size=lambda w, s: setattr(w, "text_size", s))
        header.add_widget(self.header_title)

        self.angle_btn = Button(
            text=self.engine.angle_mode,
            size_hint_x=None,
            width=dp(68),
            background_normal="",
            background_color=SURFACE_COLOR,
            on_release=self._toggle_angle,
        )
        header.add_widget(self.angle_btn)

        self.lang_btn = Button(
            text=LANG_NAMES[self.lang],
            size_hint_x=None,
            width=dp(68),
            background_normal="",
            background_color=ACCENT_COLOR,
            color=ACCENT_TEXT,
            bold=True,
            on_release=self._cycle_lang,
        )
        header.add_widget(self.lang_btn)
        root.add_widget(header)

        # Вкладки
        self.tabs = TabbedPanel(do_default_tab=False, tab_height=dp(44), tab_width=dp(116))
        self.tab_calc = TabbedPanelItem(text=tr(self.lang, "tab_calc"), content=self._build_calc_tab())
        self.tab_alg = TabbedPanelItem(text=tr(self.lang, "tab_algebra"), content=self._build_algebra_tab())
        self.tab_geom = TabbedPanelItem(text=tr(self.lang, "tab_geom"), content=self._build_geometry_tab())

        self.tabs.add_widget(self.tab_calc)
        self.tabs.add_widget(self.tab_alg)
        self.tabs.add_widget(self.tab_geom)
        root.add_widget(self.tabs)
        return root

    def _build_calc_tab(self) -> BoxLayout:
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=(0, dp(8), 0, 0))
        self.calc_input = TextInput(
            text="",
            hint_text=tr(self.lang, "calc_placeholder"),
            multiline=False,
            font_size=dp(20),
            size_hint_y=None,
            height=dp(58),
            background_color=SURFACE_COLOR,
            foreground_color=(1, 1, 1, 1),
            cursor_color=ACCENT_COLOR,
        )
        box.add_widget(self.calc_input)

        self.calc_res = Label(
            text="0",
            font_size=dp(30),
            bold=True,
            size_hint_y=None,
            height=dp(54),
            halign="right",
            valign="middle",
        )
        self.calc_res.bind(size=lambda w, s: setattr(w, "text_size", s))
        box.add_widget(self.calc_res)

        grid = GridLayout(cols=4, spacing=dp(6))
        keys = [
            "sin(", "cos(", "tan(", "sqrt(",
            "ln(", "log(", "^", "pi",
            "C", "(", ")", "⌫",
            "7", "8", "9", "/",
            "4", "5", "6", "*",
            "1", "2", "3", "-",
            "ANS", "0", ".", "+",
            "!", "abs(", "e", "=",
        ]
        for k in keys:
            bg = SURFACE_COLOR
            fg = (1, 1, 1, 1)
            if k == "=":
                bg, fg = ACCENT_COLOR, ACCENT_TEXT
            elif k == "C":
                bg, fg = DANGER_COLOR, ACCENT_TEXT
            btn = Button(
                text=k,
                font_size=dp(18),
                bold=k in ("=", "C", "+", "-", "*", "/"),
                background_normal="",
                background_color=bg,
                color=fg,
                on_release=lambda inst, tok=k: self._on_calc_key(tok),
            )
            grid.add_widget(btn)
        box.add_widget(grid)
        return box

    def _build_algebra_tab(self) -> BoxLayout:
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=(0, dp(8), 0, 0))
        self.alg_info = Label(
            text=tr(self.lang, "alg_auto"),
            font_size=dp(13),
            size_hint_y=None,
            height=dp(36),
            halign="left",
            valign="middle",
            color=(0.75, 0.78, 0.85, 1),
        )
        self.alg_info.bind(size=lambda w, s: setattr(w, "text_size", s))
        box.add_widget(self.alg_info)

        self.alg_input = TextInput(
            text="x^2 - 5*x + 6 = 0",
            hint_text=tr(self.lang, "alg_hint"),
            multiline=False,
            font_size=dp(18),
            size_hint_y=None,
            height=dp(52),
            background_color=SURFACE_COLOR,
            foreground_color=(1, 1, 1, 1),
        )
        box.add_widget(self.alg_input)

        ops = GridLayout(cols=3, spacing=dp(6), size_hint_y=None, height=dp(104))
        self.alg_op_btns: dict[str, Button] = {}
        for op_key, label_key in (
            ("solve", "alg_op_solve"),
            ("diff", "alg_op_diff"),
            ("int", "alg_op_int"),
            ("simp", "alg_op_simp"),
            ("factor", "alg_op_factor"),
            ("expand", "alg_op_expand"),
        ):
            btn = Button(
                text=tr(self.lang, label_key),
                font_size=dp(14),
                bold=(op_key == "solve"),
                background_normal="",
                background_color=ACCENT_COLOR if op_key == "solve" else SURFACE_COLOR,
                color=ACCENT_TEXT if op_key == "solve" else (1, 1, 1, 1),
                on_release=lambda inst, o=op_key: self._run_algebra(o),
            )
            self.alg_op_btns[label_key] = btn
            ops.add_widget(btn)
        box.add_widget(ops)

        scroll = ScrollView()
        self.alg_out = Label(
            text=tr(self.lang, "alg_result"),
            font_size=dp(18),
            halign="left",
            valign="top",
            size_hint_y=None,
        )
        self.alg_out.bind(texture_size=lambda w, s: setattr(w, "height", max(dp(120), s[1] + dp(16))))
        self.alg_out.bind(size=lambda w, s: setattr(w, "text_size", (s[0], None)))
        scroll.add_widget(self.alg_out)
        box.add_widget(scroll)
        return box

    def _build_geometry_tab(self) -> BoxLayout:
        box = BoxLayout(orientation="vertical", spacing=dp(8), padding=(0, dp(8), 0, 0))
        self.geom_spinner = Spinner(
            text=tr(self.lang, f"shape_{GeometrySolver.SHAPES[0]}"),
            values=[tr(self.lang, f"shape_{s}") for s in GeometrySolver.SHAPES],
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_color=SURFACE_COLOR,
        )
        box.add_widget(self.geom_spinner)

        self.g_a = TextInput(hint_text=tr(self.lang, "geom_param_a"), input_filter="float", multiline=False, size_hint_y=None, height=dp(44), background_color=SURFACE_COLOR, foreground_color=(1, 1, 1, 1))
        self.g_b = TextInput(hint_text=tr(self.lang, "geom_param_b"), input_filter="float", multiline=False, size_hint_y=None, height=dp(44), background_color=SURFACE_COLOR, foreground_color=(1, 1, 1, 1))
        self.g_c = TextInput(hint_text=tr(self.lang, "geom_param_c"), input_filter="float", multiline=False, size_hint_y=None, height=dp(44), background_color=SURFACE_COLOR, foreground_color=(1, 1, 1, 1))
        self.g_h = TextInput(hint_text=tr(self.lang, "geom_param_h"), input_filter="float", multiline=False, size_hint_y=None, height=dp(44), background_color=SURFACE_COLOR, foreground_color=(1, 1, 1, 1))
        for w in (self.g_a, self.g_b, self.g_c, self.g_h):
            box.add_widget(w)

        self.geom_btn = Button(
            text=tr(self.lang, "geom_calc"),
            size_hint_y=None,
            height=dp(48),
            bold=True,
            background_normal="",
            background_color=ACCENT_COLOR,
            color=ACCENT_TEXT,
            on_release=lambda inst: self._run_geometry(),
        )
        box.add_widget(self.geom_btn)

        self.geom_out = Label(
            text=tr(self.lang, "geom_result"),
            font_size=dp(18),
            halign="left",
            valign="top",
        )
        self.geom_out.bind(size=lambda w, s: setattr(w, "text_size", s))
        box.add_widget(self.geom_out)
        return box

    def _toggle_angle(self, _inst: Button) -> None:
        self.angle_btn.text = self.engine.toggle_angle()

    def _cycle_lang(self, _inst: Button) -> None:
        idx = (LANG_ORDER.index(self.lang) + 1) % len(LANG_ORDER)
        self.lang = LANG_ORDER[idx]
        self._apply_lang()

    def _apply_lang(self) -> None:
        self.title = tr(self.lang, "app_title")
        self.header_title.text = tr(self.lang, "app_title")
        self.lang_btn.text = LANG_NAMES[self.lang]
        self.tab_calc.text = tr(self.lang, "tab_calc")
        self.tab_alg.text = tr(self.lang, "tab_algebra")
        self.tab_geom.text = tr(self.lang, "tab_geom")
        self.calc_input.hint_text = tr(self.lang, "calc_placeholder")
        self.alg_info.text = tr(self.lang, "alg_auto")
        self.alg_input.hint_text = tr(self.lang, "alg_hint")
        for label_key, btn in self.alg_op_btns.items():
            btn.text = tr(self.lang, label_key)
        self.geom_btn.text = tr(self.lang, "geom_calc")
        self.g_a.hint_text = tr(self.lang, "geom_param_a")
        self.g_b.hint_text = tr(self.lang, "geom_param_b")
        self.g_c.hint_text = tr(self.lang, "geom_param_c")
        self.g_h.hint_text = tr(self.lang, "geom_param_h")
        prev_idx = 0
        vals = list(self.geom_spinner.values)
        if self.geom_spinner.text in vals:
            prev_idx = vals.index(self.geom_spinner.text)
        new_vals = [tr(self.lang, f"shape_{s}") for s in GeometrySolver.SHAPES]
        self.geom_spinner.values = new_vals
        self.geom_spinner.text = new_vals[prev_idx]

    def _on_calc_key(self, tok: str) -> None:
        if tok == "C":
            self.calc_input.text = ""
            self.calc_res.text = "0"
        elif tok == "⌫":
            self.calc_input.text = self.calc_input.text[:-1]
        elif tok == "=":
            try:
                self.calc_res.text = self.engine.evaluate(self.calc_input.text)
            except CalcError as exc:
                self.calc_res.text = f"{tr(self.lang, 'err_prefix')}: {exc}"
        else:
            self.calc_input.text += tok

    def _run_algebra(self, op: str) -> None:
        try:
            self.alg_out.text = self.engine.run_algebra(op, self.alg_input.text, lang=self.lang)
        except CalcError as exc:
            self.alg_out.text = f"{tr(self.lang, 'err_prefix')}: {exc}"

    def _run_geometry(self) -> None:
        idx = self.geom_spinner.values.index(self.geom_spinner.text)
        shape = GeometrySolver.SHAPES[idx]
        def _f(inp: TextInput) -> float:
            return float(inp.text) if inp.text.strip() else 0.0
        try:
            self.geom_out.text = GeometrySolver.solve(shape, _f(self.g_a), _f(self.g_b), _f(self.g_c), _f(self.g_h), lang=self.lang)
        except (ValueError, CalcError) as exc:
            self.geom_out.text = f"{tr(self.lang, 'err_prefix')}: {exc}"


if __name__ == "__main__":
    CalculatorApp().run()
