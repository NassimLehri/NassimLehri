"""
ui/admin_connexion.py
=====================
Administration — Onglet « Connexion & performance » : test de connexion, diagnostic de performance, purge du cache.
Déplacé tel quel depuis vues/10_Administration.py (allègement du fichier, aucun changement d'affichage).
"""

from __future__ import annotations

import streamlit as st

from services.cache import purge_cache
from services.jira_client import JiraAPIError, JiraClient, JiraConfig, JiraConfigError


def render_connexion_tab() -> None:
    # ---------------------------------------------------------------------
    # Test de connexion
    # ---------------------------------------------------------------------
    st.subheader("🔌 Test de connexion Jira")
    if st.button("Tester la connexion"):
        try:
            config = JiraConfig.from_env()
            client = JiraClient(config)
            info = client.test_connection()
            st.success(f"✅ Connexion réussie — authentifié en tant que **{info.get('displayName', info.get('name', 'utilisateur inconnu'))}**")
            st.json(info)
        except JiraConfigError as exc:
            st.error(f"❌ Configuration incomplète : {exc}")
        except JiraAPIError as exc:
            st.error(f"❌ Échec de connexion : {exc}")
        except Exception as exc:
            st.error(f"❌ Erreur inattendue : {exc}")

    st.divider()

    # ---------------------------------------------------------------------
    # Diagnostic performance / timeout
    # ---------------------------------------------------------------------
    st.subheader("🩺 Diagnostic de performance")
    st.caption(
        "En cas de timeout lors du chargement des tickets, ce diagnostic permet de "
        "distinguer un problème de connectivité pur d'un volume de données trop important."
    )

    diag_col1, diag_col2 = st.columns(2)

    with diag_col1:
        if st.button("Tester une requête légère (1 ticket, sans changelog)"):
            import time

            try:
                config = JiraConfig.from_env()
                client = JiraClient(config)
                t0 = time.time()
                jql = config.build_jql()
                if config.email:
                    # Jira Cloud : nouvel endpoint (l'ancien /rest/api/3/search a
                    # été supprimé par Atlassian, HTTP 410).
                    url = f"{config.url}{JiraClient.SEARCH_PATH_JQL}"
                    body = {"jql": jql, "maxResults": 1, "fields": ["summary"]}
                    response = client.session.post(url, json=body, timeout=config.timeout)
                else:
                    # Jira Server / Data Center : endpoint historique, inchangé.
                    url = f"{config.url}{JiraClient.SEARCH_PATH_LEGACY}"
                    params = {"jql": jql, "startAt": 0, "maxResults": 1, "fields": "summary"}
                    response = client.session.get(url, params=params, timeout=config.timeout)
                elapsed = time.time() - t0
                if response.status_code == 200:
                    st.success(f"✅ Réponse reçue en {elapsed:.1f}s (statut {response.status_code}).")
                else:
                    st.error(f"❌ Statut {response.status_code} après {elapsed:.1f}s : {response.text[:200]}")
            except Exception as exc:
                st.error(f"❌ Échec : {exc}")

    with diag_col2:
        if st.button("Tester avec changelog (5 tickets)"):
            import time

            try:
                config = JiraConfig.from_env()
                client = JiraClient(config)
                t0 = time.time()
                test_issues = client.fetch_issues(max_results=5, page_size=5)
                elapsed = time.time() - t0
                st.success(f"✅ {len(test_issues)} ticket(s) avec changelog récupéré(s) en {elapsed:.1f}s.")
            except JiraAPIError as exc:
                st.error(f"❌ {exc}")
            except Exception as exc:
                st.error(f"❌ Échec inattendu : {exc}")

    st.markdown(
        """
        **Comment interpréter :**
        - Le 1er test échoue déjà → problème de connectivité réseau pur (VPN, proxy, pare-feu,
          DNS). Le fait d'augmenter `JIRA_TIMEOUT` n'y changera rien : il faut vérifier
          l'accès réseau au serveur Jira (JIRA_URL du fichier .env : ping, proxy d'entreprise, VPN actif).
        - Le 1er test réussit mais le 2e (changelog) est très lent ou échoue → le volume
          d'historique par ticket est important. Augmentez `JIRA_TIMEOUT` (ex: 120 ou 180)
          et/ou réduisez le "Nombre max de tickets" sur la page d'accueil pour charger par
          lots plus petits.
        """
    )

    st.divider()

    # ---------------------------------------------------------------------
    # Purge du cache
    # ---------------------------------------------------------------------
    st.subheader("🧹 Purge du cache")
    st.caption("Vide le cache des appels Jira (mémoire Streamlit et fichiers disque dans cache/).")
    if st.button("Purger le cache", type="secondary"):
        purge_cache()
        st.session_state["issues"] = None
        st.session_state["tickets_df"] = None
        st.success("✅ Cache purgé. Retournez à la page d'accueil pour recharger les données.")
