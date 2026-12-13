"""
services/export_report.py
==========================
Génère un PDF de synthèse ("un-pager") à partir des KPI déjà calculés,
prêt à être partagé en comité de pilotage — sans dépendance à un
navigateur ou à un outil de capture d'écran, juste du texte et des
chiffres proprement mis en page.

⚠️ Les polices "core" de fpdf2 (Helvetica...) ne supportent que le
latin-1 : tout texte passé aux méthodes de rendu doit être assaini via
_safe_text() AVANT d'être envoyé à fpdf2 (tiret cadratin, guillemets
typographiques, emojis...) — sinon FPDFUnicodeEncodingException. On
évite volontairement de dépendre d'une police TTF Unicode embarquée
(ex: DejaVu) : son chemin varierait selon l'OS de l'utilisateur final
(Windows/Mac/Linux), fragile à livrer de façon portable.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, Optional

import pandas as pd
from fpdf import FPDF

ACCENT_RGB = (31, 78, 121)  # même bleu que la charte de l'app (#1F4E79)
GREY_RGB = (89, 89, 89)

_TEXT_REPLACEMENTS = {
    "—": "-", "–": "-", "‑": "-",
    "’": "'", "‘": "'", "“": '"', "”": '"',
    "…": "...", "→": "->", "↩": "<-",
}


def _safe_text(text: str) -> str:
    """Rend une chaîne compatible avec les polices core latin-1 de fpdf2 :
    remplace les caractères typographiques usuels par leur équivalent
    ASCII, puis retire silencieusement tout ce qui resterait hors
    latin-1 (emojis...) plutôt que de planter ou d'afficher des "?"."""
    text = str(text)
    for src, dst in _TEXT_REPLACEMENTS.items():
        text = text.replace(src, dst)
    return text.encode("latin-1", errors="ignore").decode("latin-1")


def _fmt(value: Optional[float], suffix: str = "", decimals: int = 1) -> str:
    if value is None:
        return "-"
    return f"{value:.{decimals}f}{suffix}"


class _SynthesePDF(FPDF):
    def header(self) -> None:
        pass  # en-tête géré manuellement dans build_synthese_pdf pour un contrôle fin de la mise en page

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(*GREY_RGB)
        self.cell(0, 10, _safe_text(f"Généré automatiquement - page {self.page_no()}"), align="C")


