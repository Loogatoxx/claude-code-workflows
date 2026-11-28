#!/usr/bin/env python3
"""Génère les bannières du dépôt claude-code-workflows (claire et sombre) en SVG animé.

Même grille d'azulejos que la bannière du profil GitHub, pour une identité cohérente.

Pourquoi un script plutôt qu'un SVG écrit à la main : la grille d'azulejos compte
une quarantaine de carreaux, chacun avec son propre délai d'animation. Les placer
à la main serait long et fragile ; ici on change une couleur ou une taille à un
seul endroit et on régénère les deux thèmes.

Usage : python3 assets/generate_banner.py
"""
from pathlib import Path

L, H = 1280, 320          # taille de la bannière
T = 64                    # côté d'un carreau d'azulejo
X0 = L - 8 * T            # la grille occupe les 8 dernières colonnes
COLS, ROWS = 8, 5
ACCENT = (5, 2)           # le carreau « en cours de construction » (colonne, ligne)

THEMES = {
    "light": dict(fond="#f7f4ec", encre="#1d4f91", texte="#141b24", doux="#5b6672",
                  trait="#1d4f91", accent="#e8674a", papier_carreau="#fbf9f3"),
    "dark":  dict(fond="#0d1117", encre="#5b9be6", texte="#eef2f6", doux="#97a3af",
                  trait="#5b9be6", accent="#f08a6c", papier_carreau="#111824"),
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"


def carreau(c: dict, couleur: str) -> str:
    """Un carreau d'azulejo de T×T : quarts de cercle aux coins (ils forment des
    cercles complets avec les carreaux voisins), losange et fleur à quatre pétales."""
    m = T / 2
    return f'''
    <rect width="{T}" height="{T}" fill="{c['papier_carreau']}"/>
    <g fill="none" stroke="{couleur}" stroke-width="2">
      <path d="M0 18 A18 18 0 0 0 18 0"/><path d="M{T-18} 0 A18 18 0 0 0 {T} 18"/>
      <path d="M{T} {T-18} A18 18 0 0 0 {T-18} {T}"/><path d="M18 {T} A18 18 0 0 0 0 {T-18}"/>
      <path d="M{m} 6 L{T-6} {m} L{m} {T-6} L6 {m} Z" stroke-width="1.4" opacity="0.8"/>
    </g>
    <g fill="{couleur}">
      <ellipse cx="{m}" cy="{m-9}" rx="4.5" ry="8"/><ellipse cx="{m}" cy="{m+9}" rx="4.5" ry="8"/>
      <ellipse cx="{m-9}" cy="{m}" rx="8" ry="4.5"/><ellipse cx="{m+9}" cy="{m}" rx="8" ry="4.5"/>
      <circle cx="0" cy="0" r="5"/><circle cx="{T}" cy="0" r="5"/>
      <circle cx="{T}" cy="{T}" r="5"/><circle cx="0" cy="{T}" r="5"/>
    </g>
    <circle cx="{m}" cy="{m}" r="3.2" fill="{c['papier_carreau']}"/>
    <rect width="{T}" height="{T}" fill="none" stroke="{couleur}" stroke-opacity="0.18"/>'''


def banniere(nom: str, c: dict) -> str:
    tuiles = []
    for col in range(COLS):
        for lig in range(ROWS):
            x, y = X0 + col * T, lig * T
            d = 0.25 + (col + lig) * 0.09          # vague diagonale de construction
            if (col, lig) == ACCENT:
                tuiles.append(
                    f'<g class="t accent" style="animation-delay:{d + 0.6:.2f}s,{d + 1.6:.2f}s" '
                    f'transform="translate({x} {y})"><use href="#carreau-accent"/></g>')
            else:
                tuiles.append(
                    f'<g class="t" style="animation-delay:{d:.2f}s,{d + 3:.2f}s" '
                    f'transform="translate({x} {y})"><use href="#carreau"/></g>')

    # textLength fige la largeur de la commande : le curseur tombe juste quelle que soit la police.
    commande = "/plugin marketplace add Loogatoxx/claude-code-workflows"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {L} {H}" width="{L}" height="{H}" role="img"
     aria-label="claude-code-workflows — skills, commands and hooks for Claude Code">
  <style>
    .t {{ opacity: 0; transform-box: fill-box; transform-origin: center;
          animation: construire .7s cubic-bezier(.2,.8,.2,1) both, respirer 7s ease-in-out infinite; }}
    .t.accent {{ animation: construire .7s cubic-bezier(.2,.8,.2,1) both, clignoter 2.4s ease-in-out infinite; }}
    @keyframes construire {{ from {{ opacity: 0; scale: .6; }} to {{ opacity: 1; scale: 1; }} }}
    @keyframes respirer {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .55; }} }}
    @keyframes clignoter {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .35; }} }}
    .frappe {{ animation: taper 2.2s steps({len(commande)}) 1.2s both; }}
    @keyframes taper {{ from {{ width: 0; }} to {{ width: {len(commande) * 10.85:.0f}px; }} }}
    .curseur {{ animation: curseur 1s steps(1) infinite; }}
    @keyframes curseur {{ 50% {{ opacity: 0; }} }}
    .apparaitre {{ animation: apparaitre .9s ease-out both; }}
    @keyframes apparaitre {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
    @media (prefers-reduced-motion: reduce) {{
      .t, .t.accent, .frappe, .curseur, .apparaitre {{ animation: none; opacity: 1; }}
      .frappe {{ width: {len(commande) * 10.85:.0f}px; }}
    }}
  </style>
  <defs>
    <g id="carreau">{carreau(c, c['encre'])}</g>
    <g id="carreau-accent">{carreau(c, c['accent'])}</g>
    <linearGradient id="fondu" x1="0" x2="1">
      <stop offset="0" stop-color="{c['fond']}" stop-opacity="1"/>
      <stop offset="1" stop-color="{c['fond']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="clip-frappe"><rect class="frappe" x="98" y="196" height="30" width="0"/></clipPath>
    <clipPath id="arrondi"><rect width="{L}" height="{H}" rx="16"/></clipPath>
  </defs>

  <g clip-path="url(#arrondi)">
    <rect width="{L}" height="{H}" fill="{c['fond']}"/>
    {''.join(tuiles)}
    <rect x="{X0 - 10}" width="220" height="{H}" fill="url(#fondu)"/>
  </g>

  <g class="apparaitre">
    <text x="72" y="66" font-family="{MONO}" font-size="14" fill="{c['doux']}" letter-spacing="2">LOOGATOXX · CLAUDE CODE</text>
    <text x="70" y="132" font-family="{SANS}" font-size="52" font-weight="800" fill="{c['texte']}" letter-spacing="-1.5">claude-code-workflows</text>
    <text x="72" y="172" font-family="{SANS}" font-size="23" font-weight="600" fill="{c['encre']}">Skills · commands · hooks — one plugin marketplace</text>
  </g>

  <text x="72" y="217" font-family="{MONO}" font-size="18" fill="{c['accent']}">›</text>
  <g clip-path="url(#clip-frappe)">
    <text x="98" y="217" font-family="{MONO}" font-size="18" fill="{c['texte']}" textLength="{len(commande) * 10.85:.0f}" lengthAdjust="spacingAndGlyphs">{commande}</text>
  </g>
  <rect class="curseur" x="{98 + len(commande) * 10.85 + 4:.0f}" y="202" width="9" height="19" fill="{c['accent']}"/>
  <text x="72" y="252" font-family="{MONO}" font-size="15" fill="{c['doux']}" class="apparaitre" style="animation-delay:3.4s">→ multi-AI bridge · token economy · secret guard · learning coach</text>
</svg>
'''


if __name__ == "__main__":
    ici = Path(__file__).parent
    for nom, couleurs in THEMES.items():
        (ici / f"banner-{nom}.svg").write_text(banniere(nom, couleurs), encoding="utf-8")
        print(f"banner-{nom}.svg écrit")
