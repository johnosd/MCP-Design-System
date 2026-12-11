"""The 13 base component models (logic/derivation-and-quality.md §2).

Everything visual comes from `var(--c-*)` and `var(--color-*)`: those variables are computed from the
site by `derive.py`. A literal colour, font, radius or shadow in this file is a defect (I-06).
Texts are neutral; no price, person, metric or testimonial is invented.
"""
import re

COMMON = (".ds{font-family:var(--c-font);font-size:var(--c-fs);line-height:var(--c-lh);font-weight:var(--c-weight-body);color:var(--c-text)}"
          ".ds [hidden]{display:none!important}"
          "@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}")
RING = "outline:var(--c-ring);outline-offset:var(--c-ring-offset)"
TRANSITION = ("transition:background-color var(--c-duration) var(--c-ease),border-color var(--c-duration) var(--c-ease),"
              "color var(--c-duration) var(--c-ease),box-shadow var(--c-duration) var(--c-ease)")
HEAD = "font-size:calc(var(--c-fs)*1.25);font-weight:var(--c-weight-head);line-height:1.25"
SURFACE = "background:var(--c-surface);border:var(--c-edge-border);border-radius:var(--c-radius-surface);box-shadow:var(--c-edge-shadow)"
ICON = ('<svg class="ico" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10" stroke="currentColor" stroke-width="2" fill="none"/></svg>')

FAMILY_CSS = {}
BUTTON_CSS = (
    ".btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--c-gap-sm);padding:var(--c-pad-y) var(--c-pad-x);"
    "border:var(--c-border-width) solid transparent;border-radius:var(--c-radius-control);font-family:var(--c-font);font-size:var(--c-fs);"
    "line-height:var(--c-lh);font-weight:var(--c-weight-ctl);text-transform:var(--c-transform);letter-spacing:var(--c-tracking);"
    "color:var(--c-text);background:transparent;cursor:pointer;" + TRANSITION + "}"
    ".btn-primary{background:var(--c-accent);color:var(--c-on-accent)}"
    ".btn-primary:hover,.btn-primary.is-hover{background:var(--c-accent-hover)}"
    ".btn-primary:active,.btn-primary.is-active{background:var(--c-accent-active)}"
    ".btn-secondary{background:var(--c-surface);border-color:var(--c-line)}"
    ".btn-secondary:hover,.btn-secondary.is-hover{background:var(--c-surface-hover)}"
    ".btn-secondary:active,.btn-secondary.is-active{background:var(--c-surface-active)}"
    ".btn-outline{border-color:var(--c-line-strong)}.btn-ghost{border-color:transparent}"
    ".btn-outline:hover,.btn-outline.is-hover,.btn-ghost:hover,.btn-ghost.is-hover{background:var(--c-wash)}"
    ".btn-outline:active,.btn-outline.is-active,.btn-ghost:active,.btn-ghost.is-active{background:var(--c-wash-strong)}"
    ".btn:focus-visible,.btn.is-focus{" + RING + "}"
    ".btn:disabled,.btn.is-disabled{opacity:var(--c-disabled);cursor:default;pointer-events:none}"
    ".btn-sm{padding:calc(var(--c-pad-y)*.6) calc(var(--c-pad-x)*.7);font-size:calc(var(--c-fs)*.875)}"
    ".btn-lg{padding:calc(var(--c-pad-y)*1.25) calc(var(--c-pad-x)*1.25);font-size:calc(var(--c-fs)*1.125)}"
    ".ico{width:1em;height:1em;flex:none}")
FAMILY_CSS["button"] = BUTTON_CSS

FAMILY_CSS["badge"] = (
    ".badge{display:inline-flex;align-items:center;gap:var(--c-gap-sm);padding:calc(var(--c-pad-y)*.25) calc(var(--c-pad-x)*.5);"
    "border:var(--c-border-width) solid var(--c-line);border-radius:var(--c-radius-control);background:var(--c-surface);color:var(--c-text);"
    "font-size:calc(var(--c-fs)*.8);line-height:1.4;font-weight:var(--c-weight-ctl);text-transform:var(--c-transform);letter-spacing:var(--c-tracking)}"
    ".badge::before{content:\"\";width:.5em;height:.5em;border-radius:50%;background:var(--dot,var(--c-muted))}"
    ".badge-neutral::before{display:none}"
    ".badge-accent{background:var(--c-accent);border-color:var(--c-accent);color:var(--c-on-accent)}.badge-accent::before{display:none}"
    ".badge-success{--dot:var(--c-success);border-color:var(--c-success)}.badge-warning{--dot:var(--c-warning);border-color:var(--c-warning)}"
    ".badge-danger{--dot:var(--c-danger);border-color:var(--c-danger)}")

