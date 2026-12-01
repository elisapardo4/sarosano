"""
Percorso regolatorio condiviso tra Area Azienda ("Primo Invio") e Area Cittadino.
Dati interamente sintetici riferiti al medicinale fittizio Alfa-1.
"""

import streamlit as st
from typing import Dict, List


TAPPE_PERCORSO: List[Dict[str, str]] = [
    {
        "indice": "0",
        "titolo": "Approvato in Europa",
        "descrizione": "Parere positivo dell'Agenzia Europea per i Medicinali (EMA) e autorizzazione europea.",
    },
    {
        "indice": "1",
        "titolo": "Domanda ad AIFA in preparazione",
        "descrizione": "L'azienda titolare sta completando la documentazione prima del deposito sul portale e-Dossier AIFA.",
    },
    {
        "indice": "2",
        "titolo": "Domanda completa, in valutazione da AIFA",
        "descrizione": "Il dossier completo è stato depositato ed è in fase di valutazione presso l'Agenzia Italiana del Farmaco (AIFA).",
    },
    {
        "indice": "3",
        "titolo": "Rimborsabile dal SSN",
        "descrizione": "Conclusa la valutazione AIFA, il medicinale entra nella rimborsabilità del Servizio Sanitario Nazionale (SSN).",
    },
    {
        "indice": "4",
        "titolo": "Disponibile nella tua Regione",
        "descrizione": "Recepimento nei prontuari e nelle reti assistenziali regionali.",
    },
]


def init_stato() -> None:
    """Inizializza lo stato condiviso del percorso di Alfa-1 alla tappa 1."""
    if "alfa1_tappa_corrente" not in st.session_state:
        st.session_state["alfa1_tappa_corrente"] = 1
    if "alfa1_inviato_sim" not in st.session_state:
        st.session_state["alfa1_inviato_sim"] = False


def tappa_corrente() -> int:
    """Restituisce l'indice numerico (0-4) della tappa attuale di Alfa-1."""
    init_stato()
    return int(st.session_state["alfa1_tappa_corrente"])


def avanza_tappa(da: int, a: int) -> bool:
    """
    Avanza la tappa condivisa di Alfa-1 da `da` ad `a` se la tappa corrente corrisponde a `da`.
    Restituisce True se l'avanzamento è avvenuto.
    """
    init_stato()
    corrente = tappa_corrente()
    if corrente == da and 0 <= a < len(TAPPE_PERCORSO):
        st.session_state["alfa1_tappa_corrente"] = a
        if a >= 2:
            st.session_state["alfa1_inviato_sim"] = True
        return True
    return False


def reset_percorso() -> None:
    """Riporta il percorso alla tappa iniziale 1 per ripetere la simulazione."""
    st.session_state["alfa1_tappa_corrente"] = 1
    st.session_state["alfa1_inviato_sim"] = False