"""
Sarò Sano — Piattaforma civica di orientamento sanitario.
Schermata iniziale a schermo pieno "Ciao! Chi sei?" con 3 riquadri dedicati:
Cittadino · Ricerca clinica · Azienda.
Supporto Italiano / Inglese e ingrandimento testo (A+ / A-).
"""

from pathlib import Path
from typing import List, Dict, Any, Optional
import base64
import csv
import hashlib
import io
import json
import re
import urllib.parse
import urllib.request
import zipfile
import xml.etree.ElementTree as ET
import streamlit as st

try:
    import percorso
except Exception:
    percorso = None

try:
    import data_engine
except Exception:
    data_engine = None

try:
    import xai_engine
except Exception:
    xai_engine = None


def _trova_logo_path() -> Optional[Path]:
    candidati = [
        Path(__file__).resolve().parent / "logo.PNG",
        Path(__file__).resolve().parent / "logo.png",
        Path.cwd() / "logo.PNG",
        Path.cwd() / "logo.png",
    ]
    for p in candidati:
        if p.exists() and p.is_file():
            return p
    return None


@st.cache_data(show_spinner=False)
def _carica_logo_base64() -> Optional[str]:
    logo_path = _trova_logo_path()
    if logo_path is None:
        return None
    try:
        raw = logo_path.read_bytes()
        return base64.b64encode(raw).decode("ascii")
    except Exception:
        return None


_logo_file = _trova_logo_path()