FAMILY_CSS["field"] = (
    ".field{display:grid;gap:var(--c-gap-sm);min-width:14rem;max-width:100%}.field label{font-weight:var(--c-weight-ctl)}"
    ".input{display:block;width:100%;padding:var(--c-pad-y) var(--c-pad-x);background:var(--c-bg);color:var(--c-text);"
    "border:var(--c-border-width) solid var(--c-line-strong);border-radius:var(--c-radius-control);font-family:var(--c-font);font-size:var(--c-fs);"
    "line-height:var(--c-lh);" + TRANSITION + "}"
    ".input::placeholder{color:var(--c-muted);opacity:1}textarea.input{resize:vertical;min-height:5rem}"
    ".input:focus-visible,.input.is-focus{" + RING + ";border-color:var(--c-focus)}"
    ".input:disabled,.input.is-disabled{opacity:var(--c-disabled);cursor:default}"
    ".input-error{border-color:var(--c-danger)}.help{font-size:calc(var(--c-fs)*.875);color:var(--c-muted)}"
    ".help-error{color:var(--c-danger-text)}")

FAMILY_CSS["choice"] = (
    ".opt{display:inline-flex;align-items:center;gap:var(--c-gap-sm);cursor:pointer}"
    ".opt input{appearance:none;-webkit-appearance:none;flex:none;display:grid;place-content:center;width:1.25em;height:1.25em;margin:0;"
    "background:var(--c-bg);border:var(--c-border-width) solid var(--c-line-strong);border-radius:var(--c-radius-control);cursor:inherit;" + TRANSITION + "}"
    ".opt input[type=radio]{border-radius:50%}"
    ".opt input:checked{background:var(--c-accent);border-color:var(--c-accent)}"
    ".opt input[type=checkbox]:not([role=switch]):checked::after{content:\"\";width:.7em;height:.7em;background:var(--c-on-accent);"
    "clip-path:polygon(14% 52%,0 66%,40% 100%,100% 22%,86% 8%,39% 72%)}"
    ".opt input[type=radio]:checked::after{content:\"\";width:.5em;height:.5em;border-radius:50%;background:var(--c-on-accent)}"
    ".opt input[role=switch]{width:2.5em;height:1.4em;place-content:center start;padding:.15em}"
    ".opt input[role=switch]::after{content:\"\";width:1em;height:1em;border-radius:inherit;background:var(--c-text);" + TRANSITION + "}"
    ".opt input[role=switch]:checked{place-content:center end}.opt input[role=switch]:checked::after{background:var(--c-on-accent)}"
    ".opt input:focus-visible,.opt.is-focus input{" + RING + "}"
    ".opt:has(input:disabled){opacity:var(--c-disabled);cursor:default}")

FAMILY_CSS["tabs"] = (
    ".tabs{max-width:100%;min-width:16rem}.tablist{display:flex;gap:var(--c-gap-sm);border-bottom:var(--c-border-width) solid var(--c-line)}"
    ".tab{padding:var(--c-pad-y) var(--c-pad-x);background:transparent;color:var(--c-muted);border:0;border-bottom:var(--c-ring-width) solid transparent;"
    "margin-bottom:calc(var(--c-border-width)*-1);font-family:var(--c-font);font-size:var(--c-fs);line-height:var(--c-lh);"
    "font-weight:var(--c-weight-ctl);text-transform:var(--c-transform);cursor:pointer;" + TRANSITION + "}"
    ".tab[aria-selected=true]{color:var(--c-text);border-bottom-color:var(--c-accent)}"
    ".tab:hover,.tab.is-hover{color:var(--c-text);background:var(--c-wash)}"
    ".tab:focus-visible,.tab.is-focus{" + RING + ";outline-offset:calc(var(--c-ring-offset)*-1)}"
    ".tab:disabled{opacity:var(--c-disabled);cursor:default}"
    ".panel{padding:var(--c-pad-y) var(--c-pad-x)}")

