"""
vues/04_Previsions.py
========================
Prévisions Monte Carlo (Kanban/Lean) : combien de tickets probablement
terminés d'ici une date, ou combien de temps pour terminer N tickets
restants — basé sur le débit historique réel, sans estimation manuelle.
"""

from __future__ import annotations

import datetime as dt

import plotly.express as px
import streamlit as st

from services.filters import render_filters
from services.forecast import (
    get_daily_throughput_history,
    monte_carlo_how_long,
    monte_carlo_how_many,
)
from services.metrics import load_workflow_config

st.title("🔮 Prévisions Monte Carlo")
st.caption(
    "Simule des milliers de scénarios à partir du débit historique réel (pas d'estimation "
    "manuelle) pour répondre à deux questions concrètes de planification."
)

if st.session_state.get("tickets_df") is None:
    st.warning("Aucune donnée chargée. Retournez à la page d'accueil pour charger les tickets Jira.")
    st.stop()

df = st.session_state["tickets_df"]
config = load_workflow_config()

filtered_df = render_filters(df)
if filtered_df.empty:
    st.info("Aucun ticket ne correspond aux filtres sélectionnés.")
    st.stop()

# =======================================================================
# Historique de débit utilisé pour les simulations
# =======================================================================
st.subheader("Historique de débit utilisé")

lookback_days = st.slider(
    "Fenêtre d'historique (jours)",
    min_value=14,
    max_value=180,
    value=90,
    step=7,
    help="Ne conserver qu'une fenêtre récente évite qu'un débit ancien et non représentatif "
    "(équipe différente, méthode différente) ne fausse la prévision.",
)

throughput_history = get_daily_throughput_history(filtered_df, config, lookback_days=lookback_days)

if not throughput_history or sum(throughput_history) == 0:
    st.warning(
        "Aucun débit historique exploitable sur cette période (aucun ticket terminé détecté). "
        "Les prévisions ne peuvent pas être calculées."
    )
    st.stop()

debit_moyen = sum(throughput_history) / len(throughput_history)
c1, c2 = st.columns(2)
c1.metric("Débit moyen", f"{debit_moyen:.2f} tickets/jour")
c2.metric("Tickets terminés sur la période", int(sum(throughput_history)))

fig = px.bar(
    x=list(range(len(throughput_history))),
    y=throughput_history,
    labels={"x": "Jours (du plus ancien au plus récent)", "y": "Tickets terminés"},
    title=f"Débit journalier sur les {lookback_days} derniers jours",
)
st.plotly_chart(fig, width="stretch", key="throughput_history_chart")

st.divider()

# =======================================================================
# Prévision "Combien de tickets ?"
# =======================================================================
st.subheader("📅 Combien de tickets d'ici une date ?")

target_date = st.date_input(
    "Date cible",
    value=dt.date.today() + dt.timedelta(days=14),
    min_value=dt.date.today() + dt.timedelta(days=1),
)
num_periods = (target_date - dt.date.today()).days

if st.button("Lancer la simulation", key="run_how_many"):
    result = monte_carlo_how_many(throughput_history, num_periods=num_periods, num_simulations=10000, seed=42)

    if result["p50"] is None:
        st.error("Simulation impossible avec ces données.")
    else:
        st.caption(
            f"Sur les {num_periods} prochain(s) jour(s) (d'ici le {target_date.strftime('%d/%m/%Y')}) :"
        )
        c1, c2, c3 = st.columns(3)
        c1.metric("50% de chances d'au moins", f"{result['p50']:.0f} tickets")
        c2.metric("85% de chances d'au moins", f"{result['p85']:.0f} tickets")
        c3.metric("95% de chances d'au moins", f"{result['p95']:.0f} tickets")

        fig = px.histogram(
            x=result["distribution"],
            nbins=30,
            title="Distribution simulée du nombre de tickets terminés",
            labels={"x": "Nombre de tickets terminés"},
        )
        fig.add_vline(x=result["p50"], line_dash="dash", line_color="#2ca02c", annotation_text="P50")
        fig.add_vline(x=result["p85"], line_dash="dash", line_color="#ff7f0e", annotation_text="P85")
        fig.add_vline(x=result["p95"], line_dash="dash", line_color="#d62728", annotation_text="P95")
        st.plotly_chart(fig, width="stretch", key="how_many_histogram")

st.divider()

# =======================================================================
# Prévision "Combien de temps ?"
# =======================================================================
st.subheader("⏱️ Combien de temps pour terminer N tickets ?")

num_items = st.number_input(
    "Nombre de tickets restants à terminer", min_value=1, max_value=10000, value=20, step=1
)

if st.button("Lancer la simulation", key="run_how_long"):
    result = monte_carlo_how_long(throughput_history, num_items=int(num_items), num_simulations=10000, seed=42)

    if result["p50"] is None:
        st.error("Simulation impossible avec ces données.")
    else:
        st.caption(f"Pour terminer {int(num_items)} tickets :")
        if result.get("part_plafonnee"):
            st.warning(
                f"{result['part_plafonnee']:.0%} des simulations n'atteignent pas l'objectif en "
                f"{result['max_periods']} jours (débit récent trop faible) : les délais ci-dessous sont des "
                "MINIMUMS, le délai réel peut être bien plus long."
            )
        c1, c2, c3 = st.columns(3)
        for col, p in zip([c1, c2, c3], [50, 85, 95]):
            val = result[f"p{p}"]
            eta = dt.date.today() + dt.timedelta(days=val)
            col.metric(f"{p}% de chances en", f"{val:.0f} jours", help=f"Soit vers le {eta.strftime('%d/%m/%Y')}")

        fig = px.histogram(
            x=result["distribution"],
            nbins=30,
            title="Distribution simulée du délai nécessaire (jours)",
            labels={"x": "Jours nécessaires"},
        )
        fig.add_vline(x=result["p50"], line_dash="dash", line_color="#2ca02c", annotation_text="P50")
        fig.add_vline(x=result["p85"], line_dash="dash", line_color="#ff7f0e", annotation_text="P85")
        fig.add_vline(x=result["p95"], line_dash="dash", line_color="#d62728", annotation_text="P95")
        st.plotly_chart(fig, width="stretch", key="how_long_histogram")

with st.expander("ℹ️ Comment lire ces prévisions ?"):
    st.markdown(
        """
        Ces prévisions utilisent la méthode **Monte Carlo** : plutôt que d'estimer
        manuellement, on tire au hasard (avec remise) des milliers de fois dans le débit
        historique réel de l'équipe, pour simuler des milliers de scénarios futurs plausibles.

        - **"Combien de tickets ?"** : une confiance de 85% signifie "on a 85% de chances
          d'en terminer **au moins** ce nombre" — plus la confiance demandée est haute, plus
          le nombre garanti est bas (logique : on prend moins de risque).
        - **"Combien de temps ?"** : une confiance de 85% signifie "on a 85% de chances de
          terminer **en ce délai ou moins**" — plus la confiance demandée est haute, plus le
          délai garanti est long.

        La fiabilité dépend de la stabilité du débit historique : un débit très irrégulier
        (pics et creux importants) donnera des prévisions avec un grand écart entre P50 et
        P95, ce qui est normal et reflète une réelle incertitude plutôt qu'un défaut de calcul.
        """
    )
