"""
Struttura delle sezioni A-G del dossier per AIFA ("Primo Invio").
Tutti i requisiti normativi non verificati sono contrassegnati con [DA VERIFICARE].
Nessun marchio reale, nessun dato economico, nessun consiglio clinico.
"""

from typing import Dict, List, Any


GLOSSARIO_SIGLE: Dict[str, str] = {
    "AIFA": "Agenzia Italiana del Farmaco",
    "SSN": "Servizio Sanitario Nazionale",
    "EMA": "Agenzia Europea per i Medicinali",
    "AIC": "Autorizzazione all'Immissione in Commercio",
    "HTA": "Health Technology Assessment (valutazione delle tecnologie sanitarie)",
    "JCA": "Joint Clinical Assessment (valutazione clinica congiunta europea)",
    "CSE": "Commissione Scientifica ed Economica del farmaco di AIFA",
}


SEZIONI_BASE: List[Dict[str, Any]] = [
    {
        "codice": "A",
        "titolo": "Richiedente e medicinale",
        "spiegazione": (
            "Identifica il soggetto che presenta la domanda (titolare dell'Autorizzazione "
            "all'Immissione in Commercio - AIC o delegato con titolo) e la tipologia negoziale."
        ),
        "voci": [
            {
                "id": "A1",
                "testo": "Documento attestante la titolarità AIC o il titolo formale a presentare la domanda",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. A [DA VERIFICARE]",
                "come_correggere": "Allegare l'attestazione aggiornata di titolarità AIC o la delega formale al deposito.",
            },
            {
                "id": "A2",
                "testo": "Indicazione della tipologia negoziale e dei dati identificativi del medicinale",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. A [DA VERIFICARE]",
                "come_correggere": "Verificare la coerenza dei dati identificativi con il parere dell'Agenzia Europea per i Medicinali (EMA).",
            },
        ],
    },
    {
        "codice": "B",
        "titolo": "Patologia e bisogno terapeutico",
        "spiegazione": (
            "Descrive la patologia di destinazione, la popolazione interessata e le alternative "
            "terapeutiche già disponibili nel Servizio Sanitario Nazionale (SSN)."
        ),
        "voci": [
            {
                "id": "B1",
                "testo": "Descrizione della patologia e del bisogno terapeutico non soddisfatto",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. B [DA VERIFICARE]",
                "come_correggere": "Completare la descrizione epidemiologica e clinica con fonti ufficiali.",
            },
            {
                "id": "B2",
                "testo": "Ricognizione delle alternative terapeutiche disponibili nel SSN",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. B [DA VERIFICARE]",
                "come_correggere": "Elencare le opzioni terapeutiche già utilizzate nella pratica clinica nazionale.",
            },
        ],
    },
    {
        "codice": "C",
        "titolo": "Evidenze cliniche",
        "spiegazione": (
            "Raccoglie gli studi clinici a supporto e lo stato della valutazione clinica congiunta "
            "europea (Joint Clinical Assessment - JCA)."
        ),
        "voci": [
            {
                "id": "C1",
                "testo": "Elenco strutturato degli studi clinici principali e di supporto",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. C [DA VERIFICARE]",
                "come_correggere": "Riportare codice identificativo, disegno e popolazione di ogni studio.",
            },
            {
                "id": "C2",
                "testo": "Dichiarazione dello stato della valutazione clinica congiunta europea (JCA)",
                "riferimento": "Regolamento UE HTA / Linee guida AIFA 2026 [DA VERIFICARE]",
                "come_correggere": "Indicare esplicitamente se la JCA è non applicabile, in corso o adottata.",
            },
        ],
    },
    {
        "codice": "D",
        "titolo": "Proposta economica",
        "spiegazione": (
            "Verifica esclusivamente la presenza formale della sezione nel dossier "
            "(nessuna cifra economica viene inserita o trattata)."
        ),
        "voci": [
            {
                "id": "D1",
                "testo": "Presenza formale del modulo di proposta negoziale (solo verifica presenza, nessuna cifra)",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. D [DA VERIFICARE]",
                "come_correggere": "Assicurarsi che il file della sezione D sia presente nel pacchetto documentale.",
            },
        ],
    },
    {
        "codice": "E",
        "titolo": "Impatto sul SSN",
        "spiegazione": (
            "Verifica la presenza della stima di impatto sul Servizio Sanitario Nazionale (SSN), "
            "dell'orizzonte temporale e del modello di calcolo anche in formato modificabile, non solo PDF."
        ),
        "voci": [
            {
                "id": "E1",
                "testo": "Relazione di analisi di impatto sul SSN con indicazione chiara dell'orizzonte temporale",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. E [DA VERIFICARE]",
                "come_correggere": "Esplicitare l'orizzonte temporale pluriennale richiesto dalle linee guida.",
            },
            {
                "id": "E2",
                "testo": "Modello di calcolo allegato anche in formato modificabile (foglio di calcolo), non solo PDF",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. E [DA VERIFICARE]",
                "come_correggere": "Caricare il file del modello in formato foglio elettronico modificabile accanto al PDF.",
            },
        ],
    },
    {
        "codice": "F",
        "titolo": "Brevetti ed esclusive",
        "spiegazione": (
            "Attesta la presenza delle informazioni sullo stato brevettuale e sulle esclusive "
            "regolatorie applicabili al medicinale."
        ),
        "voci": [
            {
                "id": "F1",
                "testo": "Presenza della scheda informativa su brevetti ed esclusive regolatorie",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. F [DA VERIFICARE]",
                "come_correggere": "Compilare la scheda riepilogativa su brevetti ed esclusive.",
            },
        ],
    },
    {
        "codice": "G",
        "titolo": "Bibliografia",
        "spiegazione": (
            "Verifica che tutti i riferimenti bibliografici citati siano completi e consultabili "
            "dalla Commissione Scientifica ed Economica (CSE)."
        ),
        "voci": [
            {
                "id": "G1",
                "testo": "Riferimenti bibliografici completi (autori, anno, titolo, fonte, identificativo) e coerenti",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. G [DA VERIFICARE]",
                "come_correggere": "Integrare i metadati mancanti nei riferimenti bibliografici incompleti.",
            },
            {
                "id": "G2",
                "testo": "Copie consultabili delle pubblicazioni scientifiche principali allegate",
                "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. G [DA VERIFICARE]",
                "come_correggere": "Allegare i documenti completi delle fonti citate nel dossier.",
            },
        ],
    },
]