FAMILY_CSS["card"] = (
    ".card{display:grid;gap:var(--c-gap);width:20rem;max-width:100%;padding:var(--c-pad-card);color:var(--c-text);" + SURFACE + ";" + TRANSITION + "}"
    ".card h3{" + HEAD + "}.card p{color:var(--c-muted)}"
    ".card-action:hover,.card-action.is-hover{border-color:var(--c-accent)}"
    ".card-action:focus-within{" + RING + "}")

FAMILY_CSS["list"] = (
    ".list{width:22rem;max-width:100%;list-style:none;overflow:hidden;" + SURFACE + "}"
    ".list li{display:grid;gap:.15em;padding:var(--c-pad-y) var(--c-pad-x);border-top:var(--c-border-width) solid var(--c-line)}"
    ".list li:first-child{border-top:0}.list b{font-weight:var(--c-weight-ctl)}.list span{font-size:calc(var(--c-fs)*.875);color:var(--c-muted)}")

FAMILY_CSS["table"] = (
    ".tbl{width:36rem;max-width:100%;overflow:auto;" + SURFACE + "}table{width:100%;border-collapse:collapse}"
    "th,td{padding:var(--c-pad-y) var(--c-pad-x);text-align:left;border-bottom:var(--c-border-width) solid var(--c-line)}"
    "th{font-weight:var(--c-weight-ctl);color:var(--c-muted);white-space:nowrap}tbody tr:last-child td{border-bottom:0}"
    "tbody tr:hover,tbody tr.is-hover{background:var(--c-wash)}")

FAMILY_CSS["modal"] = (
    ".modal-card{display:grid;gap:var(--c-gap);padding:var(--c-pad-card);width:26rem;max-width:100%;color:var(--c-text);" + SURFACE + "}"
    ".modal-card h3{" + HEAD + "}.modal-card p{color:var(--c-muted)}.modal-actions{display:flex;flex-wrap:wrap;justify-content:flex-end;gap:var(--c-gap-sm)}"
    "dialog.modal{padding:0;border:0;background:transparent;max-width:calc(100vw - 2rem);color:var(--c-text);overflow:visible}"
    "dialog.modal::backdrop{background:var(--c-scrim)}" + BUTTON_CSS)

FAMILY_CSS["notice"] = (
    ".notice{display:flex;align-items:flex-start;gap:var(--c-gap-sm);width:26rem;max-width:100%;padding:var(--c-pad-y) var(--c-pad-x);color:var(--c-text);"
    + SURFACE + ";border-left:calc(var(--c-ring-width)*2) solid var(--tone,var(--c-accent))}"
    ".notice-body{flex:1;display:grid;gap:.2em}.notice-body strong{font-weight:var(--c-weight-ctl)}.notice-body p{color:var(--c-muted)}"
    ".notice-info{--tone:var(--c-accent)}.notice-success{--tone:var(--c-success)}.notice-warning{--tone:var(--c-warning)}.notice-danger{--tone:var(--c-danger)}"
    ".notice-close{flex:none;width:2em;height:2em;display:grid;place-items:center;background:transparent;color:var(--c-text);border:0;"
    "border-radius:var(--c-radius-control);font-size:var(--c-fs);cursor:pointer}.notice-close:hover{background:var(--c-wash)}"
    ".notice-close:focus-visible{" + RING + "}.notice-demo{display:grid;gap:var(--c-gap-sm);justify-items:start}" + BUTTON_CSS)

FAMILY_CSS["dropdown"] = (
    ".dd{display:grid;gap:var(--c-gap-sm);justify-items:start;min-width:12rem;max-width:100%}"
    ".menu{display:grid;min-width:12rem;max-width:100%;padding:.25em;" + SURFACE + "}"
    ".menu button{text-align:left;padding:calc(var(--c-pad-y)*.6) var(--c-pad-x);background:transparent;color:var(--c-text);border:0;"
    "border-radius:var(--c-radius-control);font-family:var(--c-font);font-size:var(--c-fs);line-height:var(--c-lh);cursor:pointer}"
    ".menu button:hover,.menu button:focus-visible,.menu button.is-hover{background:var(--c-wash)}.menu button:focus-visible{" + RING + ";outline-offset:calc(var(--c-ring-offset)*-1)}"
    ".caret{width:.6em;height:.6em;border-right:2px solid currentColor;border-bottom:2px solid currentColor;transform:rotate(45deg) translate(-.1em,-.1em)}" + BUTTON_CSS)

