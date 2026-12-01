"""
Pratica di esempio interamente fittizia: Azienda Alfa S.p.A. — medicinale Alfa-1.
Tutte le voci risultano soddisfatte tranne 3 anomalie documentali specifiche (A1, E2, G1).
Nessun marchio reale, nessun prezzo, nessuna valutazione clinica.
"""

from typing import Dict, Any


PRATICA_ALFA1: Dict[str, Any] = {
    "richiedente": "Azienda Alfa S.p.A. (soggetto fittizio)",
    "medicinale": "Alfa-1 (medicinale fittizio)",
    "area_terapeutica": "Area oncologica (scenario sintetico)",
    "stato_europeo": "Parere europeo positivo (EMA)",
    "tipologia_negoziale": "Nuovo principio attivo",
    "stato_jca": "Non applicabile",
    "richiesta_innovativita": "Sì",
    "note_anomalie": {
        "A1": "Manca il documento attestante la titolarità dell'Autorizzazione all'Immissione in Commercio (AIC).",
        "E2": "Il modello di impatto sul Servizio Sanitario Nazionale (SSN) è allegato solo in PDF: manca il file in formato modificabile.",
        "G1": "Due riferimenti bibliografici risultano incompleti (mancano anno di pubblicazione e identificativo della fonte).",
    },
}


def stato_voci_alfa1(ids_voci: list[str]) -> Dict[str, str]:
    """
    Restituisce lo stato di ciascuna voce per la pratica demo Alfa-1:
    - 'mancante' per A1
    - 'da_completare' per E2 e G1
    - 'completa' per tutte le altre voci attive.
    """
    stati: Dict[str, str] = {}
    for vid in ids_voci:
        if vid == "A1":
            stati[vid] = "mancante"
        elif vid in ("E2", "G1"):
            stati[vid] = "da_completare"
        else:
            stati[vid] = "completa"
    return stati