def genera_checklist_dinamica(
    tipologia_negoziale: str,
    stato_jca: str,
    richiesta_innovativita: bool,
) -> List[Dict[str, Any]]:
    """Restituisce le sezioni A-G con le voci adattate alle condizioni della pratica."""
    sezioni = []
    for sez in SEZIONI_BASE:
        nuova_sez = {
            "codice": sez["codice"],
            "titolo": sez["titolo"],
            "spiegazione": sez["spiegazione"],
            "voci": [dict(v) for v in sez["voci"]],
        }

        if nuova_sez["codice"] == "A" and tipologia_negoziale == "Estensione di indicazione":
            nuova_sez["voci"].append(
                {
                    "id": "A3",
                    "testo": "Riferimento all'AIC originaria e alla variazione per estensione di indicazione",
                    "riferimento": "Determinazione AIFA DTS n. 88/2025 - Sez. A [DA VERIFICARE]",
                    "come_correggere": "Inserire gli estremi dell'AIC esistente e dell'estensione autorizzata.",
                }
            )

        if nuova_sez["codice"] == "C":
            if stato_jca == "Adottata":
                nuova_sez["voci"].append(
                    {
                        "id": "C3",
                        "testo": "Riferimento al rapporto finale di valutazione clinica congiunta europea (JCA) adottato",
                        "riferimento": "Regolamento UE HTA / Linee guida AIFA 2026 [DA VERIFICARE]",
                        "come_correggere": "Indicare codice e riferimento ufficiale del rapporto JCA adottato.",
                    }
                )
            elif stato_jca == "In corso":
                nuova_sez["voci"].append(
                    {
                        "id": "C3",
                        "testo": "Indicazione dello stato di avanzamento della valutazione JCA in corso",
                        "riferimento": "Regolamento UE HTA / Linee guida AIFA 2026 [DA VERIFICARE]",
                        "come_correggere": "Riportare lo stato aggiornato della procedura JCA europea.",
                    }
                )

            if richiesta_innovativita:
                nuova_sez["voci"].append(
                    {
                        "id": "C4",
                        "testo": "Relazione dedicata alla richiesta del requisito di innovatività",
                        "riferimento": "Criteri AIFA innovatività / Linee guida 2026 [DA VERIFICARE]",
                        "come_correggere": "Allegare il modulo dedicato alla valutazione dei criteri di innovatività.",
                    }
                )

        sezioni.append(nuova_sez)

    return sezioni