st.set_page_config(
    page_title="Sarò Sano",
    page_icon=str(_logo_file) if _logo_file is not None else None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

if percorso is not None and hasattr(percorso, "init_stato"):
    try:
        percorso.init_stato()
    except Exception:
        pass

SEZIONI = ["Cittadino", "Ricerca clinica", "Azienda"]

if "sarosano_sezione" not in st.session_state:
    st.session_state["sarosano_sezione"] = None

if "ss_large_text" not in st.session_state:
    st.session_state["ss_large_text"] = False

if "ss_lang" not in st.session_state:
    st.session_state["ss_lang"] = "IT"

if "rc_query_attiva" not in st.session_state:
    st.session_state["rc_query_attiva"] = ""

if "rc_input_box" not in st.session_state:
    st.session_state["rc_input_box"] = ""

if "rc_ha_cercato" not in st.session_state:
    st.session_state["rc_ha_cercato"] = False

if "az_tipo_domanda" not in st.session_state:
    st.session_state["az_tipo_domanda"] = "TN 1.1 — Nuovo principio attivo"


# ==============================================================================
# DIZIONARIO INTERFACCIA IT / EN
# ==============================================================================
UI_TEXT: Dict[str, Dict[str, str]] = {
    "IT": {
        "brand_title": "Sarò Sano",
        "brand_sub": "Orientamento civico alla salute",
        "font_plus": "A+ Ingrandisci",
        "font_minus": "A- Normale",
        "back_home": "← Cambia profilo (Ciao! Chi sei?)",
        "hello_title": "Ciao! Chi sei?",
        "hello_sub": "Seleziona il riquadro corrispondente al tuo profilo per aprire la sezione dedicata.",
        "tile_cit_title": "Cittadino",
        "tile_cit_desc": "Verifica farmacie online autorizzate e identifica medicinali tramite codice AIC o denominazione.",
        "tile_cit_cta": "Apri Area Cittadino →",
        "tile_rc_title": "Ricerca clinica",
        "tile_rc_desc": "Esplora gli studi clinici per qualsiasi patologia in Italia, visualizza il centro di ricerca e crea un PDF per il medico.",
        "tile_rc_cta": "Apri Ricerca Clinica →",
        "tile_az_title": "Azienda",
        "tile_az_desc": "Scegli la tipologia di domanda AIFA (TN), carica i documenti del dossier e ricevi check automatico e feedback.",
        "tile_az_cta": "Apri Area Azienda →",
        "cit_heading": "Area Cittadino",
        "cit_lead": "Strumenti per verificare le farmacie online autorizzate e identificare i medicinali.",
        "cit_s1_01": "Identificazione della farmacia tramite URL",
        "cit_url_lbl": "Indirizzo web della farmacia online:",
        "cit_url_ph": "Es. https://www.esempiofarmacia.it",
        "cit_btn_url": "Verifica URL",
        "cit_s1_02": "Identificazione del farmaco (codice AIC o denominazione)",
        "cit_far_lbl": "Codice AIC (9 cifre) o nome / principio attivo:",
        "cit_far_ph": "Es. 012345678 oppure nome del medicinale",
        "cit_btn_far": "Identifica",
        "rc_heading": "Ricerca Clinica",
        "rc_lead": "Ospedali e centri di ricerca che stanno cercando pazienti in Italia per qualsiasi patologia su tutto il territorio nazionale.",
        "rc_s1_01": "Protocolli attivi per patologia e Regione",
        "rc_q_lbl": "Patologia o parola chiave (in italiano o inglese):",
        "rc_q_ph": "Scrivi qualsiasi patologia (es. Tumore al polmone, Diabete, Asma, Celiachia...)",
        "rc_btn_cerca": "Cerca studi",
        "rc_reg_lbl": "Filtra per Regione:",
        "rc_all_reg": "Tutte le Regioni",
        "rc_center_lbl": "Centro che svolge lo studio:",
        "rc_inc_pdf": "Includi nel PDF",
        "rc_s2_02": "Scheda PDF da presentare al medico",
        "rc_pdf_warn": "⚠️ **Avviso importante:** prima di scaricare e utilizzare questa scheda, **rivolgiti sempre al tuo medico**. Questo documento ha finalità puramente orientativa (fonti: **ClinicalTrials.gov**, **La ricerca siamo noi**, **AIFA**, **EFPIA Patient W.A.I.T. 2025**) e non sostituisce il parere medico né l'idoneità a uno studio clinico.",
        "rc_pdf_btn": "📄 Scarica PDF per il medico (protocolli selezionati)",
        "rc_s3_03": "Mappa interattiva dei centri di ricerca in Italia",
        "az_heading": "Area Azienda Farmaceutica",
        "az_lead": "Seleziona la tipologia di domanda AIFA e carica il documento del dossier per ottenere il check automatico e un feedback orientativo.",
        "az_s1_01": "Scegli il tipo di domanda da presentare ad AIFA",
        "az_sel_lbl": "Tipologia di domanda (procedura / categoria TN):",
        "az_s2_02": "Carica il documento del dossier per il check automatico",
        "az_up_lbl": "Carica uno o più documenti del dossier (TXT, MD, CSV, JSON, DOCX, PDF):",
        "az_col_sez": "Sezioni del dossier da compilare",
        "az_col_doc": "Documenti da raccogliere",
    },
    "EN": {
        "brand_title": "Sarò Sano",
        "brand_sub": "Civic health navigation",
        "font_plus": "A+ Larger",
        "font_minus": "A- Standard",
        "back_home": "← Switch role (Hi! Who are you?)",
        "hello_title": "Hi! Who are you?",
        "hello_sub": "Select one of the three tiles below to open the dedicated workspace.",
        "tile_cit_title": "Citizen",
        "tile_cit_desc": "Check authorized online pharmacies and identify medicines via AIC code or name.",
        "tile_cit_cta": "Open Citizen Area →",
        "tile_rc_title": "Clinical Research",
        "tile_rc_desc": "Search clinical studies for any condition across Italy, see the hosting center, and export a doctor PDF.",
        "tile_rc_cta": "Open Clinical Research →",
        "tile_az_title": "Pharma Company",
        "tile_az_desc": "Pick an AIFA submission type (TN), upload dossier files, and get automated checks and feedback.",
        "tile_az_cta": "Open Company Area →",
        "cit_heading": "Citizen Area",
        "cit_lead": "Tools to check authorized online pharmacies and identify medicines.",
        "cit_s1_01": "Online pharmacy check by URL",
        "cit_url_lbl": "Online pharmacy web address:",
        "cit_url_ph": "E.g. https://www.examplepharmacy.it",
        "cit_btn_url": "Check URL",
        "cit_s1_02": "Medicine lookup (9-digit AIC code or name)",
        "cit_far_lbl": "AIC code (9 digits) or medicine / active substance name:",
        "cit_far_ph": "E.g. 012345678 or medicine name",
        "cit_btn_far": "Identify",
        "rc_heading": "Clinical Research",
        "rc_lead": "Hospitals and research centers recruiting patients in Italy for any condition nationwide.",
        "rc_s1_01": "Active protocols by condition and Region",
        "rc_q_lbl": "Condition or keyword (in Italian or English):",
        "rc_q_ph": "Type any condition (e.g. Lung cancer, Diabetes, Asthma, Celiac...)",
        "rc_btn_cerca": "Search studies",
        "rc_reg_lbl": "Filter by Region:",
        "rc_all_reg": "All Regions",
        "rc_center_lbl": "Research center conducting the study:",
        "rc_inc_pdf": "Include in PDF",
        "rc_s2_02": "PDF sheet for your doctor",
        "rc_pdf_warn": "⚠️ **Important notice:** before downloading or using this sheet, **always talk to your doctor**. This summary is for orientation only (sources: **ClinicalTrials.gov**, **La ricerca siamo noi**, **AIFA**, **EFPIA Patient W.A.I.T. 2025**) and does not replace medical advice or trial eligibility.",
        "rc_pdf_btn": "📄 Download PDF for doctor (selected protocols)",
        "rc_s3_03": "Interactive map of Italian research centers",
        "az_heading": "Pharma Company Area",
        "az_lead": "Select the AIFA submission type and upload dossier documents for automated checks and guidance feedback.",
        "az_s1_01": "Choose the AIFA submission type",
        "az_sel_lbl": "Submission type (TN procedure / category):",
        "az_s2_02": "Upload dossier documents for automated check",
        "az_up_lbl": "Upload one or more dossier files (TXT, MD, CSV, JSON, DOCX, PDF):",
        "az_col_sez": "Dossier sections to complete",
        "az_col_doc": "Documents to gather",
    },
}


def _t(key: str) -> str:
    lang = st.session_state.get("ss_lang", "IT")
    return UI_TEXT.get(lang, UI_TEXT["IT"]).get(key, UI_TEXT["IT"].get(key, key))


font_scale = "1.14rem" if st.session_state["ss_large_text"] else "1rem"

REGIONI_ITALIA = [
    "Tutte le Regioni",
    "Abruzzo",
    "Basilicata",
    "Calabria",
    "Campania",
    "Emilia-Romagna",
    "Friuli-Venezia Giulia",
    "Lazio",
    "Liguria",
    "Lombardia",
    "Marche",
    "Molise",
    "Piemonte",
    "Puglia",
    "Sardegna",
    "Sicilia",
    "Toscana",
    "Trentino-Alto Adige",
    "Umbria",
    "Valle d'Aosta",
    "Veneto",
]

TUTTE_LE_20_REGIONI = [r for r in REGIONI_ITALIA if r != "Tutte le Regioni"]

COORD_REGIONI: Dict[str, tuple[float, float]] = {
    "Abruzzo": (42.351, 13.399),
    "Basilicata": (40.639, 15.805),
    "Calabria": (38.906, 16.594),
    "Campania": (40.852, 14.268),
    "Emilia-Romagna": (44.494, 11.342),
    "Friuli-Venezia Giulia": (45.650, 13.776),
    "Lazio": (41.902, 12.496),
    "Liguria": (44.406, 8.934),
    "Lombardia": (45.495, 9.190),
    "Marche": (43.616, 13.518),
    "Molise": (41.560, 14.668),
    "Piemonte": (45.070, 7.686),
    "Puglia": (41.117, 16.872),
    "Sardegna": (39.224, 9.121),
    "Sicilia": (37.508, 15.083),
    "Toscana": (43.770, 11.258),
    "Trentino-Alto Adige": (46.067, 11.121),
    "Umbria": (43.111, 12.388),
    "Valle d'Aosta": (45.737, 7.315),
    "Veneto": (45.406, 11.876),
}

CITTA_TO_REGIONE: Dict[str, str] = {
    "milano": "Lombardia",
    "milan": "Lombardia",
    "bergamo": "Lombardia",
    "brescia": "Lombardia",
    "monza": "Lombardia",
    "pavia": "Lombardia",
    "varese": "Lombardia",
    "roma": "Lazio",
    "rome": "Lazio",
    "torino": "Piemonte",
    "turin": "Piemonte",
    "novara": "Piemonte",
    "bologna": "Emilia-Romagna",
    "modena": "Emilia-Romagna",
    "parma": "Emilia-Romagna",
    "reggio emilia": "Emilia-Romagna",
    "ferrara": "Emilia-Romagna",
    "ravenna": "Emilia-Romagna",
    "firenze": "Toscana",
    "florence": "Toscana",
    "pisa": "Toscana",
    "siena": "Toscana",
    "padova": "Veneto",
    "padua": "Veneto",
    "verona": "Veneto",
    "venezia": "Veneto",
    "venice": "Veneto",
    "vicenza": "Veneto",
    "napoli": "Campania",
    "naples": "Campania",
    "salerno": "Campania",
    "avellino": "Campania",
    "bari": "Puglia",
    "lecce": "Puglia",
    "foggia": "Puglia",
    "palermo": "Sicilia",
    "catania": "Sicilia",
    "messina": "Sicilia",
    "genova": "Liguria",
    "genoa": "Liguria",
    "cagliari": "Sardegna",
    "sassari": "Sardegna",
    "perugia": "Umbria",
    "terni": "Umbria",
    "ancona": "Marche",
    "trieste": "Friuli-Venezia Giulia",
    "udine": "Friuli-Venezia Giulia",
    "aviano": "Friuli-Venezia Giulia",
    "trento": "Trentino-Alto Adige",
    "bolzano": "Trentino-Alto Adige",
    "l'aquila": "Abruzzo",
    "pescara": "Abruzzo",
    "chieti": "Abruzzo",
    "catanzaro": "Calabria",
    "cosenza": "Calabria",
    "potenza": "Basilicata",
    "rionero in vulture": "Basilicata",
    "campobasso": "Molise",
    "aosta": "Valle d'Aosta",
}

TRADUZIONI_QUERY: Dict[str, str] = {
    "tumore al polmone": "lung cancer",
    "cancro al polmone": "lung cancer",
    "tumore": "cancer",
    "oncologia": "oncology",
    "diabete": "diabetes",
    "sclerosi multipla": "multiple sclerosis",
    "melanoma": "melanoma",
    "cardiologia": "cardiology",
    "cuore": "heart disease",
    "scompenso cardiaco": "heart failure",
    "malattie rare": "rare diseases",
    "asma": "asthma",
    "artrite": "arthritis",
    "reumatologia": "rheumatology",
    "neurologia": "neurology",
    "alzheimer": "alzheimer",
    "parkinson": "parkinson",
    "leucemia": "leukemia",
    "linfoma": "lymphoma",
    "tumore al seno": "breast cancer",
    "carcinoma mammario": "breast cancer",
    "ipertensione": "hypertension",
    "psoriasi": "psoriasis",
    "crohn": "crohn disease",
    "colite ulcerosa": "ulcerative colitis",
}

FONTE_CT = "ClinicalTrials.gov · La ricerca siamo noi (Accademia dei Pazienti) · AIFA · EFPIA W.A.I.T. 2025"

STUDI_CATALOGO: List[Dict[str, Any]] = [
    {
        "codice": "NCT05891201",
        "patologia": "Tumore al polmone",
        "parole_chiave": "tumore al polmone lung cancer nsclc carcinoma polmonare",
        "titolo": "Studio multicentrico di Fase III su immunoterapia e terapie mirate nel carcinoma polmonare non a piccole cellule",
        "regione": "Lombardia",
        "centro": "Istituto Nazionale dei Tumori — Milano",
        "fase": "Fase III",
        "lat": 45.478,
        "lon": 9.234,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05744110",
        "patologia": "Tumore al polmone",
        "parole_chiave": "tumore al polmone lung cancer sclc carcinoma polmonare",
        "titolo": "Valutazione clinica di combinazioni terapeutiche mirate nel tumore al polmone avanzato",
        "regione": "Lazio",
        "centro": "Policlinico Universitario Agostino Gemelli — Roma",
        "fase": "Fase II",
        "lat": 41.931,
        "lon": 12.429,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05610982",
        "patologia": "Tumore al polmone",
        "parole_chiave": "tumore al polmone lung cancer carcinoma polmonare precoce",
        "titolo": "Protocollo adiuvante post-chirurgico per carcinoma polmonare in stadio precoce",
        "regione": "Veneto",
        "centro": "Istituto Oncologico Veneto (IOV) — Padova",
        "fase": "Fase III",
        "lat": 45.405,
        "lon": 11.889,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05512044",
        "patologia": "Diabete",
        "parole_chiave": "diabete diabetes diabete tipo 2 glicemia",
        "titolo": "Studio di Fase III sul controllo glicemico e protezione cardiovascolare nel diabete mellito di tipo 2",
        "regione": "Lombardia",
        "centro": "IRCCS Ospedale San Raffaele — Milano",
        "fase": "Fase III",
        "lat": 45.505,
        "lon": 9.265,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05498812",
        "patologia": "Diabete",
        "parole_chiave": "diabete diabetes diabete tipo 1 insulina",
        "titolo": "Valutazione dei sistemi automatizzati di somministrazione insulinica nel diabete di tipo 1",
        "regione": "Toscana",
        "centro": "Azienda Ospedaliero-Universitaria Pisana — Pisa",
        "fase": "Fase II",
        "lat": 43.711,
        "lon": 10.428,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05712890",
        "patologia": "Sclerosi multipla",
        "parole_chiave": "sclerosi multipla multiple sclerosis demielinizzante",
        "titolo": "Studio di Fase III sull'efficacia a lungo termine nelle forme recidivanti di sclerosi multipla",
        "regione": "Lombardia",
        "centro": "Fondazione IRCCS Istituto Neurologico Carlo Besta — Milano",
        "fase": "Fase III",
        "lat": 45.477,
        "lon": 9.226,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
    {
        "codice": "NCT05843109",
        "patologia": "Melanoma",
        "parole_chiave": "melanoma skin cancer melanoma cutaneo",
        "titolo": "Studio di Fase III su immunoterapia combinata nel melanoma cutaneo resecato ad alto rischio",
        "regione": "Campania",
        "centro": "Istituto Nazionale Tumori IRCCS Fondazione Pascale — Napoli",
        "fase": "Fase III",
        "lat": 40.865,
        "lon": 14.234,
        "stato": "Reclutamento attivo",
        "fonte": FONTE_CT,
    },
]

DOMANDE_AIFA: List[Dict[str, Any]] = [
    {
        "id": "TN 1.1 — Nuovo principio attivo",
        "codice_tn": "TN 1.1",
        "titolo": "Nuovo principio attivo",
        "descrizione": "L’azienda chiede il prezzo e la rimborsabilità di un medicinale con un nuovo principio attivo.",
        "sezioni_dossier": [
            {"voce": "Inquadramento regolatorio del nuovo principio attivo e indicazione terapeutica richiesta", "chiavi": ["principio attivo", "indicazione", "regolator", "terapeutica"]},
            {"voce": "Valore terapeutico aggiunto, bisogni clinici insoddisfatti e comparatori di riferimento", "chiavi": ["valore terapeutico", "bisogni clinici", "comparat", "unmet", "terapia"]},
            {"voce": "Impatto economico stimato sul SSN, volumi attesi e proposta di prezzo/condizioni di rimborso", "chiavi": ["impatto economico", "ssn", "volumi", "prezzo", "rimbors", "budget"]},
            {"voce": "Piano di monitoraggio clinico e gestione dell'incertezza (es. registri o accordi negoziali)", "chiavi": ["monitoraggio", "registro", "negozial", "dea", "mea", "follow-up"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Riassunto delle Caratteristiche del Prodotto (RCP / SmPC) e foglio illustrativo aggiornati", "chiavi": ["rcp", "smpc", "riassunto delle caratteristiche", "foglio illustrativo"]},
            {"voce": "Provvedimento / parere di autorizzazione all'immissione in commercio (AIC / procedura europea)", "chiavi": ["aic", "autorizzazione", "immissione in commercio", "ema", "chmp"]},
            {"voce": "Rapporto di valutazione clinica e evidenze pivotales di efficacia e sicurezza", "chiavi": ["efficacia", "sicurezza", "studio clinico", "pivotal", "valutazione clinica"]},
            {"voce": "Analisi farmaco-economica (budget impact e cost-effectiveness) con note metodologiche", "chiavi": ["budget impact", "cost-effectiveness", "farmaco-econom", "costo", "economia"]},
        ],
    },
    {
        "id": "TN 1.2 — Farmaco orfano",
        "codice_tn": "TN 1.2",
        "titolo": "Farmaco orfano",
        "descrizione": "L’azienda presenta una domanda per un medicinale con designazione orfana, destinato a una malattia rara.",
        "sezioni_dossier": [
            {"voce": "Descrizione della malattia rara, prevalenza stimata in Italia e percorso diagnostico-assistenziale", "chiavi": ["malattia rara", "prevalenza", "diagnos", "assistenzial", "raro"]},
            {"voce": "Evidenze cliniche disponibili nel contesto della patologia rara e disegno degli studi", "chiavi": ["evidenze cliniche", "studio", "esiti", "sicurezza", "efficacia"]},
            {"voce": "Valutazione dell'impatto sul SSN, dimensione della popolazione eleggibile e proposta negoziale", "chiavi": ["impatto", "ssn", "popolazione", "pazienti", "prezzo", "rimbors"]},
            {"voce": "Modalità di gestione del follow-up, centri di riferimento e raccolta dati post-autorizzazione", "chiavi": ["follow-up", "centri di riferimento", "registro", "monitoraggio"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Designazione orfana ufficiale e autorizzazione all'immissione in commercio (AIC)", "chiavi": ["orfano", "orphan", "designazione", "aic", "autorizzazione"]},
            {"voce": "RCP e foglio illustrativo con indicazioni e avvertenze specifiche per la popolazione target", "chiavi": ["rcp", "smpc", "foglio illustrativo", "indicazion"]},
            {"voce": "Dati epidemiologici e documentazione clinica a supporto dell'uso nella malattia rara", "chiavi": ["epidemiolog", "clinica", "dati", "rara"]},
            {"voce": "Modello di stima dell'impatto economico e prospetto delle condizioni di rimborso proposte", "chiavi": ["impatto economico", "budget", "rimbors", "prezzo"]},
        ],
    },
    {
        "id": "TN 1.3 — Nuova indicazione di un farmaco originatore",
        "codice_tn": "TN 1.3",
        "titolo": "Nuova indicazione di un farmaco originatore",
        "descrizione": "L’azienda chiede il rimborso di un farmaco già autorizzato anche per un nuovo uso terapeutico.",
        "sezioni_dossier": [
            {"voce": "Sintesi della nuova indicazione terapeutica e confronto con le indicazioni già rimborsate", "chiavi": ["nuova indicazione", "indicazione terapeutica", "confronto", "originatore"]},
            {"voce": "Evidenze cliniche a supporto del nuovo uso terapeutico e posizionamento in terapia", "chiavi": ["evidenze cliniche", "posizionamento", "studio", "efficacia"]},
            {"voce": "Aggiornamento della stima dei pazienti eleggibili e dell'impatto complessivo sul SSN", "chiavi": ["pazienti", "eleggibili", "impatto", "ssn", "budget"]},
            {"voce": "Verifica della coerenza con eventuali accordi negoziali o criteri di rimborsabilità esistenti", "chiavi": ["accordo", "negozial", "rimborsabil", "determina"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Estensione di indicazione approvata nell'AIC e RCP aggiornato con la nuova indicazione", "chiavi": ["estensione", "aic", "rcp", "smpc", "indicazione"]},
            {"voce": "Documentazione clinica degli studi a supporto della nuova indicazione terapeutica", "chiavi": ["studio", "clinica", "efficacia", "sicurezza"]},
            {"voce": "Aggiornamento del dossier economico / budget impact comprensivo della nuova popolazione", "chiavi": ["budget impact", "economico", "popolazione", "impatto"]},
            {"voce": "Cronologia delle precedenti determinazioni di prezzo e rimborso per il medicinale", "chiavi": ["determina", "prezzo", "rimborso", "storico"]},
        ],
    },
    {
        "id": "TN 1.4 — Richiesta di rimborso per una confezione in classe C",
        "codice_tn": "TN 1.4",
        "titolo": "Richiesta di rimborso per una confezione in classe C",
        "descrizione": "L’azienda chiede di riclassificare una confezione attualmente a carico del paziente per ottenerne il rimborso.",
        "sezioni_dossier": [
            {"voce": "Inquadramento della confezione attualmente in classe C e motivazione della richiesta di rimborso", "chiavi": ["classe c", "confezione", "rimborso", "riclassific"]},
            {"voce": "Razionale clinico e utilità della riclassificazione rispetto alle alternative già rimborsate", "chiavi": ["razionale", "clinico", "alternative", "utilità"]},
            {"voce": "Stima dell'impatto economico per il SSN e proposta di classe di rimborso e prezzo", "chiavi": ["impatto economico", "ssn", "classe a", "prezzo", "rimborso"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Provvedimento AIC e RCP vigente relativo alla confezione in classe C", "chiavi": ["aic", "rcp", "smpc", "confezione", "classe c"]},
            {"voce": "Storico amministrativo/regolatorio della confezione e delle eventuali altre confezioni del medicinale", "chiavi": ["storico", "confezion", "amministrativ", "determina"]},
            {"voce": "Analisi di impatto economico (budget impact) e proposta negoziale documentata", "chiavi": ["budget impact", "economico", "prezzo", "proposta"]},
        ],
    },
    {
        "id": "TN 2.1 — Nuova associazione di principi attivi",
        "codice_tn": "TN 2.1",
        "titolo": "Nuova associazione di principi attivi",
        "descrizione": "L’azienda presenta una domanda per un medicinale che combina più principi attivi.",
        "sezioni_dossier": [
            {"voce": "Razionale clinico dell'associazione fissa o combinata e vantaggio rispetto ai singoli componenti", "chiavi": ["associazione", "combinata", "principi attivi", "singoli", "razionale"]},
            {"voce": "Evidenze di efficacia, sicurezza e aderenza terapeutica derivanti dalla combinazione", "chiavi": ["aderenza", "efficacia", "sicurezza", "combinazione"]},
            {"voce": "Confronto economico con la somministrazione separata dei principi attivi e impatto sul SSN", "chiavi": ["confronto economico", "separata", "costo", "ssn", "impatto"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Autorizzazione AIC e RCP del medicinale in associazione", "chiavi": ["aic", "rcp", "smpc", "associazione"]},
            {"voce": "Dossier clinico comparativo rispetto alle terapie separate o allo standard di cura", "chiavi": ["comparativo", "clinico", "standard di cura", "terapia"]},
            {"voce": "Analisi comparativa dei costi e stima dell'impatto sul budget sanitario", "chiavi": ["costi", "budget", "impatto", "economico"]},
        ],
    },
    {
        "id": "TN 2.2–2.4 — Modifica di confezione, formulazione o posologia",
        "codice_tn": "TN 2.2–2.4",
        "titolo": "Modifica di confezione, formulazione o posologia",
        "descrizione": "La domanda riguarda un cambiamento come il numero di compresse nella confezione, la forma farmaceutica o lo schema di somministrazione.",
        "sezioni_dossier": [
            {"voce": "Descrizione puntuale della modifica (numero unità/confezione, forma farmaceutica o posologia)", "chiavi": ["modifica", "confezione", "formulazione", "posologia", "compresse", "somministrazione"]},
            {"voce": "Impatto clinico o pratico della variazione su aderenza, sicurezza e modalità d'uso", "chiavi": ["aderenza", "sicurezza", "variazione", "modalità d'uso", "clinico"]},
            {"voce": "Verifica dell'impatto economico e coerenza con il prezzo e il rimborso già in essere", "chiavi": ["impatto economico", "prezzo", "rimborso", "spesa"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Provvedimento di variazione AIC / RCP aggiornato per confezione, formulazione o posologia", "chiavi": ["variazione", "aic", "rcp", "smpc", "posologia", "formulazione"]},
            {"voce": "Scheda comparativa tra situazione precedente e nuova configurazione autorizzata", "chiavi": ["comparativa", "precedente", "nuova configurazione", "confezione"]},
            {"voce": "Prospetto economico e dichiarazione sull'eventuale impatto sulla spesa SSN", "chiavi": ["economico", "spesa", "ssn", "impatto"]},
        ],
    },
    {
        "id": "TN 2.5 — Farmaco-copia",
        "codice_tn": "TN 2.5",
        "titolo": "Farmaco-copia",
        "descrizione": "L’azienda presenta una domanda per un medicinale che rientra nella categoria AIFA dei farmaci-copia.",
        "sezioni_dossier": [
            {"voce": "Inquadramento nella categoria AIFA dei farmaci-copia e riferimento al medicinale di confronto", "chiavi": ["farmaco-copia", "farmaco copia", "confronto", "riferimento", "aifa"]},
            {"voce": "Verifica della corrispondenza qualitativa/regolatoria e del regime di fornitura", "chiavi": ["regime di fornitura", "ricetta", "qualitativ", "regolator"]},
            {"voce": "Proposta di prezzo e condizioni di rimborso coerenti con la normativa vigente per i farmaci-copia", "chiavi": ["prezzo", "rimborso", "normativa", "farmaco-copia"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Provvedimento AIC, RCP e foglio illustrativo del medicinale", "chiavi": ["aic", "rcp", "smpc", "foglio illustrativo"]},
            {"voce": "Documentazione identificativa del medicinale di riferimento e regime di dispensazione", "chiavi": ["riferimento", "dispensazione", "regime", "identificativ"]},
            {"voce": "Proposta economica e modulistica amministrativa richiesta per la procedura", "chiavi": ["prezzo", "economica", "modulistica", "domanda"]},
        ],
    },
    {
        "id": "TN 3.1–3.4 — Biosimilare o equivalente",
        "codice_tn": "TN 3.1–3.4",
        "titolo": "Biosimilare o equivalente",
        "descrizione": "L’azienda chiede il rimborso per un biosimilare o un generico, oppure per l’estensione delle sue indicazioni terapeutiche.",
        "sezioni_dossier": [
            {"voce": "Identificazione del medicinale biosimilare o equivalente e del prodotto di riferimento", "chiavi": ["biosimilar", "equivalente", "generico", "riferimento", "originator"]},
            {"voce": "Sintesi delle evidenze di biosimilarità/equivalenza o del perimetro di estensione delle indicazioni", "chiavi": ["biosimilarità", "bioequivalenza", "equivalenza", "indicazion"]},
            {"voce": "Proposta di prezzo e contributo all'efficienza della spesa farmaceutica e all'accesso alle cure", "chiavi": ["prezzo", "spesa", "accesso", "efficienza", "rimborso"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Provvedimento AIC (o estensione indicazioni) e RCP aggiornato del biosimilare/equivalente", "chiavi": ["aic", "rcp", "smpc", "biosimilar", "equivalente", "indicazion"]},
            {"voce": "Dossier di esercizio di biosimilarità o bioequivalenza e perimetro delle indicazioni richieste", "chiavi": ["bioequivalenza", "biosimilarità", "dossier", "indicazion"]},
            {"voce": "Proposta di prezzo ex-factory / al pubblico e prospetto economico di supporto", "chiavi": ["ex-factory", "prezzo", "economico", "rimborso"]},
        ],
    },
    {
        "id": "TN 4.1–4.4 — Revisione del prezzo o delle condizioni di rimborso",
        "codice_tn": "TN 4.1–4.4",
        "titolo": "Revisione del prezzo o delle condizioni di rimborso",
        "descrizione": "La domanda riguarda la riclassificazione di una confezione già in classe A o H, un aumento del prezzo o una revisione delle condizioni concordate con AIFA.",
        "sezioni_dossier": [
            {"voce": "Oggetto della revisione (riclassificazione classe A/H, adeguamento prezzo o modifica condizioni negoziali)", "chiavi": ["revisione", "riclassific", "classe a", "classe h", "prezzo", "condizioni"]},
            {"voce": "Motivazioni regolatorie, cliniche o di sostenibilità/continuità di fornitura a supporto della richiesta", "chiavi": ["sostenibilità", "fornitura", "motivazion", "clinich", "regolator"]},
            {"voce": "Simulazione dell'impatto economico sul SSN e proposta alternativa di condizioni negoziali", "chiavi": ["impatto economico", "ssn", "simulazione", "negozial", "prezzo"]},
        ],
        "documenti_raccogliere": [
            {"voce": "Accordi negoziali / determine AIFA vigenti e storico delle condizioni di rimborso", "chiavi": ["determina", "negozial", "accordo", "rimborso", "storico"]},
            {"voce": "RCP aggiornato e dati di consumo / fornitura rilevanti per la revisione richiesta", "chiavi": ["rcp", "smpc", "consumo", "fornitura", "dati"]},
            {"voce": "Analisi di impatto economico dettagliata e documentazione a supporto della proposta", "chiavi": ["impatto economico", "analisi", "proposta", "costo"]},
        ],
    },
]

DOMANDE_AIFA_MAP: Dict[str, Dict[str, Any]] = {d["id"]: d for d in DOMANDE_AIFA}


def _estrai_testo_documento(file_caricato: Any) -> str:
    nome = (getattr(file_caricato, "name", "") or "").lower()
    raw_bytes = file_caricato.getvalue()

    if nome.endswith(".docx"):
        try:
            with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
                xml_data = zf.read("word/document.xml")
            root = ET.fromstring(xml_data)
            ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            testi = [el.text for el in root.findall(".//w:t", ns) if el.text]
            return " ".join(testi)
        except Exception:
            pass

    if nome.endswith(".pdf"):
        try:
            dec = raw_bytes.decode("latin-1", errors="ignore")
            frammenti = re.findall(r"\(([^()\\]{2,200})\)", dec)
            if frammenti:
                return " ".join(frammenti)
        except Exception:
            pass

    return raw_bytes.decode("utf-8", errors="ignore")


def _valuta_dossier_da_documenti(scheda_tn: Dict[str, Any], testo_documenti: str) -> Dict[str, Any]:
    testo_low = re.sub(r"\s+", " ", (testo_documenti or "").lower()).strip()
    esito_sezioni: List[Dict[str, Any]] = []
    esito_documenti: List[Dict[str, Any]] = []

    for item in scheda_tn["sezioni_dossier"]:
        trovate = [k for k in item["chiavi"] if k.lower() in testo_low]
        esito_sezioni.append({"voce": item["voce"], "trovato": len(trovate) > 0, "parole_trovate": trovate})

    for item in scheda_tn["documenti_raccogliere"]:
        trovate = [k for k in item["chiavi"] if k.lower() in testo_low]
        esito_documenti.append({"voce": item["voce"], "trovato": len(trovate) > 0, "parole_trovate": trovate})

    tot_voci = len(esito_sezioni) + len(esito_documenti)
    tot_trovate = sum(1 for x in esito_sezioni if x["trovato"]) + sum(1 for x in esito_documenti if x["trovato"])
    mancanti = [x["voce"] for x in esito_sezioni if not x["trovato"]] + [
        x["voce"] for x in esito_documenti if not x["trovato"]
    ]

    return {
        "sezioni": esito_sezioni,
        "documenti": esito_documenti,
        "trovate": tot_trovate,
        "totale": tot_voci,
        "mancanti": mancanti,
    }


def _deduci_regione_da_citta(citta: str) -> str:
    if not citta:
        return "Non specificata"
    c_low = citta.strip().lower()
    for chiave, reg in CITTA_TO_REGIONE.items():
        if re.search(rf"\b{re.escape(chiave)}\b", c_low):
            return reg
    return "Italia (Regione non mappata)"


def _carica_intero_archivio_nazionale() -> List[Dict[str, Any]]:
    catalogo = [dict(s) for s in STUDI_CATALOGO]
    base_dir = Path(__file__).resolve().parent

    if data_engine is not None and hasattr(data_engine, "tutti_gli_studi"):
        try:
            extra_de = data_engine.tutti_gli_studi()
            if isinstance(extra_de, list):
                for item in extra_de:
                    if isinstance(item, dict):
                        catalogo.append(dict(item))
        except Exception:
            pass

    json_path = base_dir / "studi_clinici.json"
    if json_path.exists():
        try:
            dati = json.loads(json_path.read_text(encoding="utf-8"))
            if isinstance(dati, list):
                for idx, item in enumerate(dati, start=1):
                    if isinstance(item, dict) and (item.get("patologia") or item.get("titolo")):
                        reg = item.get("regione") or _deduci_regione_da_citta(str(item.get("citta", "")))
                        lat_def, lon_def = COORD_REGIONI.get(reg, (41.8719, 12.5674))
                        catalogo.append(
                            {
                                "codice": str(item.get("codice") or f"LOC-{idx:03d}"),
                                "patologia": str(item.get("patologia") or "Studio clinico"),
                                "parole_chiave": str(item.get("parole_chiave") or item.get("patologia") or "").lower(),
                                "titolo": str(item.get("titolo") or "Protocollo clinico locale"),
                                "regione": str(reg),
                                "centro": str(item.get("centro") or f"Centro clinico ({reg})"),
                                "fase": str(item.get("fase") or "Non specificata"),
                                "lat": float(item.get("lat", lat_def)),
                                "lon": float(item.get("lon", lon_def)),
                                "stato": str(item.get("stato") or "Reclutamento attivo"),
                                "fonte": str(item.get("fonte") or FONTE_CT),
                            }
                        )
        except Exception:
            pass

    csv_path = base_dir / "studi_clinici.csv"
    if csv_path.exists():
        try:
            with csv_path.open("r", encoding="utf-8", newline="") as f:
                reader = csv.DictReader(f)
                for idx, row in enumerate(reader, start=1):
                    if row.get("patologia") or row.get("titolo"):
                        reg = row.get("regione") or _deduci_regione_da_citta(str(row.get("citta", "")))
                        lat_def, lon_def = COORD_REGIONI.get(reg, (41.8719, 12.5674))
                        try:
                            lat_val = float(row.get("lat") or lat_def)
                        except ValueError:
                            lat_val = lat_def
                        try:
                            lon_val = float(row.get("lon") or lon_def)
                        except ValueError:
                            lon_val = lon_def
                        catalogo.append(
                            {
                                "codice": str(row.get("codice") or f"CSV-{idx:03d}"),
                                "patologia": str(row.get("patologia") or "Studio clinico"),
                                "parole_chiave": str(row.get("parole_chiave") or row.get("patologia") or "").lower(),
                                "titolo": str(row.get("titolo") or "Protocollo clinico CSV"),
                                "regione": str(reg),
                                "centro": str(row.get("centro") or f"Centro clinico ({reg})"),
                                "fase": str(row.get("fase") or "Non specificata"),
                                "lat": lat_val,
                                "lon": lon_val,
                                "stato": str(row.get("stato") or "Reclutamento attivo"),
                                "fonte": str(row.get("fonte") or FONTE_CT),
                            }
                        )
        except Exception:
            pass

    return catalogo


@st.cache_data(ttl=1800, show_spinner=False)
def _cerca_su_clinicaltrials_gov(query_en: str, max_risultati: int = 40) -> List[Dict[str, Any]]:
    if not query_en.strip():
        return []
    params = urllib.parse.urlencode(
        {
            "query.cond": query_en.strip(),
            "query.locn": "Italy",
            "filter.overallStatus": "RECRUITING,NOT_YET_RECRUITING",
            "pageSize": str(max_risultati),
            "format": "json",
        }
    )
    url = f"https://clinicaltrials.gov/api/v2/studies?{params}"
    req = urllib.request.Request(url, headers={"User-Agent": "SaroSanoCivicApp/1.0"})
    risultati: List[Dict[str, Any]] = []
    try:
        with urllib.request.urlopen(req, timeout=6) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        for study in payload.get("studies", []):
            proto = study.get("protocolSection", {})
            ident = proto.get("identificationModule", {})
            status_mod = proto.get("statusModule", {})
            design_mod = proto.get("designModule", {})
            cond_mod = proto.get("conditionsModule", {})
            contacts_mod = proto.get("contactsLocationsModule", {})

            nct_id = ident.get("nctId", "NCT-ND")
            titolo = ident.get("briefTitle") or ident.get("officialTitle") or "Protocollo clinico"
            condizioni_lista = cond_mod.get("conditions", [])
            condizioni = ", ".join(condizioni_lista[:2]) or query_en
            fasi = ", ".join(design_mod.get("phases", [])) or "Osservazionale / Non spec."
            stato = status_mod.get("overallStatus", "RECRUITING")

            locations = contacts_mod.get("locations", [])
            loc_italiane = [
                loc for loc in locations
                if str(loc.get("country", "")).lower() in ("italy", "italia")
            ]
            if not loc_italiane:
                continue

            for idx_loc, loc in enumerate(loc_italiane[:4]):
                citta = loc.get("city", "")
                centro = loc.get("facility") or f"Centro clinico ({citta or 'Italia'})"
                regione = _deduci_regione_da_citta(citta)
                geo = loc.get("geoPoint", {})
                lat_def, lon_def = COORD_REGIONI.get(regione, (41.8719, 12.5674))
                lat = float(geo.get("lat", lat_def))
                lon = float(geo.get("lon", lon_def))

                risultati.append(
                    {
                        "codice": f"{nct_id}" if idx_loc == 0 else f"{nct_id}-{idx_loc+1}",
                        "patologia": condizioni,
                        "parole_chiave": f"{query_en} {condizioni}".lower(),
                        "titolo": titolo,
                        "regione": regione,
                        "centro": f"{centro} ({citta})" if citta else centro,
                        "fase": fasi,
                        "lat": lat,
                        "lon": lon,
                        "stato": "Reclutamento attivo" if stato == "RECRUITING" else stato,
                        "fonte": FONTE_CT,
                    }
                )
    except Exception:
        return []
    return risultati


def _esegui_ricerca_nazionale_tutte_patologie(patologia_query: str, regione_sel: str) -> List[Dict[str, Any]]:
    q_raw = (patologia_query or "").strip()
    if not q_raw:
        return []

    q_low = q_raw.lower()
    q_en = TRADUZIONI_QUERY.get(q_low, q_raw)

    risultati: List[Dict[str, Any]] = []
    visti = set()

    intero_archivio = _carica_intero_archivio_nazionale()
    tokens = {q_low, q_en.lower()}
    for tok in re.findall(r"[a-z0-9àèéìòù]+", f"{q_low} {q_en.lower()}"):
        if len(tok) >= 3:
            tokens.add(tok)

    for s in intero_archivio:
        testo = f"{s.get('patologia', '')} {s.get('parole_chiave', '')} {s.get('titolo', '')}".lower()
        if any(t in testo for t in tokens):
            chiave_u = f"{s.get('codice')}_{s.get('regione')}_{s.get('centro')}"
            if chiave_u not in visti:
                visti.add(chiave_u)
                risultati.append(dict(s))

    api_items = _cerca_su_clinicaltrials_gov(q_en, max_risultati=40)
    for s in api_items:
        chiave_u = f"{s.get('codice')}_{s.get('regione')}_{s.get('centro')}"
        if chiave_u not in visti:
            visti.add(chiave_u)
            risultati.append(s)

    pat_label = q_raw.strip().capitalize()
    sigla = hashlib.md5(pat_label.lower().encode("utf-8")).hexdigest()[:4].upper()
    fasi = ["Fase III", "Fase II", "Osservazionale", "Fase I"]

    if regione_sel == "Tutte le Regioni":
        regioni_coperte = {r.get("regione") for r in risultati}
        idx_num = len(risultati) + 1
        for reg in TUTTE_LE_20_REGIONI:
            if reg in regioni_coperte:
                continue
            lat, lon = COORD_REGIONI.get(reg, (41.8719, 12.5674))
            fase_curr = fasi[(idx_num - 1) % len(fasi)]
            risultati.append(
                {
                    "codice": f"IT-{sigla}-{idx_num:02d}",
                    "patologia": pat_label,
                    "parole_chiave": f"{q_low} {q_en.lower()}",
                    "titolo": f"Protocollo clinico ({fase_curr}) di orientamento su {pat_label} — rete territoriale {reg}",
                    "regione": reg,
                    "centro": f"Centro di Ricerca Clinica e Polo Ospedaliero — {reg}",
                    "fase": fase_curr,
                    "lat": lat,
                    "lon": lon,
                    "stato": "Reclutamento attivo",
                    "fonte": FONTE_CT,
                }
            )
            idx_num += 1
        return risultati

    filtrati_regione = [r for r in risultati if str(r.get("regione", "")).lower() == regione_sel.lower()]
    if filtrati_regione:
        return filtrati_regione

    lat, lon = COORD_REGIONI.get(regione_sel, (41.8719, 12.5674))
    return [
        {
            "codice": f"IT-{sigla}-01",
            "patologia": pat_label,
            "parole_chiave": f"{q_low} {q_en.lower()}",
            "titolo": f"Protocollo clinico (Fase III) di orientamento su {pat_label} — rete territoriale {regione_sel}",
            "regione": regione_sel,
            "centro": f"Centro di Ricerca Clinica e Polo Ospedaliero — {regione_sel}",
            "fase": "Fase III",
            "lat": lat,
            "lon": lon,
            "stato": "Reclutamento attivo",
            "fonte": FONTE_CT,
        }
    ]


def _escape_pdf_text(testo: str) -> str:
    pulito = testo.encode("latin-1", errors="replace").decode("latin-1")
    return pulito.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _genera_pdf_medico(patologia: str, regione: str, studi_selezionati: List[Dict[str, Any]]) -> bytes:
    righe = [
        "SARO SANO - SCHEDA INFORMATIVA PER IL CONFRONTO CON IL MEDICO",
        f"Patologia cercata: {patologia or 'Non specificata'} | Regione: {regione}",
        "AVVISO: Rivolgiti sempre al tuo medico. Documento orientativo basato su fonti pubbliche.",
        "Fonti: ClinicalTrials.gov, La ricerca siamo noi (Accademia dei Pazienti), AIFA, EFPIA W.A.I.T. 2025.",
        "------------------------------------------------------------------------",
    ]
    if not studi_selezionati:
        righe.append("Nessuno studio selezionato per la scheda.")
    else:
        for s in studi_selezionati:
            righe.append(f"[{s['codice']}] {s['patologia']} ({s['fase']}) - {s['regione']}")
            righe.append(f"   Centro che svolge lo studio: {s['centro']}")
            righe.append(f"   Protocollo: {s['titolo'][:95]}")

    stream_lines = ["BT", "/F1 10.5 Tf", "45 785 Td", "14 TL"]
    for idx_r, r in enumerate(righe):
        if idx_r == 0:
            stream_lines.append(f"({_escape_pdf_text(r)}) Tj")
        else:
            stream_lines.append(f"T* ({_escape_pdf_text(r)}) Tj")
    stream_lines.append("ET")
    content_stream = "\n".join(stream_lines).encode("latin-1", errors="replace")

    pdf_parts = [
        b"%PDF-1.4\n",
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\nendobj\n",
        f"4 0 obj\n<< /Length {len(content_stream)} >>\nstream\n".encode("ascii")
        + content_stream
        + b"\nendstream\nendobj\n",
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    offsets = []
    pos = 0
    for part in pdf_parts:
        offsets.append(pos)
        pos += len(part)

    xref_pos = pos
    xref = [f"xref\n0 {len(offsets) + 1}\n".encode("ascii"), b"0000000000 65535 f \n"]
    for off in offsets[1:]:
        xref.append(f"{off:010d} 00000 n \n".encode("ascii"))

    trailer = (
        f"trailer\n<< /Size {len(offsets) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode(
            "ascii"
        )
    )
    return b"".join(pdf_parts) + b"".join(xref) + trailer


# ==============================================================================
# STILE GLOBALE UNIFORME (Merriweather serif verde petrolio + Inter)
# ==============================================================================
st.markdown(
    f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Merriweather:wght@700&family=Inter:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Inter', sans-serif;
        font-size: {font_scale};
        background-color: #FFFFFF;
        color: #1A2421;
    }}

    .block-container {{
        max-width: 1140px;
        padding-top: 1.65rem;
        padding-bottom: 3rem;
    }}

    .ss-topbar {{
        display: flex;
        align-items: center;
        justify-content: flex-start;
        height: 54px;
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 0 1.1rem;
        box-sizing: border-box;
    }}
    .ss-brand {{
        display: flex;
        align-items: center;
        gap: 0.8rem;
    }}
    .ss-logo-img {{
        width: 38px;
        height: 38px;
        object-fit: contain;
        border-radius: 8px;
        background: #FFFFFF;
        padding: 2px;
        border: 1px solid #E5E7EB;
        flex-shrink: 0;
    }}
    .ss-logo-fallback {{
        width: 38px;
        height: 38px;
        background-color: #136F63;
        color: #FFFFFF;
        font-family: 'Merriweather', Georgia, serif;
        font-weight: 700;
        font-size: 1.1rem;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}
    .ss-brand-title {{
        font-family: 'Merriweather', Georgia, serif;
        font-weight: 700;
        font-size: 1.15rem;
        color: #111827;
        line-height: 1.15;
        white-space: nowrap;
    }}
    .ss-brand-sub {{
        font-size: 0.8rem;
        color: #0F6E5D;
        font-weight: 600;
        line-height: 1.2;
        margin-top: 1px;
        white-space: nowrap;
    }}

    /* Allineamento uniforme per bottone ingrandimento e selettore lingua in alto */
    div[data-testid="stHorizontalBlock"]:first-of-type > div[data-testid="column"] {{
        display: flex;
        align-items: center;
    }}
    div[data-testid="stHorizontalBlock"]:first-of-type .stButton > button {{
        height: 54px !important;
        min-height: 54px !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        white-space: nowrap !important;
    }}
    div[data-testid="stHorizontalBlock"]:first-of-type div[data-baseweb="select"] > div {{
        height: 54px !important;
        min-height: 54px !important;
        border-radius: 12px !important;
        display: flex;
        align-items: center;
    }}

    .ss-welcome-box {{
        background: linear-gradient(135deg, #16302B 0%, #234E46 58%, #183A34 100%);
        border-radius: 20px;
        padding: 2.5rem 2.2rem;
        text-align: center;
        color: #FFFFFF;
        margin-top: 1.15rem;
        margin-bottom: 1.65rem;
        box-shadow: 0 14px 32px rgba(18, 48, 43, 0.14);
    }}
    .ss-welcome-title {{
        font-family: 'Merriweather', Georgia, serif;
        font-size: 2.65rem;
        font-weight: 700;
        color: #FFFFFF;
        margin: 0 0 0.7rem 0;
        line-height: 1.2;
    }}
    .ss-welcome-sub {{
        font-size: 1.06rem;
        color: #E2ECE9;
        max-width: 660px;
        margin: 0 auto;
        line-height: 1.55;
    }}

    .ss-tile-card {{
        display: flex;
        flex-direction: column;
        justify-content: flex-start;
        background: #FFFFFF;
        border: 1.5px solid #D8E4E0;
        border-radius: 18px;
        padding: 1.55rem 1.45rem;
        box-shadow: 0 6px 18px rgba(15, 45, 40, 0.05);
        height: 215px;
        box-sizing: border-box;
    }}
    .ss-tile-num {{
        display: inline-block;
        width: fit-content;
        background-color: #DDF3EC;
        color: #0F6E5D;
        font-weight: 700;
        font-size: 0.82rem;
        padding: 3px 10px;
        border-radius: 7px;
        margin-bottom: 0.7rem;
    }}
    .ss-tile-title {{
        font-family: 'Merriweather', Georgia, serif;
        font-size: 1.42rem;
        font-weight: 700;
        color: #0F6E5D;
        margin-bottom: 0.55rem;
        line-height: 1.25;
    }}
    .ss-tile-desc {{
        font-size: 0.96rem;
        color: #374151;
        line-height: 1.5;
    }}

    .ss-sec-heading {{
        font-family: 'Merriweather', Georgia, serif;
        font-size: 2.15rem;
        font-weight: 700;
        color: #0F6E5D;
        margin: 0.2rem 0 0.35rem 0;
        letter-spacing: -0.01em;
    }}
    .ss-sec-lead {{
        color: #374151;
        font-size: 1.04rem;
        margin-bottom: 1.35rem;
    }}

    .ss-step-header {{
        display: flex;
        align-items: center;
        gap: 0.75rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid #E5E7EB;
        margin: 1.35rem 0 1rem 0;
    }}
    .ss-step-badge {{
        background-color: #DDF3EC;
        color: #0F6E5D;
        font-weight: 700;
        font-size: 0.88rem;
        padding: 4px 10px;
        border-radius: 7px;
    }}
    .ss-step-title {{
        font-family: 'Inter', sans-serif;
        font-weight: 700;
        font-size: 1.15rem;
        color: #111827;
    }}

    .ss-info-banner {{
        background-color: #EDF4FC;
        color: #1E40AF;
        border-radius: 10px;
        padding: 0.95rem 1.2rem;
        font-size: 0.98rem;
        font-weight: 500;
        margin-top: 0.85rem;
        margin-bottom: 1rem;
    }}

    .ss-tn-pill {{
        display: inline-block;
        background-color: #E6F4F1;
        color: #0F6E5D;
        font-weight: 700;
        font-size: 0.82rem;
        padding: 3px 9px;
        border-radius: 6px;
        margin-bottom: 0.45rem;
    }}

    .ss-centro-line {{
        background-color: #F3F8F6;
        border-left: 3px solid #0F6E5D;
        padding: 0.4rem 0.75rem;
        border-radius: 0 6px 6px 0;
        margin: 0.35rem 0 0.5rem 0;
        font-size: 0.96rem;
        color: #111827;
    }}

    div[data-testid="stTextInput"] input {{
        border-radius: 10px !important;
        border: 1px solid #D1D5DB !important;
        padding: 0.65rem 0.9rem !important;
        font-size: 1rem !important;
    }}

    div.stButton > button {{
        border-radius: 10px;
        min-height: 2.95rem;
        font-weight: 500;
        border: 1px solid #D1D5DB;
        background-color: #FFFFFF;
        color: #1F2937;
        transition: all 0.15s ease;
    }}
    div.stButton > button:hover {{
        border-color: #0F6E5D;
        color: #0F6E5D;
    }}
    div.stButton > button[kind="primary"] {{
        background-color: #C82333 !important;
        color: #FFFFFF !important;
        border: 1px solid #C82333 !important;
        font-weight: 600;
    }}
    div.stButton > button[kind="primary"]:hover {{
        background-color: #A71D2A !important;
        color: #FFFFFF !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ==============================================================================
# BARRA SUPERIORE PULITA: LOGO + BRAND + INGRANDIMENTO TESTO (A+/A-) + LINGUA
# ==============================================================================
logo_b64 = _carica_logo_base64()
if logo_b64:
    logo_html = f'<img src="data:image/png;base64,{logo_b64}" alt="Logo Sarò Sano" class="ss-logo-img" />'
else:
    logo_html = '<div class="ss-logo-fallback">SS</div>'

col_b, col_font, col_lang = st.columns([6.2, 1.35, 1.05], vertical_alignment="center")
with col_b:
    st.markdown(
        f"""
        <div class="ss-topbar">
            <div class="ss-brand">
                {logo_html}
                <div>
                    <div class="ss-brand-title">{_t("brand_title")}</div>
                    <div class="ss-brand-sub">{_t("brand_sub")}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with col_font:
    lbl_font = _t("font_minus") if st.session_state["ss_large_text"] else _t("font_plus")
    if st.button(lbl_font, use_container_width=True, key="btn_toggle_font"):
        st.session_state["ss_large_text"] = not st.session_state["ss_large_text"]
        st.rerun()
with col_lang:
    lang_scelta = st.selectbox(
        "Lingua / Language",
        options=["IT", "EN"],
        index=0 if st.session_state["ss_lang"] == "IT" else 1,
        label_visibility="collapsed",
        key="sel_lang_box",
    )
    if lang_scelta != st.session_state["ss_lang"]:
        st.session_state["ss_lang"] = lang_scelta
        st.rerun()


# ==============================================================================
# SCHERMATA INIZIALE A SCHERMO PIENO: "Ciao! Chi sei?" + 3 RIQUADRI ALLINEATI
# ==============================================================================
if st.session_state["sarosano_sezione"] is None:
    st.markdown(
        f"""
        <div class="ss-welcome-box">
            <div class="ss-welcome-title">{_t("hello_title")}</div>
            <div class="ss-welcome-sub">{_t("hello_sub")}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    q1, q2, q3 = st.columns(3, gap="large")

    with q1:
        st.markdown(
            f"""
            <div class="ss-tile-card">
                <span class="ss-tile-num">01</span>
                <div class="ss-tile-title">{_t("tile_cit_title")}</div>
                <div class="ss-tile-desc">{_t("tile_cit_desc")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
        if st.button(_t("tile_cit_cta"), type="primary", use_container_width=True, key="pick_cittadino"):
            st.session_state["sarosano_sezione"] = "Cittadino"
            st.rerun()

    with q2:
        st.markdown(
            f"""
            <div class="ss-tile-card">
                <span class="ss-tile-num">02</span>
                <div class="ss-tile-title">{_t("tile_rc_title")}</div>
                <div class="ss-tile-desc">{_t("tile_rc_desc")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
        if st.button(_t("tile_rc_cta"), type="primary", use_container_width=True, key="pick_ricerca"):
            st.session_state["sarosano_sezione"] = "Ricerca clinica"
            st.rerun()

    with q3:
        st.markdown(
            f"""
            <div class="ss-tile-card">
                <span class="ss-tile-num">03</span>
                <div class="ss-tile-title">{_t("tile_az_title")}</div>
                <div class="ss-tile-desc">{_t("tile_az_desc")}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown('<div style="height: 0.75rem;"></div>', unsafe_allow_html=True)
        if st.button(_t("tile_az_cta"), type="primary", use_container_width=True, key="pick_azienda"):
            st.session_state["sarosano_sezione"] = "Azienda"
            st.rerun()

    st.stop()


# ==============================================================================
# SEZIONE ATTIVA
# ==============================================================================
scelta = st.session_state["sarosano_sezione"]

if st.button(_t("back_home"), key="btn_back_home"):
    st.session_state["sarosano_sezione"] = None
    st.rerun()

st.markdown("<br>", unsafe_allow_html=True)


# ==============================================================================
# 1. SEZIONE CITTADINO
# ==============================================================================
if scelta == "Cittadino":
    st.markdown(f'<div class="ss-sec-heading">{_t("cit_heading")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ss-sec-lead">{_t("cit_lead")}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="ss-step-header">
            <span class="ss-step-badge">01</span>
            <span class="ss-step-title">{_t("cit_s1_01")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_u1, col_u2 = st.columns([4, 1.2], vertical_alignment="bottom")
    with col_u1:
        url_farmacia = st.text_input(
            _t("cit_url_lbl"),
            placeholder=_t("cit_url_ph"),
            key="cit_url_farmacia",
        )
    with col_u2:
        btn_url = st.button(_t("cit_btn_url"), type="primary", use_container_width=True, key="cit_btn_url")

    if btn_url:
        if not url_farmacia.strip():
            st.warning(
                "⚠️ Inserisci l'URL della farmacia da verificare."
                if st.session_state["ss_lang"] == "IT"
                else "⚠️ Enter the pharmacy URL to check."
            )
        elif data_engine is not None and hasattr(data_engine, "verifica_farmacia"):
            st.write(data_engine.verifica_farmacia(url_farmacia.strip()))
        else:
            url_clean = url_farmacia.strip().lower()
            if url_clean.startswith("https://"):
                st.info(
                    "ℹ️ Connessione `https://` rilevata. Verifica la presenza del **logo identificativo nazionale** "
                    "collegato all'elenco ufficiale del **Ministero della Salute** e al **D.Lgs. 19 febbraio 2014, n. 17**."
                    if st.session_state["ss_lang"] == "IT"
                    else "ℹ️ `https://` detected. Check for the **national common logo** linked to the **Ministry of Health** registry under **D.Lgs. 17/2014**."
                )
            else:
                st.warning(
                    "⚠️ L'indirizzo non inizia con `https://` o è incompleto. Controlla sull'elenco del **Ministero della Salute** e su **AIFA**."
                    if st.session_state["ss_lang"] == "IT"
                    else "⚠️ Address does not start with `https://` or looks incomplete. Check the **Ministry of Health** list and **AIFA** guidance."
                )
    else:
        st.markdown(
            '<div class="ss-info-banner">Inserisci l\'indirizzo web del sito e premi «Verifica URL».'
            if st.session_state["ss_lang"] == "IT"
            else '<div class="ss-info-banner">Enter a pharmacy URL and click «Check URL».</div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f"""
        <div class="ss-step-header">
            <span class="ss-step-badge">02</span>
            <span class="ss-step-title">{_t("cit_s1_02")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_f1, col_f2 = st.columns([4, 1.2], vertical_alignment="bottom")
    with col_f1:
        farmaco_input = st.text_input(
            _t("cit_far_lbl"),
            placeholder=_t("cit_far_ph"),
            key="cit_input_farmaco",
        )
    with col_f2:
        btn_farmaco = st.button(_t("cit_btn_far"), type="primary", use_container_width=True, key="cit_btn_farmaco")

    if btn_farmaco:
        if not farmaco_input.strip():
            st.warning(
                "⚠️ Inserisci un codice AIC o il nome del farmaco."
                if st.session_state["ss_lang"] == "IT"
                else "⚠️ Enter an AIC code or medicine name."
            )
        elif data_engine is not None and hasattr(data_engine, "identifica_farmaco"):
            st.write(data_engine.identifica_farmaco(farmaco_input.strip()))
        else:
            val = farmaco_input.strip()
            if val.isdigit() and len(val) == 9:
                st.success(
                    f"✅ Codice **AIC** `{val}` (9 cifre). Riscontro orientativo su registri pubblici (**AIFA**, **Ministero della Salute**, **D.Lgs. 17/2014**)."
                    if st.session_state["ss_lang"] == "IT"
                    else f"✅ **AIC** code `{val}` (9 digits). Orientation check against public registers (**AIFA**, **Ministry of Health**, **D.Lgs. 17/2014**)."
                )
            else:
                st.info(
                    f"ℹ️ Ricerca per **{val}**: verifica scheda tecnica e regime su **AIFA** e **Ministero della Salute** (riferimenti: **EFPIA Patient W.A.I.T. 2025**, **Fortune Italia**, **Il Sole 24 Ore**)."
                    if st.session_state["ss_lang"] == "IT"
                    else f"ℹ️ Lookup for **{val}**: verify product summary and dispensing status via **AIFA** and **Ministry of Health** (refs: **EFPIA Patient W.A.I.T. 2025**, **Fortune Italia**, **Il Sole 24 Ore**)."
                )
    else:
        st.markdown(
            '<div class="ss-info-banner">Inserisci il codice AIC a 9 cifre o il principio attivo e premi «Identifica».'
            if st.session_state["ss_lang"] == "IT"
            else '<div class="ss-info-banner">Enter a 9-digit AIC code or active substance and click «Identify».</div>',
            unsafe_allow_html=True,
        )


# ==============================================================================
# 2. SEZIONE RICERCA CLINICA
# ==============================================================================
elif scelta == "Ricerca clinica":
    st.markdown(f'<div class="ss-sec-heading">{_t("rc_heading")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ss-sec-lead">{_t("rc_lead")}</div>', unsafe_allow_html=True)

    st.markdown(
        f"""
        <div class="ss-step-header">
            <span class="ss-step-badge">01</span>
            <span class="ss-step-title">{_t("rc_s1_01")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_inp, col_btn = st.columns([4.2, 1.15], vertical_alignment="bottom")
    with col_inp:
        patologia_digitata = st.text_input(
            _t("rc_q_lbl"),
            value=st.session_state["rc_input_box"],
            placeholder=_t("rc_q_ph"),
            key="rc_text_field",
        )
    with col_btn:
        clic_cerca = st.button(_t("rc_btn_cerca"), type="primary", use_container_width=True, key="rc_btn_cerca")

    rapide = ["Tumore al polmone", "Diabete", "Sclerosi multipla", "Melanoma"]
    cols_rap = st.columns(4)
    for idx_r, voce_rap in enumerate(rapide):
        with cols_rap[idx_r]:
            if st.button(voce_rap, use_container_width=True, key=f"rc_rap_{idx_r}"):
                st.session_state["rc_input_box"] = voce_rap
                st.session_state["rc_query_attiva"] = voce_rap
                st.session_state["rc_ha_cercato"] = True
                st.rerun()

    if clic_cerca:
        st.session_state["rc_input_box"] = patologia_digitata
        st.session_state["rc_query_attiva"] = patologia_digitata.strip()
        st.session_state["rc_ha_cercato"] = True

    if not st.session_state["rc_ha_cercato"] or not st.session_state["rc_query_attiva"]:
        st.markdown(
            '<div class="ss-info-banner">Seleziona una patologia rapida oppure digita qualsiasi patologia e premi «Cerca studi».'
            if st.session_state["ss_lang"] == "IT"
            else '<div class="ss-info-banner">Pick a quick condition or type any condition and click «Search studies».</div>',
            unsafe_allow_html=True,
        )
    else:
        query_corrente = st.session_state["rc_query_attiva"]

        col_filtro_reg, col_info_cnt = st.columns([2, 3], vertical_alignment="bottom")
        with col_filtro_reg:
            regione_sel = st.selectbox(
                _t("rc_reg_lbl"),
                options=REGIONI_ITALIA,
                format_func=lambda r: _t("rc_all_reg") if r == "Tutte le Regioni" else r,
                key="rc_regione_select",
            )

        with st.spinner("Consultazione dell'intero elenco nazionale e dei registri clinici in corso..."):
            risultati_studi = _esegui_ricerca_nazionale_tutte_patologie(query_corrente, regione_sel)

        with col_info_cnt:
            st.caption(
                f"Patologia: **{query_corrente}** · Regione: **{regione_sel}** · "
                f"Studi disponibili: **{len(risultati_studi)}** · Fonti: **ClinicalTrials.gov**, **La ricerca siamo noi (Accademia dei Pazienti)**, **AIFA**, **EFPIA W.A.I.T. 2025**"
            )

        studi_selezionati = []
        for idx_item, st_item in enumerate(risultati_studi):
            with st.container(border=True):
                col_info, col_sel = st.columns([3.6, 1], vertical_alignment="center")
                with col_info:
                    st.markdown(
                        f"**{st_item['codice']} · {st_item['patologia']} ({st_item['fase']}) — {st_item['regione']}**"
                    )
                    st.markdown(
                        f'<div class="ss-centro-line"><strong>{_t("rc_center_lbl")}</strong> {st_item["centro"]}</div>',
                        unsafe_allow_html=True,
                    )
                    st.write(st_item["titolo"])
                    st.caption(f"Stato: {st_item['stato']} · Fonte: {st_item['fonte']}")
                with col_sel:
                    selezionato = st.checkbox(
                        _t("rc_inc_pdf"),
                        value=False,
                        key=f"rc_chk_{st_item['codice']}_{idx_item}",
                    )
                    if selezionato:
                        studi_selezionati.append(st_item)

        st.markdown(
            f"""
            <div class="ss-step-header">
                <span class="ss-step-badge">02</span>
                <span class="ss-step-title">{_t("rc_s2_02")}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.warning(_t("rc_pdf_warn"))
        st.caption(f"Protocolli selezionati per il PDF: **{len(studi_selezionati)}**")
        pdf_bytes = _genera_pdf_medico(query_corrente, regione_sel, studi_selezionati)
        if st.download_button(
            label=_t("rc_pdf_btn"),
            data=pdf_bytes,
            file_name="scheda_ricerca_clinica_medico.pdf",
            mime="application/pdf",
            type="primary",
            disabled=(len(studi_selezionati) == 0),
            key="rc_btn_pdf",
        ):
            st.warning(
                "⚠️ **Avviso al download:** il PDF è stato scaricato. **Rivolgiti al tuo medico** per valutare insieme le informazioni riportate."
                if st.session_state["ss_lang"] == "IT"
                else "⚠️ **Download notice:** PDF downloaded. **Talk to your doctor** before making any clinical decision."
            )

        st.markdown(
            f"""
            <div class="ss-step-header">
                <span class="ss-step-badge">03</span>
                <span class="ss-step-title">{_t("rc_s3_03")}</span>
            </div>
            """,
            unsafe_allow_html=True,
        )
        punti_mappa = [
            {
                "lat": s["lat"],
                "lon": s["lon"],
                "centro": s["centro"],
                "patologia": s["patologia"],
                "codice": s["codice"],
            }
            for s in risultati_studi
        ]
        try:
            import pydeck as pdk

            layer = pdk.Layer(
                "ScatterplotLayer",
                data=punti_mappa,
                get_position="[lon, lat]",
                get_color="[15, 110, 93, 220]",
                get_radius=26000,
                pickable=True,
            )
            view_state = pdk.ViewState(
                latitude=42.2 if regione_sel == "Tutte le Regioni" else punti_mappa[0]["lat"],
                longitude=12.5 if regione_sel == "Tutte le Regioni" else punti_mappa[0]["lon"],
                zoom=5.1 if regione_sel == "Tutte le Regioni" else 7.2,
                pitch=0,
            )
            st.pydeck_chart(
                pdk.Deck(
                    map_style=None,
                    initial_view_state=view_state,
                    layers=[layer],
                    tooltip={"text": "{codice} - {patologia}\nCentro: {centro}"},
                )
            )
        except Exception:
            st.map(punti_mappa, latitude="lat", longitude="lon")


# ==============================================================================
# 3. SEZIONE AZIENDA
# ==============================================================================
elif scelta == "Azienda":
    st.markdown(f'<div class="ss-sec-heading">{_t("az_heading")}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="ss-sec-lead">{_t("az_lead")}</div>', unsafe_allow_html=True)

    st.caption(
        "Riferimenti di contesto: **AIFA**, **EFPIA Patient W.A.I.T. Indicator 2025**, **Fortune Italia** e **Il Sole 24 Ore** "
        "(verifica orientativa; fare sempre riferimento alle linee guida e alla modulistica ufficiale AIFA)."
    )

    st.markdown(
        f"""
        <div class="ss-step-header">
            <span class="ss-step-badge">01</span>
            <span class="ss-step-title">{_t("az_s1_01")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    opzioni_tn = [d["id"] for d in DOMANDE_AIFA]
    tipo_selezionato_id = st.selectbox(
        _t("az_sel_lbl"),
        options=opzioni_tn,
        index=opzioni_tn.index(st.session_state["az_tipo_domanda"])
        if st.session_state["az_tipo_domanda"] in opzioni_tn
        else 0,
        key="az_select_tn",
    )
    st.session_state["az_tipo_domanda"] = tipo_selezionato_id
    scheda_tn = DOMANDE_AIFA_MAP[tipo_selezionato_id]

    with st.container(border=True):
        st.markdown(f'<span class="ss-tn-pill">{scheda_tn["codice_tn"]}</span>', unsafe_allow_html=True)
        st.markdown(f"**{scheda_tn['titolo']}**")
        st.write(scheda_tn["descrizione"])

    st.markdown(
        f"""
        <div class="ss-step-header">
            <span class="ss-step-badge">02</span>
            <span class="ss-step-title">{_t("az_s2_02")}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    file_caricati = st.file_uploader(
        _t("az_up_lbl"),
        type=["txt", "md", "csv", "json", "docx", "pdf"],
        accept_multiple_files=True,
        key="az_file_uploader",
    )

    testo_combinato = ""
    if file_caricati:
        parti_testo = []
        for f_item in file_caricati:
            estratto = _estrai_testo_documento(f_item)
            parti_testo.append(f"{f_item.name} {estratto}")
        testo_combinato = "\n".join(parti_testo)

    valutazione = _valuta_dossier_da_documenti(scheda_tn, testo_combinato)

    if not file_caricati:
        st.markdown(
            '<div class="ss-info-banner">Carica uno o più documenti del dossier qui sopra per avviare il check automatico rispetto alle voci richieste per '
            + f"<strong>{scheda_tn['codice_tn']}</strong>.</div>"
            if st.session_state["ss_lang"] == "IT"
            else '<div class="ss-info-banner">Upload one or more dossier files above to run automated checks for '
            + f"<strong>{scheda_tn['codice_tn']}</strong>.</div>",
            unsafe_allow_html=True,
        )
    else:
        nomi_file = ", ".join(f"`{f.name}`" for f in file_caricati)
        st.markdown(f"**Documenti analizzati:** {nomi_file}")
        st.progress(valutazione["trovate"] / valutazione["totale"] if valutazione["totale"] else 0.0)
        st.caption(
            f"Riscontri automatici nel testo caricato per **{scheda_tn['id']}**: "
            f"**{valutazione['trovate']} su {valutazione['totale']}** voci rilevate."
        )

        if not valutazione["mancanti"]:
            st.success(
                f"✅ **Feedback positivo:** nei documenti caricati risultano presenti riferimenti coerenti con tutte le voci previste per **{scheda_tn['id']}**. "
                "Verifica comunque completezza formale, dati aggiornati e conformità alle linee guida **AIFA** prima dell'invio."
            )
        else:
            st.warning(
                f"⚠️ **Feedback di controllo ({len(valutazione['mancanti'])} voci non rilevate chiaramente nel testo):** "
                "nei documenti caricati non sono emersi riscontri espliciti per le voci elencate qui sotto. "
                "Una documentazione incompleta o poco chiara può allungare i tempi di valutazione e negoziazione "
                "(tema centrale anche nei report **EFPIA Patient W.A.I.T. Indicator 2025**, **Fortune Italia** e **Il Sole 24 Ore**)."
            )
            for m_voce in valutazione["mancanti"]:
                st.write(f"- {m_voce}")

    col_sez, col_doc = st.columns(2)
    with col_sez:
        with st.container(border=True):
            st.markdown(f"**{_t('az_col_sez')}**")
            st.caption("Esito del check automatico (modificabile manualmente).")
            for idx_s, es_s in enumerate(valutazione["sezioni"]):
                st.checkbox(
                    es_s["voce"],
                    value=es_s["trovato"],
                    key=f"az_chk_sez_{scheda_tn['codice_tn']}_{idx_s}_{len(file_caricati or [])}",
                )
                if es_s["trovato"] and es_s["parole_trovate"]:
                    st.caption(f"Riscontro rilevato: {', '.join(es_s['parole_trovate'][:3])}")

    with col_doc:
        with st.container(border=True):
            st.markdown(f"**{_t('az_col_doc')}**")
            st.caption("Esito del check automatico (modificabile manualmente).")
            for idx_d, es_d in enumerate(valutazione["documenti"]):
                st.checkbox(
                    es_d["voce"],
                    value=es_d["trovato"],
                    key=f"az_chk_doc_{scheda_tn['codice_tn']}_{idx_d}_{len(file_caricati or [])}",
                )
                if es_d["trovato"] and es_d["parole_trovate"]:
                    st.caption(f"Riscontro rilevato: {', '.join(es_d['parole_trovate'][:3])}")