def _section_title(pdf: _SynthesePDF, title: str) -> None:
    pdf.set_font("Helvetica", "B", 13)
    pdf.set_text_color(*ACCENT_RGB)
    pdf.cell(0, 9, _safe_text(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_draw_color(*ACCENT_RGB)
    pdf.set_line_width(0.4)
    y = pdf.get_y()
    pdf.line(pdf.l_margin, y, pdf.w - pdf.r_margin, y)
    pdf.ln(3)


def _metric_row(pdf: _SynthesePDF, metrics: list) -> None:
    """Affiche une rangée de métriques façon 'cartes' (libellé + valeur), réparties sur toute la largeur."""
    n = len(metrics)
    if n == 0:
        return
    col_width = (pdf.w - pdf.l_margin - pdf.r_margin) / n
    start_x = pdf.get_x()
    start_y = pdf.get_y()

    for i, (label, _value) in enumerate(metrics):
        pdf.set_xy(start_x + i * col_width, start_y)
        pdf.set_font("Helvetica", "", 9)
        pdf.set_text_color(*GREY_RGB)
        pdf.multi_cell(col_width - 2, 5, _safe_text(label), align="L")

    max_label_height = pdf.get_y() - start_y
    for i, (_label, value) in enumerate(metrics):
        pdf.set_xy(start_x + i * col_width, start_y + max_label_height + 1)
        pdf.set_font("Helvetica", "B", 15)
        pdf.set_text_color(0, 0, 0)
        pdf.cell(col_width - 2, 8, _safe_text(str(value)), align="L")

    pdf.set_xy(start_x, start_y + max_label_height + 11)


def build_synthese_pdf(
    app_name: str,
    kpis: Dict[str, Any],
    dora: Dict[str, Any],
    sprint_kpis: Optional[Dict[str, Any]] = None,
    sprint_name: Optional[str] = None,
    filtre_resume: Optional[str] = None,
) -> bytes:
    """
    Construit un PDF d'une page reprenant les chiffres déjà calculés pour
    la synthèse (page Accueil) : Dashboard (Cycle Time, Lead Time,
    anomalies), DORA (4 indicateurs), Sprint le plus récent — prêt à
    partager en comité de pilotage sans capture d'écran.

    Ne recalcule rien : reçoit les valeurs déjà produites par
    build_kpi_summary/compute_kpi_deltas (Dashboard),
    delivery_days/lead_time_for_change/mttr/change_failure_rate
    (DORA) et compute_sprint_kpis (Sprint), pour rester cohérent avec ce
    qui est affiché à l'écran au moment de l'export.
    """
    pdf = _SynthesePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # --- En-tête ---
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*ACCENT_RGB)
    pdf.cell(0, 12, _safe_text(app_name), new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*GREY_RGB)
    pdf.cell(0, 6, "Synthèse", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(
        0, 6, _safe_text(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"),
        new_x="LMARGIN", new_y="NEXT",
    )
    if filtre_resume:
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 6, _safe_text(f"Filtres actifs : {filtre_resume}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    # --- Dashboard ---
    _section_title(pdf, "Indicateurs clés")
    _metric_row(
        pdf,
        [
            ("Cycle Time moyen", _fmt(kpis.get("cycle_time_moyen"), " j")),
            ("Lead Time moyen", _fmt(kpis.get("lead_time_moyen"), " j")),
            ("Anomalies ouvertes", str(kpis.get("anomalies_ouvertes", "-"))),
            ("Anomalies fermées", str(kpis.get("anomalies_fermees", "-"))),
        ],
    )
    pdf.ln(6)

    # --- DORA ---
    _section_title(pdf, "Indicateurs DORA (approchés depuis Jira)")
    _metric_row(
        pdf,
        [
            ("Jours de livraison (~ Deployment Frequency)", str(dora.get("jours_livraison", "-"))),
            ("Cycle Time moyen (~ Lead Time for Change)", _fmt(dora.get("cycle_time_moyen"), " j")),
            ("Résolution des anomalies (~ MTTR)", _fmt(dora.get("resolution_anomalies_moyenne"), " j")),
            ("Retours en développement (~ Change Failure Rate)", _fmt(dora.get("retours_dev_pct"), " %")),
        ],
    )
    pdf.ln(6)

    # --- Sprint ---
    if sprint_kpis and sprint_name:
        _section_title(pdf, f"Sprint : {sprint_name}")
        _metric_row(
            pdf,
            [
                ("SP engagés", str(sprint_kpis.get("sp_engage", "-"))),
                ("SP terminés", str(sprint_kpis.get("sp_termine", "-"))),
                ("SP non terminés", str(sprint_kpis.get("sp_non_termine", "-"))),
                ("Tickets non commencés", str(sprint_kpis.get("nb_non_commence", "-"))),
            ],
        )

    return bytes(pdf.output())


def _table(pdf: _SynthesePDF, headers: list, rows: list, widths: Optional[list] = None) -> None:
    """Petit tableau (en-tête coloré, lignes alternées) ; `widths` en fractions de la largeur utile."""
    usable = pdf.w - pdf.l_margin - pdf.r_margin
    widths = widths or [1 / len(headers)] * len(headers)
    col_w = [usable * w for w in widths]
    pdf.set_font("Helvetica", "B", 9)
    pdf.set_fill_color(*ACCENT_RGB)
    pdf.set_text_color(255, 255, 255)
    for h, w in zip(headers, col_w):
        pdf.cell(w, 7, _safe_text(h), border=0, fill=True)
    pdf.ln(7)
    pdf.set_font("Helvetica", "", 9)
    pdf.set_text_color(0, 0, 0)
    for i, row in enumerate(rows):
        pdf.set_fill_color(242, 245, 249) if i % 2 == 0 else pdf.set_fill_color(255, 255, 255)
        for value, w in zip(row, col_w):
            pdf.cell(w, 6, _safe_text(str(value))[:40], border=0, fill=True)
        pdf.ln(6)
    pdf.ln(3)


def _delta(current: Optional[float], previous: Optional[float], decimals: int = 0) -> str:
    if current is None or previous is None:
        return "-"
    d = current - previous
    return f"{d:+.{decimals}f}"


def build_monthly_report_pdf(app_name: str, report: Dict[str, Any], filtre_resume: Optional[str] = None) -> bytes:
    """
    PDF du rapport mensuel (voir services.monthly_report.compute_monthly_report) : anomalies créées /
    corrigées / backlog avec évolution vs mois précédent, délais de correction par priorité, objectifs,
    anomalies ouvertes en dépassement, sprints clôturés dans le mois. Texte et tableaux uniquement.
    """
    cur, prev = report["anomalies"], report["anomalies_precedent"]
    mois = report["mois"].strftime("%m/%Y")
    pdf = _SynthesePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(*ACCENT_RGB)
    pdf.cell(0, 12, _safe_text(app_name), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(*GREY_RGB)
    pdf.cell(0, 6, _safe_text(f"Rapport mensuel - {mois}"), new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, _safe_text(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"), new_x="LMARGIN", new_y="NEXT")
    if filtre_resume:
        pdf.set_font("Helvetica", "I", 9)
        pdf.cell(0, 6, _safe_text(f"Filtres actifs : {filtre_resume}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(4)

    _section_title(pdf, "Anomalies")
    d, dp = cur["delais"] or {}, prev["delais"] or {}
    _metric_row(pdf, [
        ("Créées", f"{cur['creees']} ({_delta(cur['creees'], prev['creees'])})"),
        ("Corrigées", f"{cur['corrigees']} ({_delta(cur['corrigees'], prev['corrigees'])})"),
        ("Backlog fin de mois", f"{cur['backlog_fin']} ({_delta(cur['backlog_fin'], prev['backlog_fin'])})"),
        ("Solde (créées - corrigées)", f"{cur['creees'] - cur['corrigees']:+d}"),
    ])
    _metric_row(pdf, [
        ("Délai de correction médian", _fmt(d.get("mediane"), " j")),
        ("Moyen", _fmt(d.get("moyenne"), " j")),
        ("P85", _fmt(d.get("p85"), " j")),
        ("Médian mois précédent", _fmt(dp.get("mediane"), " j")),
    ])
    pdf.set_font("Helvetica", "I", 8)
    pdf.set_text_color(*GREY_RGB)
    pdf.cell(0, 5, _safe_text("Entre parenthèses : évolution vs mois précédent. Délais : anomalies corrigées dans le mois, de « prête » à terminée."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    by_prio = cur["par_priorite"]
    if by_prio is not None and not by_prio.empty:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, "Délais par priorité (corrigées dans le mois)", new_x="LMARGIN", new_y="NEXT")
        _table(pdf, ["Priorité", "Anomalies", "Médiane (j)", "Moyenne (j)", "P85 (j)"],
               [[r["Priorité"], r["Nb anomalies"], r["Médiane (j)"], r["Moyenne (j)"], r["P85 (j)"]] for _, r in by_prio.iterrows()])

    obj = cur["objectifs"]
    if obj is not None and not obj.empty:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, "Objectifs de délai", new_x="LMARGIN", new_y="NEXT")
        _table(pdf, ["Priorité", "Objectif (j)", "Corrigées", "Dans les temps", "%"],
               [[r["Priorité"], r["Objectif (j)"], r["Corrigées"], r["Dans les temps"], r["Dans les temps (%)"]] for _, r in obj.iterrows()])
    over = report["ouvertes_en_depassement"]
    if report["objectifs_configures"] and over is not None:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, _safe_text(f"Anomalies ouvertes au-delà de leur objectif : {len(over)}"), new_x="LMARGIN", new_y="NEXT")
        if not over.empty:
            _table(pdf, ["Ticket", "Priorité", "Statut", "Âge (j)", "Dépassement (j)"],
                   [[r["Ticket"], r["Priorité"], r["Statut"], r["Âge (j)"], r["Dépassement (j)"]] for _, r in over.head(15).iterrows()],
                   [0.2, 0.2, 0.3, 0.12, 0.18])

    _section_title(pdf, "Sprints clôturés dans le mois")
    if report["sprints"]:
        _table(pdf, ["Sprint", "SP", "Tickets", "Jours-dev", "Pts/j-dev", "Objectif"],
               [[s["Sprint"], s["SP terminés"], s["Tickets terminés"], s["Jours-dev"] if pd.notna(s["Jours-dev"]) else "-",
                 s["Célérité (pts/j-dev)"] if pd.notna(s["Célérité (pts/j-dev)"]) else "-", s["Objectif atteint"]] for s in report["sprints"]],
               [0.3, 0.1, 0.12, 0.16, 0.16, 0.16])
    else:
        pdf.set_font("Helvetica", "I", 9); pdf.set_text_color(*GREY_RGB)
        pdf.cell(0, 6, "Aucun sprint clôturé dans ce mois.", new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def _paragraph(pdf: _SynthesePDF, title: str, text: str) -> None:
    if not (text or "").strip():
        return
    pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 6, _safe_text(title), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 9)
    pdf.multi_cell(0, 5, _safe_text(text.strip()), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)


def build_committee_pdf(app_name: str, committee: Dict[str, Any], notes: Dict[str, Any]) -> bytes:
    """
    PDF du comité mensuel (services/committee.py) : chiffres du mois vs mois précédent sur le périmètre
    choisi, délais par priorité, cas à expliquer avec leurs commentaires, sprints clôturés, faits
    marquants et actions saisis dans la page.
    """
    from services.committee import scope_label

    c = committee
    mois = c["mois"].strftime("%m/%Y")
    pdf = _SynthesePDF(orientation="P", unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 20); pdf.set_text_color(*ACCENT_RGB)
    pdf.cell(0, 12, _safe_text(app_name), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11); pdf.set_text_color(*GREY_RGB)
    pdf.cell(0, 6, _safe_text(f"Comité mensuel - {mois} (comparé à {c['mois_precedent'].strftime('%m/%Y')})"),
             new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 6, _safe_text(f"Généré le {datetime.now().strftime('%d/%m/%Y à %H:%M')}"), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "I", 9)
    pdf.multi_cell(0, 5, _safe_text(f"Périmètre des anomalies - {scope_label(c)}"), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    _paragraph(pdf, "Faits marquants", notes.get("faits_marquants", ""))

    _section_title(pdf, "Anomalies")
    a, ap = c["anomalies"], c["anomalies_precedent"]
    _metric_row(pdf, [
        ("Créées", f"{a['creees']} ({_delta(a['creees'], ap['creees'])})"),
        ("Corrigées", f"{a['corrigees']} ({_delta(a['corrigees'], ap['corrigees'])})"),
        ("Backlog fin de mois", f"{a['backlog_fin']} ({_delta(a['backlog_fin'], ap['backlog_fin'])})"),
        ("Solde", f"{a['creees'] - a['corrigees']:+d}"),
    ])
    _metric_row(pdf, [
        ("dont annulées", f"{a.get('annulees', 0)}" + (f" ({a['pct_annulees']:.0f} %)" if a.get("pct_annulees") is not None else "")),
        ("Créées et corrigées", f"{a.get('creees_et_corrigees', 0)} ({_delta(a.get('creees_et_corrigees', 0), ap.get('creees_et_corrigees', 0))})"),
        ("Corrigées, créées avant", f"{a.get('corrigees_creees_avant', 0)}"),
    ])
    d, dp = c["delais"] or {}, c["delais_precedent"] or {}
    _metric_row(pdf, [
        ("Délai médian", f"{_fmt(d.get('mediane'), ' j')} ({_delta(d.get('mediane'), dp.get('mediane'), 1)})"),
        ("Délai moyen", f"{_fmt(d.get('moyenne'), ' j')} ({_delta(d.get('moyenne'), dp.get('moyenne'), 1)})"),
        ("P85", _fmt(d.get("p85"), " j")),
        ("Anomalies mesurées", f"{d.get('nb', 0)} ({_delta(d.get('nb', 0), dp.get('nb', 0))})"),
    ])
    pdf.set_font("Helvetica", "I", 8); pdf.set_text_color(*GREY_RGB)
    pdf.cell(0, 5, _safe_text("Entre parenthèses : évolution vs mois précédent."), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(2)
    by_prio = c["par_priorite"]
    if by_prio is not None and not by_prio.empty:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, "Délais par priorité", new_x="LMARGIN", new_y="NEXT")
        _table(pdf, ["Priorité", "Anomalies", "Médiane (j)", "Moyenne (j)", "P85 (j)"],
               [[r["Priorité"], r["Nb anomalies"], r["Médiane (j)"], r["Moyenne (j)"], r["P85 (j)"]] for _, r in by_prio.iterrows()])

    atyp = c["atypiques"]
    if atyp is not None and not atyp.empty:
        _section_title(pdf, "Cas à expliquer")
        comments = notes.get("tickets") or {}
        _table(pdf, ["Ticket", "Priorité", "Délai (j)", "Commentaire"],
               [[r["Ticket"], r["Priorité"], r["Délai (j)"], comments.get(r["Ticket"], "")] for _, r in atyp.iterrows()],
               [0.16, 0.12, 0.12, 0.6])

    points = c.get("points_attention") or []
    if points:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, _safe_text("Points d'attention sur les délais du mois"), new_x="LMARGIN", new_y="NEXT")
        pdf.set_font("Helvetica", "", 9)
        for point in points:
            pdf.multi_cell(0, 5, _safe_text(f"- {point}"), new_x="LMARGIN", new_y="NEXT")

    _section_title(pdf, "Flux et livraisons")
    ct, ctp = c["cycle_time"], c["cycle_time_precedent"]
    lv, lvp = c["livraisons"], c["livraisons_precedent"]
    _metric_row(pdf, [
        ("Cycle Time médian", f"{_fmt(ct['mediane'], ' j')} ({_delta(ct['mediane'], ctp['mediane'], 1)})"),
        ("Tickets terminés", f"{ct['nb']} ({_delta(ct['nb'], ctp['nb'])})"),
        ("Jours de livraison", f"{lv['jours']} ({_delta(lv['jours'], lvp['jours'])})"),
        ("Tickets livrés", f"{lv['tickets']} ({_delta(lv['tickets'], lvp['tickets'])})"),
    ])

    late = c.get("relivrees_apres")
    if late is not None and not late.empty:
        pdf.set_font("Helvetica", "B", 10); pdf.set_text_color(0, 0, 0)
        pdf.cell(0, 6, _safe_text("Point d'attention : anomalies relivrées après le mois"), new_x="LMARGIN", new_y="NEXT")
        _table(pdf, ["Ticket", "Priorité", "Livraison dans le mois", "Dernière livraison"],
               [[r["Ticket"], r["Priorité"], pd.Timestamp(r["Livraison dans le mois"]).strftime("%d/%m/%Y %H:%M"),
                 pd.Timestamp(r["Dernière livraison"]).strftime("%d/%m/%Y %H:%M")] for _, r in late.iterrows()])

    vsm = c.get("vsm")
    if vsm is not None and not vsm.empty:
        _section_title(pdf, "Chaîne de valeur (tickets terminés dans le mois)")
        _table(pdf, ["Projet", "Type", "Nb", "Chaîne", "Trav.", "Att.", "Effic.", "Attente la plus longue",
                     "Retour arrière le plus fréquent"],
               [[r["Projet"], r.get("Type", ""), r["Tickets"], r["Chaîne (j)"], r["Travail (j)"], r["Attente (j)"],
                 "-" if pd.isna(r["Efficacité (%)"]) else f"{r['Efficacité (%)']:.0f} %", r["Attente la plus longue"],
                 r["Retour arrière le plus fréquent"]] for _, r in vsm.iterrows()],
               [0.07, 0.09, 0.06, 0.06, 0.06, 0.06, 0.06, 0.24, 0.30])
        pdf.set_font("Helvetica", "I", 8); pdf.set_text_color(*GREY_RGB)
        pdf.multi_cell(0, 4, _safe_text("Jours ; médianes par étape additionnées, étapes amont exclues. Étapes : "
                                        + " | ".join(f"{r['Projet']} {r.get('Type', '')} : {r['Étapes (médianes)']}"
                                                     for _, r in vsm.iterrows())),
                       new_x="LMARGIN", new_y="NEXT")
        _loops = [f"{r['Projet']} {r.get('Type', '')} : {r['Avec allers-retours (%)']:.0f} %"
                  for _, r in vsm.iterrows() if pd.notna(r.get("Avec allers-retours (%)"))]
        if _loops:
            pdf.multi_cell(0, 4, _safe_text("Tickets avec au moins un aller-retour (retour dans un statut déjà "
                                            "visité) : " + " | ".join(_loops)), new_x="LMARGIN", new_y="NEXT")
        _over = [f"{r['Projet']} {r.get('Type', '')} : {r['Étapes au-delà du seuil']}" for _, r in vsm.iterrows()
                 if r.get("Étapes au-delà du seuil") not in (None, "—")]
        if _over:
            pdf.set_font("Helvetica", "B", 8); pdf.set_text_color(211, 84, 0)
            pdf.multi_cell(0, 4, _safe_text("Au-delà du seuil d'alerte : " + " | ".join(_over)),
                           new_x="LMARGIN", new_y="NEXT")
            pdf.set_text_color(0, 0, 0)
        pdf.ln(2)

    _section_title(pdf, "Sprints clôturés dans le mois")
    if c["sprints"]:
        _table(pdf, ["Sprint", "SP", "Tickets", "Jours-dev", "Pts/j-dev", "Objectif"],
               [[s["Sprint"], s["SP terminés"], s["Tickets terminés"], s["Jours-dev"] if pd.notna(s["Jours-dev"]) else "-",
                 s["Célérité (pts/j-dev)"] if pd.notna(s["Célérité (pts/j-dev)"]) else "-", s["Objectif atteint"]]
                for s in c["sprints"]],
               [0.3, 0.1, 0.12, 0.16, 0.16, 0.16])
    else:
        pdf.set_font("Helvetica", "I", 9); pdf.set_text_color(*GREY_RGB)
        pdf.cell(0, 6, "Aucun sprint clôturé dans ce mois.", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    _paragraph(pdf, "Actions et décisions", notes.get("actions", ""))
    return bytes(pdf.output())