FAMILY_CSS["empty"] = (
    ".empty{display:grid;justify-items:center;gap:var(--c-gap-sm);width:24rem;max-width:100%;padding:var(--c-pad-card);text-align:center;"
    "background:var(--c-surface);border:var(--c-border-width) dashed var(--c-line-strong);border-radius:var(--c-radius-surface)}"
    ".empty h3{" + HEAD + "}.empty p{color:var(--c-muted)}" + BUTTON_CSS)

FAMILY_CSS["loader"] = (
    "@keyframes ds-spin{to{transform:rotate(360deg)}}@keyframes ds-slide{from{transform:translateX(-100%)}to{transform:translateX(250%)}}"
    "@keyframes ds-pulse{50%{opacity:.45}}"
    ".ring{width:2.5em;height:2.5em;border:.25em solid var(--c-line);border-top-color:var(--c-accent);border-radius:50%;animation:ds-spin var(--c-loader-time) linear infinite}"
    ".bar{width:14rem;max-width:100%;height:.5em;overflow:hidden;background:var(--c-line);border-radius:var(--c-radius-control)}"
    ".bar i{display:block;width:40%;height:100%;background:var(--c-accent);border-radius:inherit;animation:ds-slide var(--c-loader-time) ease-in-out infinite}"
    ".skel{display:grid;gap:var(--c-gap-sm);width:16rem;max-width:100%}"
    ".skel i{display:block;height:1em;background:var(--c-line);border-radius:var(--c-radius-control);animation:ds-pulse var(--c-loader-time) ease-in-out infinite}"
    ".skel i:last-child{width:60%}")


def esc(text):
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def freeze(html):
    """Frozen states are pictures of a state: they take no focus and no clicks."""
    return html.replace("data-ds-root", "data-ds-root inert", 1)


def state(name, html, label=None, *, interactive=False):
    return {"name": name, "label": label, "html": html, "interactive": interactive}


def with_states(markup, states, *, frozen_from=1):
    """markup(kind) builds one state; the first one stays live, the rest are frozen."""
    out = []
    for index, (name, label, kind) in enumerate(states):
        html = markup(kind)
        out.append(state(name, html if index < frozen_from else freeze(html), label, interactive=index < frozen_from))
    return out


# ------------------------------------------------------------------ button
BUTTON_KINDS = (("primary", "Primário", "Botão primário", "primary"), ("secondary", "Secundário", "Botão secundário", "secondary"),
                ("outline", "Contorno", "Botão contorno", "outline"), ("ghost", "Discreto", "Botão discreto", "ghost"))
BUTTON_STATES = (("default", None, ""), ("hover", None, " is-hover"), ("active", None, " is-active"), ("focus", None, " is-focus"),
                 ("disabled", None, " is-disabled"))


def button_markup(style, extra="", text="Ação principal", attrs="", icon=""):
    return ('<div class="ds" data-ds-root><button type="button" class="btn btn-' + style + extra + '"' + attrs + ">" + icon + esc(text) + "</button></div>")


def button_variants():
    out = []
    for key, hierarchy, label, style in BUTTON_KINDS:
        states = []
        for index, (name, _, extra) in enumerate(BUTTON_STATES):
            html = button_markup(style, extra, attrs=" disabled" if name == "disabled" else "")
            states.append(state(name, html if index == 0 else freeze(html), interactive=index == 0))
        out.append({"key": key, "hierarchy": hierarchy, "label": label, "rule": "base_button_" + key, "states": states})
    sizes = [state("default", button_markup("primary", " btn-sm", "Pequeno"), "Pequeno", interactive=True),
             state("medium", freeze(button_markup("primary", "", "Médio")), "Médio"),
             state("large", freeze(button_markup("primary", " btn-lg", "Grande")), "Grande")]
    out.append({"key": "sizes", "hierarchy": None, "label": "Botão em três tamanhos", "rule": "base_button_sizes", "states": sizes})
    out.append({"key": "icon", "hierarchy": None, "label": "Botão com ícone", "rule": "base_button_icon",
                "states": [state("default", button_markup("primary", "", "Adicionar", icon=ICON), interactive=True)]})
    return out


