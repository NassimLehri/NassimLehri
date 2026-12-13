"""
services/export_pptx.py
=======================
Présentation PowerPoint du comité mensuel (16:9), prête à projeter : une diapositive par section, avec des
graphiques PowerPoint NATIFS (modifiables dans PowerPoint : couleurs, libellés, données) et des tableaux.

Diapositives : titre et faits marquants ; anomalies (chiffres clés et créées / corrigées / backlog vs mois
précédent) ; délais par priorité ; cas à expliquer et commentaires ; flux et livraisons (avec les anomalies
relivrées après le mois) ; chaîne de valeur par projet × type ; historiques sur 12 mois (délais, chaîne de
valeur) quand ils sont fournis ; sprints clôturés ; actions et décisions.
"""

from __future__ import annotations

import io
from datetime import datetime
from typing import Any, Dict, List, Optional, Sequence

import pandas as pd
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.util import Emu, Inches, Pt

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
GREY = RGBColor(0x66, 0x66, 0x66)
GREEN, ORANGE, BLUE = RGBColor(0x2E, 0x9E, 0x5B), RGBColor(0xE6, 0x9F, 0x00), RGBColor(0x2E, 0x6F, 0xB5)
ALERT = RGBColor(0xD3, 0x54, 0x00)
W, H = Inches(13.333), Inches(7.5)
MAX_ROWS = 12


def _fmt(value: Any, unit: str = "", digits: int = 1) -> str:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return "—"
    if isinstance(value, float):
        return f"{value:.{digits}f}{unit}".replace(".", ",")
    return f"{value}{unit}"


def _delta(cur: Any, prev: Any, digits: int = 0) -> str:
    try:
        d = float(cur) - float(prev)
    except (TypeError, ValueError):
        return ""
    if pd.isna(d):
        return ""
    return (f"{d:+.{digits}f}" if digits else f"{int(round(d)):+d}").replace(".", ",") + " vs mois préc."


def _text(slide, x, y, w, h, text: str, size: int = 14, bold: bool = False, color: RGBColor = None,
          italic: bool = False) -> None:
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size, run.font.bold, run.font.italic = Pt(size), bold, italic
        if color is not None:
            run.font.color.rgb = color


def _slide(prs, title: str, subtitle: str = ""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])     # vierge
    _text(slide, Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.7), title, 28, True, ACCENT)
    if subtitle:
        _text(slide, Inches(0.5), Inches(0.95), Inches(12.3), Inches(0.4), subtitle, 12, color=GREY, italic=True)
    return slide


def _tiles(slide, items: Sequence[tuple], y=Inches(1.5), height=Inches(1.25)) -> None:
    """Tuiles de chiffres clés : (libellé, valeur, sous-texte)."""
    n = max(len(items), 1)
    gap = Inches(0.2)
    width = int((W - Inches(1.0) - gap * (n - 1)) / n)
    for i, (label, value, sub) in enumerate(items):
        x = Inches(0.5) + i * (width + gap)
        shape = slide.shapes.add_shape(1, x, y, width, height)        # rectangle
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(0xF2, 0xF5, 0xF9)
        shape.line.color.rgb = RGBColor(0xD0, 0xD7, 0xE1)
        _text(slide, x + Inches(0.1), y + Inches(0.05), width - Inches(0.2), Inches(0.35), label, 11, color=GREY)
        _text(slide, x + Inches(0.1), y + Inches(0.35), width - Inches(0.2), Inches(0.5), value, 24, True)
        if sub:
            _text(slide, x + Inches(0.1), y + Inches(0.85), width - Inches(0.2), Inches(0.35), sub, 10, color=GREY)


def _table(slide, headers: List[str], rows: List[List[Any]], x=Inches(0.5), y=Inches(1.5), w=None,
           widths: Optional[List[float]] = None, size: int = 11) -> None:
    rows = rows[:MAX_ROWS]
    w = w or (W - Inches(1.0))
    shape = slide.shapes.add_table(len(rows) + 1, len(headers), x, y, w, Inches(0.4) * (len(rows) + 1))
    table = shape.table
    for j, ratio in enumerate(widths or [1 / len(headers)] * len(headers)):
        table.columns[j].width = Emu(int(w * ratio))
    for j, head in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = str(head)
        cell.text_frame.paragraphs[0].runs[0].font.size = Pt(size)
        cell.text_frame.paragraphs[0].runs[0].font.bold = True
    for i, row in enumerate(rows, start=1):
        for j, value in enumerate(row):
            cell = table.cell(i, j)
            cell.text = _fmt(value) if isinstance(value, float) else ("—" if value is None else str(value))
            if cell.text_frame.paragraphs[0].runs:
                cell.text_frame.paragraphs[0].runs[0].font.size = Pt(size)


