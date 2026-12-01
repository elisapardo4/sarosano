"""
Modulo "Primo Invio" — Area Azienda (Fasi 1–5 complete).
Allineato al design system editoriale di Sarò Sano (verde petrolio #136F63, serif, badge 01-04).
"""

import streamlit as st
from checklist import genera_checklist_dinamica, GLOSSARIO_SIGLE
from pratica_demo import PRATICA_ALFA1, stato_voci_alfa1
import percorso


def _init_state() -> None:
    percorso.init_stato()
    defaults = {
        "pi_tipologia": "Nuovo principio attivo",
        "pi_jca": "Non applicabile",
        "pi_innovativita": "No",
        "pi_demo_attiva": False,
        "pi_controllo_eseguito": False,
        "pi_stati_voci": {},
        "pi_corrette": {},
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def _carica_esempio_alfa1() -> None:
    """Carica la pratica fittizia Alfa-1 e imposta gli stati delle voci con le 3 anomalie."""
    st.session_state["pi_tipologia"] = PRATICA_ALFA1["tipologia_negoziale"]
    st.session_state["pi_jca"] = PRATICA_ALFA1["stato_jca"]
    st.session_state["pi_innovativita"] = PRATICA_ALFA1["richiesta_innovativita"]
    st.session_state["pi_demo_attiva"] = True
    st.session_state["pi_controllo_eseguito"] = False
    st.session_state["pi_corrette"] = {}

    sezioni = genera_checklist_dinamica(
        tipologia_negoziale=st.session_state["pi_tipologia"],
        stato_jca=st.session_state["pi_jca"],
        richiesta_innovativita=(st.session_state["pi_innovativita"] == "Sì"),
    )
    tutti_id = [v["id"] for s in sezioni for v in s["voci"]]
    st.session_state["pi_stati_voci"] = stato_voci_alfa1(tutti_id)


def _inject_css() -> None:
    st.markdown(
        """
        <style>
        .pi-title-serif {
            font-family: 'Merriweather', Georgia, serif;
            font-size: 1.85rem;
            font-weight: 700;
            color: #136F63;
            margin: 0.2rem 0 0.2rem 0;
        }
        .pi-subtitle {
            color: #4B5563;
            font-size: 0.98rem;
            margin-bottom: 1rem;
        }
        .pi-perimeter-card {
            background-color: #F4F9F8;
            border: 1px solid #B7DDD6;
            border-left: 4px solid #136F63;
            border-radius: 10px;
            padding: 0.9rem 1.15rem;
            margin-bottom: 1.1rem;
            color: #1A2421;
            font-size: 0.93rem;
        }
        .pi-step-row {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            margin: 1.2rem 0 0.7rem 0;
        }
        .pi-step-num {
            background-color: #E6F4F1;
            color: #136F63;
            font-weight: 700;
            font-size: 0.85rem;
            padding: 4px 9px;
            border-radius: 6px;
        }
        .pi-step-text {
            font-weight: 700;
            font-size: 1.08rem;
            color: #111827;
        }
        .pi-share-tag {
            display: inline-block;
            background-color: #E6F4F1;
            color: #136F63;
            border: 1px solid #99D5C9;
            border-radius: 6px;
            padding: 2px 9px;
            font-size: 0.82rem;
            font-weight: 700;
            margin-bottom: 0.45rem;
        }
        .pi-kpi-card {
            background: linear-gradient(135deg, #16302B 0%, #234E46 100%);
            color: #FFFFFF;
            border-radius: 12px;
            padding: 1rem 1.2rem;
            text-align: center;
            margin: 0.6rem 0 0.9rem 0;
        }
        .pi-kpi-card .num {
            font-family: 'Merriweather', Georgia, serif;
            font-size: 1.65rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .pi-kpi-card .cap {
            font-size: 0.9rem;
            color: #D1EAE4;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _stato_effettivo_voce(voce_id: str) -> str:
    if st.session_state["pi_corrette"].get(voce_id, False):
        return "completa"
    return st.session_state["pi_stati_voci"].get(voce_id, "da_verificare")


def _badge_stato_voce(stato: str) -> str:
    if stato == "completa":
        return "✅ Completa"
    if stato == "da_completare":
        return "⚠️ Da completare"
    if stato == "mancante":
        return "❌ Mancante"
    return "🔍 [DA VERIFICARE]"


def render() -> None:
    """Renderizza il modulo Primo Invio nello stile editoriale Sarò Sano."""
    _init_state()
    _inject_css()

    st.markdown('<div class="pi-title-serif">Primo Invio — il dossier completo al primo invio</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="pi-subtitle">Controllo preventivo di completezza formale prima del deposito presso l\'Agenzia Italiana del Farmaco (AIFA). Ogni errore evitato è tempo restituito ai pazienti.</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="pi-perimeter-card">
            <strong>ℹ️ Cosa NON fa questo strumento:</strong>
            <ul style="margin: 0.35rem 0 0 0; padding-left: 1.15rem;">
                <li><strong>Non comunica con AIFA:</strong> l'invio reale avviene sul portale e-Dossier AIFA. Qui si simula.</li>
                <li><strong>Non valuta efficacia, sicurezza o valore del farmaco e non prevede l'esito:</strong> decide AIFA e la Commissione Scientifica ed Economica (CSE).</li>
                <li><strong>Non tocca prezzi:</strong> la proposta economica si verifica solo come presente/assente, mai cifre.</li>
                <li><strong>Non accorcia la valutazione né la negoziazione:</strong> elimina il tempo perso per errori evitabili.</li>
            </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_btn, col_info = st.columns([1.25, 2.3], vertical_alignment="center")
    with col_btn:
        if st.button("📋 Usa la pratica di esempio Alfa-1", use_container_width=True):
            _carica_esempio_alfa1()
            st.rerun()
    with col_info:
        if st.session_state["pi_demo_attiva"]:
            st.success(
                f"✅ **{PRATICA_ALFA1['richiedente']}** · **{PRATICA_ALFA1['medicinale']}** — "
                f"{PRATICA_ALFA1['area_terapeutica']} · {PRATICA_ALFA1['stato_europeo']}."
            )
        else:
            st.caption("Seleziona le condizioni della pratica oppure carica l'esempio sintetico Alfa-1.")

    # 01 Condizioni
    st.markdown(
        """
        <div class="pi-step-row">
            <span class="pi-step-num">01</span>
            <span class="pi-step-text">Condizioni della pratica</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        opz_tip = ["Nuovo principio attivo", "Estensione di indicazione", "Altro"]
        tip = st.selectbox(
            "Tipologia negoziale",
            options=opz_tip,
            index=opz_tip.index(st.session_state["pi_tipologia"]),
            key="pi_sel_tipologia",
        )
        st.session_state["pi_tipologia"] = tip

    with c2:
        opz_jca = ["Non applicabile", "In corso", "Adottata"]
        jca = st.selectbox(
            "Stato valutazione clinica congiunta europea (JCA)",
            options=opz_jca,
            index=opz_jca.index(st.session_state["pi_jca"]),
            key="pi_sel_jca",
        )
        st.session_state["pi_jca"] = jca

    with c3:
        opz_inn = ["No", "Sì"]
        inn = st.selectbox(
            "Richiesta di innovatività",
            options=opz_inn,
            index=opz_inn.index(st.session_state["pi_innovativita"]),
            key="pi_sel_innovativita",
        )
        st.session_state["pi_innovativita"] = inn

    sezioni = genera_checklist_dinamica(
        tipologia_negoziale=st.session_state["pi_tipologia"],
        stato_jca=st.session_state["pi_jca"],
        richiesta_innovativita=(st.session_state["pi_innovativita"] == "Sì"),
    )

    sezioni_complete = 0
    anomalie = []

    for sez in sezioni:
        stati_sez = [_stato_effettivo_voce(v["id"]) for v in sez["voci"]]
        if all(s == "completa" for s in stati_sez):
            sezioni_complete += 1
        for v in sez["voci"]:
            stato_v = _stato_effettivo_voce(v["id"])
            if stato_v in ("mancante", "da_completare"):
                descrizione_mancanza = PRATICA_ALFA1["note_anomalie"].get(v["id"], v["testo"])
                anomalie.append(
                    {
                        "sezione": f"Sezione {sez['codice']} — {sez['titolo']}",
                        "id": v["id"],
                        "stato": stato_v,
                        "cosa_manca": descrizione_mancanza,
                        "come_correggere": v["come_correggere"],
                        "riferimento": v["riferimento"],
                    }
                )

    # 02 Sezioni A-G
    st.markdown(
        """
        <div class="pi-step-row">
            <span class="pi-step-num">02</span>
            <span class="pi-step-text">Sezioni del dossier (A–G) e valutazione progressiva</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.session_state["pi_demo_attiva"]:
        st.caption(f"Riepilogo attuale: **{sezioni_complete} sezioni su {len(sezioni)} complete**")

    st.info(
        "🔄 **Pronto per la valutazione progressiva:** quando AIFA valuta i dati man mano che arrivano "
        "(valutazione progressiva, decisa caso per caso), conta avere ogni sezione completa al primo colpo. "
        "Supporto interno, non un canale con AIFA."
    )

    for sez in sezioni:
        stati_sez = [_stato_effettivo_voce(v["id"]) for v in sez["voci"]]
        if all(s == "completa" for s in stati_sez):
            stato_sez_label = "✅ Completa"
            pronta_condividere = True
        elif any(s == "mancante" for s in stati_sez):
            stato_sez_label = "❌ Mancante"
            pronta_condividere = False
        elif any(s == "da_completare" for s in stati_sez):
            stato_sez_label = "⚠️ Da completare"
            pronta_condividere = False
        else:
            stato_sez_label = "🔍 [DA VERIFICARE]"
            pronta_condividere = False

        with st.expander(
            f"Sezione {sez['codice']} — {sez['titolo']}  ·  {stato_sez_label}",
            expanded=False,
        ):
            if pronta_condividere:
                st.markdown('<span class="pi-share-tag">Pronta da condividere</span>', unsafe_allow_html=True)
            st.write(sez["spiegazione"])
            for v in sez["voci"]:
                sv = _stato_effettivo_voce(v["id"])
                st.markdown(
                    f"- **{_badge_stato_voce(sv)}** · **{v['id']}**: {v['testo']}  \n"
                    f"  *Riferimento: {v['riferimento']}*"
                )

    # 03 Controllo preventivo
    st.markdown(
        """
        <div class="pi-step-row">
            <span class="pi-step-num">03</span>
            <span class="pi-step-text">Controllo preventivo e lista unica delle anomalie</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("🔎 Controlla il dossier", type="primary", use_container_width=True):
        st.session_state["pi_controllo_eseguito"] = True

    if st.session_state["pi_controllo_eseguito"]:
        if not st.session_state["pi_demo_attiva"] and not st.session_state["pi_stati_voci"]:
            st.warning("⚠️ Carica prima **Usa la pratica di esempio Alfa-1** per eseguire il controllo.")
        elif len(anomalie) > 0:
            st.warning(f"⚠️ **{len(anomalie)} cose da sistemare prima dell'invio**")
            for item in anomalie:
                with st.container(border=True):
                    col_txt, col_chk = st.columns([3.4, 1], vertical_alignment="center")
                    with col_txt:
                        icona_item = "❌ Mancante" if item["stato"] == "mancante" else "⚠️ Da completare"
                        st.markdown(f"**{item['sezione']}** · Voce **{item['id']}** ({icona_item})")
                        st.markdown(f"- **Cosa manca:** {item['cosa_manca']}")
                        st.markdown(f"- **Come correggere:** {item['come_correggere']}")
                        st.caption(f"Riferimento: {item['riferimento']}")
                    with col_chk:
                        corretta = st.checkbox(
                            "Corretta",
                            value=st.session_state["pi_corrette"].get(item["id"], False),
                            key=f"chk_corr_{item['id']}",
                        )
                        if corretta != st.session_state["pi_corrette"].get(item["id"], False):
                            st.session_state["pi_corrette"][item["id"]] = corretta
                            st.rerun()
        else:
            st.success("✅ **Dossier pronto per l'invio su e-Dossier**")
            col_invio, col_reset = st.columns([2, 1])
            with col_invio:
                if st.button("Segna come inviato (simulazione)", type="primary", use_container_width=True):
                    percorso.avanza_tappa(1, 2)
                    st.rerun()
            with col_reset:
                if st.button("Ripristina esempio", use_container_width=True):
                    percorso.reset_percorso()
                    st.session_state["pi_corrette"] = {}
                    st.rerun()

            if percorso.tappa_corrente() >= 2:
                st.info(
                    "ℹ️ **Nell'area cittadino il percorso di Alfa-1 ora risulta: in valutazione da AIFA.**"
                )

    # 04 Tempo guadagnato
    st.markdown(
        """
        <div class="pi-step-row">
            <span class="pi-step-num">04</span>
            <span class="pi-step-text">Il tempo guadagnato (simulazione illustrativa)</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    col_sim, col_dati = st.columns([1.6, 1])

    with col_sim:
        s1, s2 = st.columns(2)
        with s1:
            attesa_richiesta = st.slider(
                "Attesa prima della richiesta di integrazione (gg)",
                min_value=5,
                max_value=60,
                value=20,
                step=1,
            )
            preparazione_int = st.slider(
                "Preparazione integrazioni (gg)",
                min_value=1,
                max_value=30,
                value=7,
                step=1,
            )
        with s2:
            richieste_evitate = st.slider(
                "Richieste di integrazione evitate",
                min_value=1,
                max_value=3,
                value=1,
                step=1,
            )
            tempo_controllo = st.slider(
                "Controllo preventivo e correzione (gg)",
                min_value=1,
                max_value=10,
                value=2,
                step=1,
            )

        giorni_senza = (attesa_richiesta + preparazione_int) * richieste_evitate
        giorni_con = tempo_controllo
        giorni_evitati = max(0, giorni_senza - giorni_con)

        st.markdown(
            f"""
            <div class="pi-kpi-card">
                <div class="num">{giorni_evitati} giorni</div>
                <div class="cap">Giorni di attesa evitati in questa simulazione</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown(
            f"**Senza controllo preventivo ({giorni_senza} gg):** invio → attesa richiesta ({attesa_richiesta} gg) → preparazione integrazioni ({preparazione_int} gg) × {richieste_evitate} → nuovo invio"
        )
        st.progress(1.0)

        ratio_con = min(1.0, max(0.05, giorni_con / max(1, giorni_senza)))
        st.markdown(
            f"**Con controllo preventivo ({giorni_con} gg):** controllo e correzione ({tempo_controllo} gg) → invio completo"
        )
        st.progress(ratio_con)

        st.caption("Ipotesi modificabili: illustra il meccanismo, non stima l'impatto reale.")

    with col_dati:
        with st.container(border=True):
            st.markdown("**Dati ufficiali di contesto**")
            st.markdown(
                "- **Verifica amministrativa AIFA:** mediana **6 gg**, media **22 gg**, massimo **237 gg** *(Rapporto AIFA procedure prezzo e rimborso, apr 2024 – dic 2025)*."
            )
            st.markdown(
                "- **Accesso medio (EMA → disponibilità):** **393 gg** in Italia vs **158 gg** in Germania *(EFPIA Patients W.A.I.T. 2025)*."
            )
            st.markdown(
                "- **Linee guida:** Determinazione AIFA DTS n. 88/2025 (in vigore dal 1° aprile 2026)."
            )

    with st.expander("📖 Glossario sigle (AIFA, SSN, EMA, AIC, HTA, JCA, CSE)", expanded=False):
        for sigla, desc in GLOSSARIO_SIGLE.items():
            st.markdown(f"- **{sigla}**: {desc}")


if __name__ == "__main__":
    st.set_page_config(page_title="Primo Invio — Area Azienda", layout="wide")
    render()
