"""
services/df_fingerprint.py
==========================
Empreinte d'un tableau de tickets pour les fonctions en cache (@st.cache_data). Sans elle, Streamlit
n'arrive pas à « hacher » le tableau (colonnes de listes : _transitions, _sprint_timeline), le sérialise
ENTIÈREMENT à chaque appel (~17 ms pour 3 000 tickets) et écrit un avertissement dans le terminal.

L'empreinte porte sur les valeurs de toutes les colonnes simples, l'index, les noms et la forme du
tableau (~8 ms) : deux tableaux qui diffèrent par une seule valeur ont des empreintes différentes. Les
colonnes de listes sont dérivées de l'historique, comme les dates et durées qui, elles, sont hachées.
Repli sur la sérialisation complète si une colonne n'est pas hachable.
"""

from __future__ import annotations

import hashlib
import pickle

import pandas as pd

LIST_COLUMNS = ("_transitions", "_sprint_timeline", "_priority_changes", "_environment_changes")


def fingerprint(df: pd.DataFrame) -> str:
    try:
        simple = df.drop(columns=[c for c in LIST_COLUMNS if c in df.columns])
        hashed = pd.util.hash_pandas_object(simple, index=True).values
        digest = hashlib.sha1(hashed.tobytes())
    except (TypeError, ValueError):   # valeur non hachable (liste, dictionnaire) : sérialisation complète
        digest = hashlib.sha1(pickle.dumps(df))
    digest.update(repr((df.shape, tuple(map(str, df.columns)), tuple(map(str, df.dtypes)))).encode())
    return digest.hexdigest()


# À passer aux décorateurs : @st.cache_data(hash_funcs=HASH_FUNCS)
HASH_FUNCS = {pd.DataFrame: fingerprint}