def _chart(slide, kind, categories: List[str], series: Dict[str, List[Any]], x, y, w, h, title: str = "",
           colors: Optional[List[RGBColor]] = None, legend: bool = True, labels: bool = False):
    data = CategoryChartData()
    data.categories = categories
    for name, values in series.items():
        data.add_series(name, [None if v is None or (isinstance(v, float) and pd.isna(v)) else float(v)
                               for v in values])
    chart = slide.shapes.add_chart(kind, x, y, w, h, data).chart
    chart.has_legend = legend and len(series) > 1
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
    if title:
        chart.has_title = True
        chart.chart_title.text_frame.text = title
        chart.chart_title.text_frame.paragraphs[0].runs[0].font.size = Pt(13)
    for i, plot_series in enumerate(chart.plots[0].series):
        if colors and i < len(colors):
            if kind in (XL_CHART_TYPE.LINE_MARKERS, XL_CHART_TYPE.LINE):
                plot_series.format.line.color.rgb = colors[i]
            else:
                plot_series.format.fill.solid()
                plot_series.format.fill.fore_color.rgb = colors[i]
    if labels:
        chart.plots[0].has_data_labels = True
        chart.plots[0].data_labels.font.size = Pt(10)
        chart.plots[0].data_labels.number_format = "0.#"
        chart.plots[0].data_labels.number_format_is_linked = False
    return chart