# ------------------------------------------------------------------ badge
def badge_variants():
    kinds = (("default", "Neutro", "neutral", "Neutro"), ("accent", "Destaque", "accent", "Destaque"), ("success", "Sucesso", "success", "Concluído"),
             ("warning", "Alerta", "warning", "Atenção"), ("danger", "Erro", "danger", "Falha"))
    states = [state(name, '<div class="ds" data-ds-root><span class="badge badge-' + tone + '">' + esc(text) + "</span></div>", label)
              for name, label, tone, text in kinds]
    return [{"key": "status", "hierarchy": None, "label": "Badges de status", "rule": "base_badge", "states": states}]


# ------------------------------------------------------------------ field
def field_markup(kind="text", *, error=False, disabled=False, focus=False):
    flag = (" disabled" if disabled else "") + (' aria-invalid="true" aria-describedby="h"' if error else ' aria-describedby="h"')
    cls = "input" + (" input-error" if error else "") + (" is-focus" if focus else "") + (" is-disabled" if disabled else "")
    if kind == "textarea":
        control = '<textarea id="f" class="' + cls + '" rows="3" placeholder="Escreva aqui"' + flag + "></textarea>"
    elif kind == "select":
        control = '<select id="f" class="' + cls + '"' + flag + '><option>Primeira opção</option><option>Segunda opção</option><option>Terceira opção</option></select>'
    else:
        control = '<input id="f" class="' + cls + '" type="text" placeholder="Digite aqui"' + flag + ">"
    label = {"textarea": "Mensagem", "select": "Seleção"}.get(kind, "Rótulo do campo")
    help_text = "Mensagem de erro explicando o que corrigir." if error else "Texto de ajuda opcional."
    return ('<div class="ds field" data-ds-root><label for="f">' + label + "</label>" + control
            + '<p class="help' + (" help-error" if error else "") + '" id="h">' + help_text + "</p></div>")


def field_variants():
    text = [state("default", field_markup(), interactive=True), state("focus", freeze(field_markup(focus=True))),
            state("disabled", freeze(field_markup(disabled=True)))]
    return [{"key": "text", "hierarchy": None, "label": "Campo de texto", "rule": "base_field_text", "states": text},
            {"key": "error", "hierarchy": None, "label": "Campo com erro", "rule": "base_field_error",
             "states": [state("default", field_markup(error=True), interactive=True)]},
            {"key": "textarea", "hierarchy": None, "label": "Área de texto", "rule": "base_field_textarea",
             "states": [state("default", field_markup("textarea"), interactive=True)]},
            {"key": "select", "hierarchy": None, "label": "Seleção", "rule": "base_field_select",
             "states": [state("default", field_markup("select"), interactive=True)]}]


# ------------------------------------------------------------------ choice
def choice_markup(kind, text, *, checked=False, disabled=False):
    role = ' role="switch"' if kind == "switch" else ""
    type_ = "radio" if kind == "radio" else "checkbox"
    name = ' name="g"' if kind == "radio" else ""
    return ('<div class="ds" data-ds-root><label class="opt"><input type="' + type_ + '"' + role + name + (" checked" if checked else "")
            + (" disabled" if disabled else "") + "><span>" + esc(text) + "</span></label></div>")


def choice_variants():
    out = []
    for key, label, text, on in (("checkbox", "Checkbox", "Aceitar os termos", "Marcado"), ("radio", "Radio", "Opção única", "Selecionado"),
                                 ("switch", "Switch", "Receber avisos", "Ligado")):
        states = [state("default", choice_markup(key, text), "Padrão", interactive=True),
                  state("checked", freeze(choice_markup(key, text, checked=True)), on),
                  state("disabled", freeze(choice_markup(key, text, disabled=True)), "Desabilitado")]
        out.append({"key": key, "hierarchy": None, "label": label, "rule": "base_choice_" + key, "states": states})
    return out


