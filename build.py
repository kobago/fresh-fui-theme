#!/usr/bin/env python3
"""FUI theme generator for Fresh (https://github.com/sinelaw/fresh).

One palette (tokens) -> themes/fui-{cyan,amber,green}.json + package.json.
Only the standard library is required. The palettes and the derivations
(code_bg lift, syntax calm) are the same as zed-fui-theme / vscode-fui-theme,
so the editors look alike.

A terminal has no alpha, so every "accent αN over X" of the design system is
flattened here with mix(X, accent, N).

Run: python3 build.py
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VERSION = "0.1.0"

PALETTES = {
    "Cyan": dict(
        accent="#00E5FF", accent_dim="#00788C",
        warn="#FFAA28", danger="#FF465A", ok="#50FFA0",
        text="#AAE6F0", text_dim="#5A8C9B",
        bg_deep="#060C12", bg_panel="#0A1620",
    ),
    "Amber": dict(
        accent="#FFB020", accent_dim="#8C6010",
        warn="#00E5FF", danger="#FF465A", ok="#50FFA0",
        text="#F0DCB4", text_dim="#96825A",
        bg_deep="#120C04", bg_panel="#1E1608",
    ),
    "Green": dict(
        accent="#46FF8C", accent_dim="#1E8246",
        warn="#FFAA28", danger="#FF465A", ok="#00E5FF",
        text="#B4F0C8", text_dim="#5A966E",
        bg_deep="#041008", bg_panel="#081C0E",
    ),
}

SELECTION_ALPHA = 0.35   # accent over bg (tokens: alpha-selection)
ROW_SELECTED_ALPHA = 0.22  # list / menu selection. tokens say 0.13 + a 3px bar; a TUI has no bar, so a bit stronger
HOVER_ALPHA = 0.10       # tokens: alpha-row-hover 0.05 .. button 0.12

# コードを読む面だけの読みやすさノブ (zed / vscode-fui-theme と同値)。両方 0 で tokens 素のままに戻る。
CODE_BG_LIFT = 0.10      # bg_deep -> text。真っ黒に近い地にコードを載せるとコントラストが立ちすぎる
SYNTAX_CALM = 0.35       # 構文色 -> text_dim。彩度と輝度を落とす。UI 側の意味色は素のまま使う


# --------------------------------------------------------------------------- colour helpers
def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexs(c):
    return "#%02x%02x%02x" % tuple(c)


def mix(a, b, t):
    """a*(1-t) + b*t"""
    return tuple(round(a[i] * (1 - t) + b[i] * t) for i in range(3))


def luminance(c):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(v) for v in c)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class Pal:
    """Palette tokens as RGB tuples, plus the few tints the editor needs."""

    def __init__(self, name, d):
        self.Name = name
        for k, v in d.items():
            setattr(self, k, rgb(v))
        white = (255, 255, 255)
        # accent_lt: a tint of the accent, not a fifth colour (function vs keyword).
        self.accent_lt = mix(self.accent, white, 0.38)
        # code_bg: コードを載せる面だけ地を持ち上げる。クローム (バー類・パネル) は bg_deep / bg_panel のまま
        self.code_bg = mix(self.bg_deep, self.text, CODE_BG_LIFT)
        # 地を持ち上げた分だけ補助色も持ち上げないと、コメントのコントラストが落ちる
        self.code_dim = mix(self.text_dim, self.text, CODE_BG_LIFT)
        # field: standard widget fill (accent_dim α0.28) flattened over bg_deep
        self.field = mix(self.bg_deep, self.accent_dim, 0.28)
        self.disabled = mix(self.text_dim, self.bg_deep, 0.35)
        # bright ANSI-style tints for hover states of solid indicators
        self.white = white

    def calm(self, c):
        """構文色を text_dim 方向へ寄せ、彩度と輝度を落とす。"""
        return mix(c, self.text_dim, SYNTAX_CALM)


def col(c, *modifiers):
    """A Fresh colour value: "#rrggbb", or {"color", "modifier"} when attributes are bundled."""
    if isinstance(c, tuple):
        c = hexs(c)
    return {"color": c, "modifier": list(modifiers)} if modifiers else c


# --------------------------------------------------------------------------- sections
def editor(p):
    code, a = p.code_bg, p.accent
    tint = lambda c, t: col(mix(code, c, t))  # noqa: E731
    return {
        "bg": col(code),
        "fg": col(p.text),
        # Fresh draws the real cursor via the terminal; this colours its own accents
        # (cursor-jump animation, focused panel border).
        "cursor": col(a),
        "inactive_cursor": col(p.accent_dim),
        "selection_bg": tint(a, SELECTION_ALPHA),
        "current_line_bg": tint(a, 0.06),
        # line numbers are text, so text_dim (accent_dim is for rules only)
        "line_number_fg": col(p.code_dim),
        "line_number_bg": col(code),
        "current_line_number_fg": col(a, "bold"),
        "gutter_separator_fg": col(p.accent_dim),
        # diff / conflict: meaning colours as faint washes, stronger for the changed span
        "diff_add_bg": tint(p.ok, 0.12),
        "diff_remove_bg": tint(p.danger, 0.14),
        "diff_add_highlight_bg": tint(p.ok, 0.26),
        "diff_remove_highlight_bg": tint(p.danger, 0.30),
        "diff_modify_bg": tint(p.warn, 0.10),
        "diff_add_collision_fg": col(p.text),
        "diff_remove_collision_fg": col(p.text),
        "diff_modify_collision_fg": col(p.text),
        # conflict_{ours,base,theirs}_bg are left out: Fresh 0.5.10 warns on them (newer than the release)
        "ruler_bg": tint(a, 0.05),
        "indentation_guide_fg": col(mix(code, p.accent_dim, 0.45)),
        # one accent: rainbows step through the accent's own brightness, not through hues
        **{f"indent_rainbow_{i + 1}": tint(a, t) for i, t in enumerate((0.04, 0.07, 0.10, 0.04, 0.07, 0.10))},
        "whitespace_indicator_fg": col(mix(code, p.accent_dim, 0.55)),
        "whitespace_indicator_selected_fg": col(p.text_dim),
        "bracket_match_fg": col(a, "bold"),
        **{f"bracket_rainbow_{i + 1}": col(c) for i, c in enumerate(
            (p.calm(a), p.calm(p.accent_lt), p.code_dim, p.calm(a), p.calm(p.accent_lt), p.code_dim))},
        "after_eof_bg": col(p.bg_deep),
    }


def ui(p):
    deep, panel, code, a = p.bg_deep, p.bg_panel, p.code_bg, p.accent
    sel = mix(panel, a, ROW_SELECTED_ALPHA)
    hover = mix(panel, a, HOVER_ALPHA)
    return {
        # -- tabs: active tab = the code surface it opens onto, label in accent
        "tab_active_fg": col(a, "bold"),
        "tab_active_bg": col(code),
        "tab_inactive_fg": col(p.text_dim),
        "tab_inactive_bg": col(deep),
        "tab_separator_bg": col(deep),
        "tab_separator_fg": col(p.accent_dim),
        "tab_close_hover_fg": col(p.danger),
        "tab_hover_bg": col(mix(deep, a, HOVER_ALPHA)),
        "tab_drop_zone_bg": col(mix(code, a, 0.15)),
        "tab_drop_zone_border": col(a),
        # -- menu bar + dropdowns
        "menu_bg": col(deep),
        "menu_fg": col(p.text),
        "menu_active_bg": col(mix(deep, a, ROW_SELECTED_ALPHA)),
        "menu_active_fg": col(a),
        "menu_dropdown_bg": col(panel),
        "menu_dropdown_fg": col(p.text),
        "menu_highlight_bg": col(sel),
        "menu_highlight_fg": col(a),
        "menu_border_fg": col(p.accent_dim),
        "menu_separator_fg": col(p.accent_dim),
        "menu_hover_bg": col(hover),
        "menu_hover_fg": col(p.text),
        "menu_disabled_fg": col(p.disabled),
        "menu_disabled_bg": col(panel),
        # -- status bar: chrome, not a coloured slab. Meaning colours only on indicators.
        "status_bar_fg": col(p.text_dim),
        "status_bar_bg": col(deep),
        "status_outer_fg": col(a),
        "status_outer_bg": col(panel),
        "status_inner_fg": col(p.text),
        "status_inner_bg": col(deep),
        "status_separator_fg": col(p.accent_dim),
        "status_separator_bg": col(deep),
        "status_palette_fg": col(a),
        "status_palette_bg": col(mix(deep, a, ROW_SELECTED_ALPHA)),
        "status_lsp_on_fg": col(p.ok),
        "status_lsp_on_bg": col(deep),
        "status_lsp_actionable_fg": col(p.warn),
        "status_lsp_actionable_bg": col(mix(deep, p.warn, 0.14)),
        # errors must not be missed: solid danger / warn blocks
        "status_warning_indicator_fg": col(deep, "bold"),
        "status_warning_indicator_bg": col(p.warn),
        "status_warning_indicator_hover_fg": col(deep, "bold"),
        "status_warning_indicator_hover_bg": col(mix(p.warn, p.white, 0.3)),
        "status_error_indicator_fg": col(deep, "bold"),
        "status_error_indicator_bg": col(p.danger),
        "status_error_indicator_hover_fg": col(deep, "bold"),
        "status_error_indicator_hover_bg": col(mix(p.danger, p.white, 0.3)),
        # -- prompt / popups / completion
        "prompt_fg": col(p.text),
        "prompt_bg": col(panel),
        "prompt_selection_fg": col(p.text),
        "prompt_selection_bg": col(mix(panel, a, SELECTION_ALPHA)),
        "popup_border_fg": col(p.accent_dim),
        "popup_bg": col(panel),
        "popup_selection_bg": col(sel),
        "popup_selection_fg": col(a),
        "popup_text_fg": col(p.text),
        "text_input_selection_bg": col(mix(panel, a, SELECTION_ALPHA)),
        "list_drop_target_bg": col(mix(panel, a, 0.15)),
        "suggestion_bg": col(panel),
        "suggestion_fg": col(p.text),
        "suggestion_selected_bg": col(sel),
        "settings_selected_bg": col(sel),
        "settings_selected_fg": col(a),
        # -- help
        "help_bg": col(deep),
        "help_fg": col(p.text),
        "help_key_fg": col(a),
        "help_separator_fg": col(p.accent_dim),
        "help_indicator_fg": col(p.warn),
        "help_indicator_bg": col(deep),
        "inline_code_bg": col(p.field),
        # -- rules & scrollbars
        "split_separator_fg": col(p.accent_dim),
        "split_separator_hover_fg": col(a),
        "scrollbar_track_fg": col(mix(code, a, 0.04)),
        "scrollbar_thumb_fg": col(mix(code, a, 0.22)),
        "scrollbar_track_hover_fg": col(mix(code, a, 0.08)),
        "scrollbar_thumb_hover_fg": col(mix(code, a, 0.45)),
        "compose_margin_bg": col(deep),
        "blame_header_fg": col(p.text),
        "blame_header_bg": col(p.field),
        "semantic_highlight_bg": col(mix(code, a, 0.15)),
        "tour_step_bg": col(mix(code, a, 0.18)),
        "terminal_bg": col(code),
        "terminal_fg": col(p.text),
        # -- file explorer: panel ground, frame in accent_dim, accent when focused
        "file_explorer_bg": col(panel),
        "file_explorer_fg": col(p.text),
        "file_explorer_border_fg": col(p.accent_dim),
        "file_explorer_border_focused_fg": col(a),
        "file_explorer_indicator_fg": col(p.text_dim),
        "file_explorer_directory_fg": col(a),
        "file_explorer_pinned_bg": col(mix(panel, a, 0.06)),
        "dock_heading_fg": col(a),
        # one accent: file-type icons in one quiet colour instead of the built-in rainbow
        "file_icon_fg": col(p.text_dim),
        "file_status_added_fg": col(p.ok),
        "file_status_modified_fg": col(p.warn),
        "file_status_deleted_fg": col(p.danger),
        "file_status_renamed_fg": col(a),
        "file_status_untracked_fg": col(p.text_dim),
        "file_status_conflicted_fg": col(p.danger),
    }


def search(p):
    code = p.code_bg
    return {
        "match_bg": col(mix(code, p.warn, 0.30)),
        "match_fg": col(p.text),
        "current_match_bg": col(p.warn),
        "current_match_fg": col(p.bg_deep, "bold"),
        "label_bg": col(p.accent),
        "label_fg": col(p.bg_deep, "bold"),
    }


def diagnostic(p):
    code = p.code_bg
    return {
        "error_fg": col(p.danger),
        "error_bg": col(mix(code, p.danger, 0.14)),
        "warning_fg": col(p.warn),
        "warning_bg": col(mix(code, p.warn, 0.12)),
        "info_fg": col(p.accent),
        "info_bg": col(mix(code, p.accent, 0.10)),
        "hint_fg": col(p.code_dim),
        "hint_bg": col(mix(code, p.text_dim, 0.10)),
    }


def syntax(p):
    """4 base colours (text / code_dim / accent / accent tint) + 2 meaning colours
    (ok = strings, warn = literals), all calmed. danger is not used in syntax."""
    accent, accent_lt = p.calm(p.accent), p.calm(p.accent_lt)
    ok, warn = p.calm(p.ok), p.calm(p.warn)
    return {
        "keyword": col(accent),
        "string": col(ok),
        "comment": col(p.code_dim, "italic"),
        "function": col(accent_lt),
        "type": col(accent_lt),
        "variable": col(p.text),
        "variable_builtin": col(accent),
        "constant": col(warn),
        "number": col(warn),
        "operator": col(accent),
        "punctuation_bracket": col(p.code_dim),
        "punctuation_delimiter": col(p.code_dim),
        "property": col(p.text),
        "attribute": col(warn),
    }


# Glyphs: square ends (no rounded / slanted caps), `//` and `::` as the only separators.
CHROME = {
    "gutter_separator": True,
    "file_explorer_border": True,
    "tab_separator": "│",
    "status_bar_separator": "::",
}


def theme(p):
    return {
        "name": f"fui-{p.Name.lower()}",
        "editor": editor(p),
        "ui": ui(p),
        "search": search(p),
        "diagnostic": diagnostic(p),
        "syntax": syntax(p),
        "chrome": CHROME,
    }


# --------------------------------------------------------------------------- checks
def check(p):
    """Text 4.5:1 on the grounds it sits on; rules / glyphs 3:1."""
    grounds = {"bg_deep": p.bg_deep, "bg_panel": p.bg_panel, "code_bg": p.code_bg}
    text = {"text": p.text, "accent": p.accent, "text_dim": p.text_dim, "warn": p.warn,
            "danger": p.danger, "ok": p.ok}
    bad = []
    for gn, g in grounds.items():
        for tn, t in text.items():
            if tn == "text_dim" and gn == "code_bg":
                continue  # code_bg carries code_dim instead
            if contrast(t, g) < 4.5:
                bad.append(f"{tn} on {gn} {contrast(t, g):.2f}")
    syn = syntax(p)
    for k, v in syn.items():
        c = rgb(v["color"] if isinstance(v, dict) else v)
        if contrast(c, p.code_bg) < 4.5:
            bad.append(f"syntax.{k} on code_bg {contrast(c, p.code_bg):.2f}")
    for k in ("code_dim",):
        if contrast(getattr(p, k), p.code_bg) < 4.5:
            bad.append(f"{k} on code_bg {contrast(getattr(p, k), p.code_bg):.2f}")
    if contrast(p.accent_dim, p.bg_deep) < 3:
        bad.append("accent_dim on bg_deep < 3")
    return bad


# --------------------------------------------------------------------------- output
def main():
    out_dir = ROOT / "themes"
    out_dir.mkdir(exist_ok=True)
    entries = []
    for name, d in PALETTES.items():
        p = Pal(name, d)
        for msg in check(p):
            print(f"  ! {name}: {msg}")
        t = theme(p)
        path = out_dir / f"{t['name']}.json"
        path.write_text(json.dumps(t, indent=2, ensure_ascii=False) + "\n")
        entries.append({"name": t["name"], "file": f"themes/{path.name}", "variant": "dark"})
        print(f"wrote {path.relative_to(ROOT)}")

    manifest = {
        "$schema": "https://raw.githubusercontent.com/sinelaw/fresh/main/crates/fresh-editor/plugins/schemas/package.schema.json",
        "name": "fui-theme",
        "version": VERSION,
        "description": "Futuristic UI (sci-fi HUD) themes: dark ground, one luminous accent, thin lines. Cyan / Amber / Green.",
        "type": "theme-pack",
        "author": "kobago",
        "license": "MIT",
        "repository": "https://github.com/kobago/fresh-fui-theme",
        "keywords": ["fui", "sci-fi", "hud", "dark", "cyan", "amber", "green"],
        "fresh": {"themes": entries},
    }
    (ROOT / "package.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("wrote package.json")


if __name__ == "__main__":
    main()