def build_committee_pptx(app_name: str, committee: Dict[str, Any], notes: Dict[str, Any],
                         history: Optional[pd.DataFrame] = None,
                         vsm_history: Optional[pd.DataFrame] = None) -> bytes:
    from services.committee import scope_label

    c = committee
    mois, prev = c["mois"].strftime("%m/%Y"), c["mois_precedent"].strftime("%m/%Y")
    prs = Presentation()
    prs.slide_width, prs.slide_height = W, H

    # 1. Titre
    s = prs.slides.add_slide(prs.slide_layouts[6])
    _text(s, Inches(0.8), Inches(2.0), Inches(11.7), Inches(1.0), app_name, 40, True, ACCENT)
    _text(s, Inches(0.8), Inches(3.0), Inches(11.7), Inches(0.6), f"Comité mensuel — {mois}", 26)
    _text(s, Inches(0.8), Inches(3.7), Inches(11.7), Inches(0.8),
          f"Périmètre des anomalies : {scope_label(c)}\nComparaison avec {prev} ; généré le "
          f"{datetime.now():%d/%m/%Y à %H:%M}.", 13, color=GREY)
    if (notes.get("faits_marquants") or "").strip():
        _text(s, Inches(0.8), Inches(4.8), Inches(11.7), Inches(2.2), "Faits marquants\n" + notes["faits_marquants"],
              14)

    # 2. Anomalies
    a, ap = c["anomalies"], c["anomalies_precedent"]
    d, dp = c["delais"] or {}, c["delais_precedent"] or {}
    s = _slide(prs, "Anomalies", f"{mois}, comparé à {prev}")
    _tiles(s, [
        ("Créées", str(a["creees"]), _delta(a["creees"], ap["creees"])),
        ("Corrigées", str(a["corrigees"]), _delta(a["corrigees"], ap["corrigees"])),
        ("Backlog fin de mois", str(a["backlog_fin"]), _delta(a["backlog_fin"], ap["backlog_fin"])),
        ("dont annulées", str(a.get("annulees", 0)),
         "" if a.get("pct_annulees") is None else _fmt(float(a["pct_annulees"]), " %", 0) + " des créées"),
        ("Délai médian", _fmt(d.get("mediane"), " j"), _delta(d.get("mediane"), dp.get("mediane"), 1)),
        ("P85", _fmt(d.get("p85"), " j"), f"{d.get('nb', 0)} anomalie(s) mesurée(s)"),
    ])
    _chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, ["Créées", "Corrigées", "Backlog fin de mois"],
           {prev: [ap["creees"], ap["corrigees"], ap["backlog_fin"]], mois: [a["creees"], a["corrigees"], a["backlog_fin"]]},
           Inches(0.5), Inches(3.0), Inches(7.5), Inches(4.2), "Mois précédent et mois présenté",
           [RGBColor(0x9A, 0xA5, 0xB1), BLUE], labels=True)
    _text(s, Inches(8.3), Inches(3.2), Inches(4.5), Inches(3.5),
          f"Créées et corrigées dans le mois : {a.get('creees_et_corrigees', 0)}\n"
          f"Corrigées, créées avant : {a.get('corrigees_creees_avant', 0)}\n"
          f"Solde du mois : {a['creees'] - a['corrigees']:+d}\n"
          f"Délai moyen : {_fmt(d.get('moyenne'), ' j')}", 14)

    # 3. Délais par priorité
    by_prio = c.get("par_priorite")
    if by_prio is not None and not by_prio.empty:
        s = _slide(prs, "Délais de correction par priorité", "Jours (mesure du comité)")
        _table(s, ["Priorité", "Anomalies", "Médiane (j)", "Moyenne (j)", "P85 (j)"],
               [[r["Priorité"], r["Nb anomalies"], r["Médiane (j)"], r["Moyenne (j)"], r["P85 (j)"]]
                for _, r in by_prio.iterrows()], w=Inches(5.8))
        _chart(s, XL_CHART_TYPE.BAR_CLUSTERED, [str(p) for p in by_prio["Priorité"]],
               {"Médiane (j)": list(by_prio["Médiane (j)"]), "P85 (j)": list(by_prio["P85 (j)"])},
               Inches(6.6), Inches(1.5), Inches(6.2), Inches(5.5), "Médiane et P85 par priorité", [BLUE, ORANGE],
               labels=True)

    # 4. Cas à expliquer
    atyp = c.get("atypiques")
    if atyp is not None and not atyp.empty:
        comments = notes.get("tickets") or {}
        s = _slide(prs, "Cas à expliquer", "Délais atypiques du mois et commentaires saisis")
        _table(s, ["Ticket", "Priorité", "Délai (j)", "Commentaire"],
               [[r["Ticket"], r["Priorité"], r["Délai (j)"], comments.get(r["Ticket"], "")] for _, r in atyp.iterrows()],
               widths=[0.14, 0.12, 0.1, 0.64])
    points = c.get("points_attention") or []
    if points:
        s = _slide(prs, "Points d'attention", "Fiabilité des délais du mois")
        _text(s, Inches(0.5), Inches(1.5), Inches(12.3), Inches(5.5), "\n".join(f"• {p}" for p in points[:8]), 14)

    # 5. Flux et livraisons
    ct, ctp = c["cycle_time"], c["cycle_time_precedent"]
    lv, lvp = c["livraisons"], c["livraisons_precedent"]
    s = _slide(prs, "Flux et livraisons", f"{mois}, comparé à {prev}")
    _tiles(s, [
        ("Cycle Time médian", _fmt(ct["mediane"], " j"), _delta(ct["mediane"], ctp["mediane"], 1)),
        ("Tickets terminés", str(ct["nb"]), _delta(ct["nb"], ctp["nb"])),
        ("Jours de livraison", str(lv["jours"]), _delta(lv["jours"], lvp["jours"])),
        ("Tickets livrés", str(lv["tickets"]), _delta(lv["tickets"], lvp["tickets"])),
    ])
    late = c.get("relivrees_apres")
    if late is not None and not late.empty:
        _text(s, Inches(0.5), Inches(3.0), Inches(12), Inches(0.4),
              "Point d'attention : anomalies livrées dans le mois puis relivrées après", 14, True, ALERT)
        _table(s, ["Ticket", "Priorité", "Livraison dans le mois", "Dernière livraison"],
               [[r["Ticket"], r["Priorité"], pd.Timestamp(r["Livraison dans le mois"]).strftime("%d/%m/%Y %H:%M"),
                 pd.Timestamp(r["Dernière livraison"]).strftime("%d/%m/%Y %H:%M")] for _, r in late.iterrows()],
               y=Inches(3.5))

    # 6. Chaîne de valeur
    vsm = c.get("vsm")
    if vsm is not None and not vsm.empty:
        s = _slide(prs, "Chaîne de valeur", "Tickets terminés dans le mois, par projet × type ; médianes par étape "
                                            "additionnées, amont exclu")
        groups = [" · ".join(str(v) for v in (r["Projet"], r.get("Type")) if v is not None) for _, r in vsm.iterrows()]
        top = vsm.head(8)
        _chart(s, XL_CHART_TYPE.BAR_STACKED, groups[:8],
               {"Travail (j)": list(top["Travail (j)"]), "Attente (j)": list(top["Attente (j)"])},
               Inches(0.5), Inches(1.5), Inches(5.6), Inches(5.6), "Temps de la chaîne : travail et attente",
               [GREEN, ORANGE], labels=True)
        ar = lambda r: "—" if pd.isna(r.get("Avec allers-retours (%)")) else f"{r['Avec allers-retours (%)']:.0f} %"
        rows = [[g, r["Tickets"], r["Chaîne (j)"], "—" if pd.isna(r["Efficacité (%)"]) else f"{r['Efficacité (%)']:.0f} %",
                 ar(r), r["Attente la plus longue"], r["Retour arrière le plus fréquent"]]
                for g, (_, r) in zip(groups, vsm.iterrows())]
        _table(s, ["Projet · type", "Nb", "Chaîne", "Effic.", "Allers-retours", "Attente la plus longue",
                   "Retour arrière"], rows,
               x=Inches(6.3), w=Inches(6.6), widths=[0.18, 0.06, 0.09, 0.09, 0.12, 0.23, 0.23], size=10)
        over = [f"{g} : {r['Étapes au-delà du seuil']}" for g, (_, r) in zip(groups, vsm.iterrows())
                if r.get("Étapes au-delà du seuil") not in (None, "—")]
        if over:
            _text(s, Inches(6.3), Inches(6.4), Inches(6.6), Inches(0.9), "⚠ Au-delà du seuil d'alerte : "
                  + " | ".join(over), 11, True, ALERT)

    # 7. Historiques sur 12 mois
    if history is not None and not history.empty:
        s = _slide(prs, "Historique sur 12 mois", "Chiffres recalculés aujourd'hui, même périmètre")
        months = [pd.Timestamp(m).strftime("%m/%Y") for m in history["Mois"]]
        _chart(s, XL_CHART_TYPE.LINE_MARKERS, months,
               {"Délai médian (j)": list(history["Délai médian (j)"]),
                "Délai moyen (j)": list(history["Délai moyen (j)"])},
               Inches(0.5), Inches(1.5), Inches(6.1), Inches(5.6), "Délais de correction", [BLUE, ORANGE])
        _chart(s, XL_CHART_TYPE.COLUMN_CLUSTERED, months,
               {"Créées": list(history["Anomalies créées"]), "Corrigées": list(history["Anomalies corrigées"]),
                "Backlog fin de mois": list(history["Backlog fin de mois"])},
               Inches(6.8), Inches(1.5), Inches(6.1), Inches(5.6), "Anomalies", [RGBColor(0x9A, 0xA5, 0xB1), GREEN, ALERT])
    if vsm_history is not None and not vsm_history.empty:
        s = _slide(prs, "Chaîne de valeur sur 12 mois", "Par projet × type (4 groupes les plus fournis)")
        groups = vsm_history.groupby("Groupe")["Tickets"].sum().sort_values(ascending=False).index[:4]
        months = sorted(vsm_history["Mois"].unique())
        labels = [pd.Timestamp(m).strftime("%m/%Y") for m in months]
        for k, (col, title) in enumerate((("Efficacité (%)", "Efficacité de flux (%)"),
                                          ("Chaîne (j)", "Temps de la chaîne (j)"))):
            series = {}
            for g in groups:
                part = vsm_history[vsm_history["Groupe"] == g].set_index("Mois")[col]
                series[g] = [part.get(m) for m in months]
            _chart(s, XL_CHART_TYPE.LINE_MARKERS, labels, series, Inches(0.5 + 6.3 * k), Inches(1.5), Inches(6.1),
                   Inches(5.6), title)

    # 8. Sprints
    if c.get("sprints"):
        s = _slide(prs, "Sprints clôturés dans le mois")
        _table(s, ["Sprint", "SP terminés", "Tickets", "Jours-dev", "Pts/j-dev", "Objectif"],
               [[sp["Sprint"], sp["SP terminés"], sp["Tickets terminés"],
                 sp["Jours-dev"] if pd.notna(sp["Jours-dev"]) else "—",
                 sp["Célérité (pts/j-dev)"] if pd.notna(sp["Célérité (pts/j-dev)"]) else "—", sp["Objectif atteint"]]
                for sp in c["sprints"]], widths=[0.3, 0.12, 0.12, 0.14, 0.14, 0.18])

    # 9. Actions
    if (notes.get("actions") or "").strip():
        s = _slide(prs, "Actions et décisions")
        _text(s, Inches(0.5), Inches(1.5), Inches(12.3), Inches(5.5), notes["actions"], 16)

    out = io.BytesIO()
    prs.save(out)
    return out.getvalue()