# ------------------------------------------------------------------ tabs
def tabs_markup(*, hover=False, focus=False, disabled=False):
    names = ("Visão geral", "Detalhes", "Histórico")
    buttons = ""
    for index, name in enumerate(names):
        extra = (" is-hover" if hover and index == 1 else "") + (" is-focus" if focus and index == 1 else "")
        off = " disabled" if disabled and index == 2 else ""
        buttons += ('<button type="button" class="tab' + extra + '" role="tab" id="t' + str(index) + '" aria-controls="p' + str(index)
                    + '" aria-selected="' + ("true" if index == 0 else "false") + '" tabindex="' + ("0" if index == 0 else "-1") + '"' + off + ">" + name + "</button>")
    panels = "".join('<div class="panel" role="tabpanel" id="p' + str(i) + '" aria-labelledby="t' + str(i) + '"' + ("" if i == 0 else " hidden")
                     + "><p>Conteúdo do painel " + esc(names[i].lower()) + ".</p></div>" for i in range(3))
    return '<div class="ds tabs" data-ds-root><div class="tablist" role="tablist" aria-label="Seções">' + buttons + "</div>" + panels + "</div>"


def tabs_variants():
    states = [state("default", tabs_markup(), interactive=True), state("hover", freeze(tabs_markup(hover=True))),
              state("focus", freeze(tabs_markup(focus=True))), state("disabled", freeze(tabs_markup(disabled=True)))]
    return [{"key": "tabs", "hierarchy": None, "label": "Abas", "rule": "base_tabs", "states": states}]


# ------------------------------------------------------------------ card, list, table, empty
def card_variants():
    plain = ('<div class="ds" data-ds-root><article class="card"><h3>Título do cartão</h3><p>Texto de apoio curto para descrever o conteúdo.</p></article></div>')
    action = ('<div class="ds" data-ds-root><article class="card card-action"><h3>Cartão com ação</h3><p>Texto de apoio curto para descrever o conteúdo.</p>'
              '<div><button type="button" class="btn btn-primary">Ação principal</button></div></article></div>')
    return [{"key": "plain", "hierarchy": None, "label": "Card simples", "rule": "base_card", "states": [state("default", plain)]},
            {"key": "action", "hierarchy": None, "label": "Card com ação", "rule": "base_card_action",
             "states": [state("default", action, interactive=True), state("hover", freeze(action.replace("card-action", "card-action is-hover")))]}]


def list_variants():
    rows = "".join("<li><b>Item " + str(i) + "</b><span>Descrição curta do item</span></li>" for i in (1, 2, 3))
    return [{"key": "list", "hierarchy": None, "label": "Lista", "rule": "base_list",
             "states": [state("default", '<div class="ds" data-ds-root><ul class="list">' + rows + "</ul></div>")]}]


def table_variants():
    body = "".join("<tr><td>Item " + str(i) + "</td><td>" + status + "</td><td>Categoria " + "AB"[i % 2] + "</td></tr>"
                   for i, status in ((1, "Ativo"), (2, "Em revisão"), (3, "Arquivado")))
    table = ('<div class="ds" data-ds-root><div class="tbl" tabindex="0" role="region" aria-label="Tabela de exemplo"><table><thead><tr><th scope="col">Nome</th>'
             '<th scope="col">Situação</th><th scope="col">Categoria</th></tr></thead><tbody>' + body + "</tbody></table></div></div>")
    return [{"key": "table", "hierarchy": None, "label": "Tabela", "rule": "base_table", "states": [state("default", table, interactive=True)]}]


def empty_variants():
    html = ('<div class="ds" data-ds-root><div class="empty"><h3>Nada por aqui ainda</h3><p>Quando houver conteúdo, ele aparece nesta área.</p>'
            '<button type="button" class="btn btn-outline">Ação sugerida</button></div></div>')
    return [{"key": "empty", "hierarchy": None, "label": "Estado vazio", "rule": "base_empty", "states": [state("default", html, interactive=True)]}]


# ------------------------------------------------------------------ operable: modal, dropdown, notice
def modal_variants():
    live = ('<div class="ds" data-ds-root><button type="button" class="btn btn-primary" data-ds-open aria-haspopup="dialog">Abrir modal</button>'
            '<dialog class="modal" aria-labelledby="mt" aria-describedby="md"><div class="modal-card"><h3 id="mt">Título do modal</h3>'
            '<p id="md">Descrição curta do que será decidido nesta janela.</p><div class="modal-actions">'
            '<button type="button" class="btn btn-ghost" data-ds-close>Cancelar</button>'
            '<button type="button" class="btn btn-primary" data-ds-close>Confirmar</button></div></div></dialog></div>')
    shown = ('<div class="ds" data-ds-root><div class="modal-card"><h3>Título do modal</h3><p>Descrição curta do que será decidido nesta janela.</p>'
             '<div class="modal-actions"><button type="button" class="btn btn-ghost">Cancelar</button><button type="button" class="btn btn-primary">Confirmar</button></div></div></div>')
    return [{"key": "modal", "hierarchy": None, "label": "Modal", "rule": "base_modal",
             "states": [state("default", live, "Padrão", interactive=True), state("open", freeze(shown), "Aberto")]}]


def dropdown_markup(*, open_=False):
    items = "".join('<button type="button" role="menuitem" tabindex="-1">' + t + "</button>" for t in ("Primeira ação", "Segunda ação", "Terceira ação"))
    return ('<div class="ds dd" data-ds-root><button type="button" class="btn btn-outline" data-ds-menu aria-haspopup="menu" aria-expanded="' + ("true" if open_ else "false")
            + '">Ações<span class="caret" aria-hidden="true"></span></button><div class="menu" role="menu" aria-label="Ações"' + ("" if open_ else " hidden") + ">" + items + "</div></div>")


def dropdown_variants():
    return [{"key": "dropdown", "hierarchy": None, "label": "Menu suspenso", "rule": "base_dropdown",
             "states": [state("default", dropdown_markup(), "Padrão", interactive=True), state("open", freeze(dropdown_markup(open_=True)), "Aberto")]}]


def notice_markup(tone, title, text, *, live=False):
    close = '<button type="button" class="notice-close" data-ds-dismiss aria-label="Fechar aviso">&times;</button>' if live else ""
    show = '<button type="button" class="btn btn-outline btn-sm" data-ds-show hidden>Exibir aviso</button>' if live else ""
    return ('<div class="ds notice-demo" data-ds-root><div class="notice notice-' + tone + '" role="status"><div class="notice-body"><strong>' + esc(title)
            + "</strong><p>" + esc(text) + "</p></div>" + close + "</div>" + show + "</div>")


def notice_variants():
    tones = (("info", "Informação", "Mensagem informativa para acompanhar o contexto."), ("success", "Sucesso", "A ação foi concluída."),
             ("warning", "Atenção", "Revise este ponto antes de continuar."), ("danger", "Erro", "Não foi possível concluir a ação."))
    states = [state("default", notice_markup("info", "Informação", tones[0][2], live=True), "Informação", interactive=True)]
    states += [state(tone, freeze(notice_markup(tone, title, text)), title) for tone, title, text in tones[1:]]
    return [{"key": "notice", "hierarchy": None, "label": "Aviso", "rule": "base_notice", "states": states}]


def loader_variants():
    ring = '<div class="ds" data-ds-root><div class="ring" role="status" aria-label="Carregando"></div></div>'
    bar = '<div class="ds" data-ds-root><div class="bar" role="progressbar" aria-label="Carregando"><i></i></div></div>'
    skeleton = '<div class="ds" data-ds-root><div class="skel" role="status" aria-label="Carregando conteúdo"><i></i><i></i><i></i></div></div>'
    states = [state("default", ring, "Anel"), state("bar", bar, "Barra"), state("skeleton", skeleton, "Esqueleto")]
    return [{"key": "loader", "hierarchy": None, "label": "Carregamentos", "rule": "base_loader", "states": states}]


MODELS = {"button": button_variants, "badge": badge_variants, "field": field_variants, "choice": choice_variants, "tabs": tabs_variants,
          "card": card_variants, "list": list_variants, "table": table_variants, "modal": modal_variants, "notice": notice_variants,
          "dropdown": dropdown_variants, "empty": empty_variants, "loader": loader_variants}
ORDER = tuple(MODELS)


def css_for(family):
    return COMMON + FAMILY_CSS[family]


LITERAL = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|hsl)a?\(|\boklch\(|\boklab\(")
