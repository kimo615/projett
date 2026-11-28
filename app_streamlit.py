"""Interface Web Streamlit de démonstration — Projet Intégrateur MAINTiDOC."""

import streamlit as st
from PIL import Image

from src.orchestrator import approve_and_submit_ticket, maintidoc_graph

st.set_page_config(page_title="MAINTiDOC — Assistant Maintenance", layout="wide")
st.title("MAINTiDOC — Assistant Documentaire Multimodal & Agentique")
st.caption("RAG Multimodal · Sorties structurées Pydantic · Orchestration LangGraph · Serveur MCP · Human-in-the-Loop")

with st.sidebar:
    st.header("Contexte Technicien")
    technician = st.text_input("Technicien habilité", value="Youness Mezzaoui")
    equipment_id = st.selectbox("Équipement", ["CMP-450", "PX-200"])
    uploaded_photo = st.file_uploader("Photo du panneau / voyant (optionnel)", type=["png", "jpg", "jpeg"])
    image_note = st.text_input("Observation visuelle (VLM)", value="voyant orange clignotant" if uploaded_photo else "")
    if uploaded_photo:
        st.image(Image.open(uploaded_photo), caption="Photo fournie par le technicien", use_container_width=True)

question = st.text_area(
    "Demande du technicien :",
    value="Voici une photo du panneau de commande. Que signifie ce voyant orange ? Consulte les dernières interventions et prépare un ticket si nécessaire.",
    height=90,
)

if st.button("Analyser la demande (RAG + MCP)", type="primary"):
    result = maintidoc_graph.invoke({
        "equipment_id": equipment_id,
        "question": question,
        "has_image": uploaded_photo is not None,
        "image_note": image_note,
        "citations": [],
        "history": [],
        "open_tickets": [],
        "response": {},
    })
    st.session_state["last_result"] = result

if "last_result" in st.session_state:
    res = st.session_state["last_result"]
    diag = res["response"]

    col1, col2 = st.columns([2, 1])
    with col1:
        st.subheader("Réponse sourcée")
        st.markdown(diag["answer"])
        st.metric("Indice de confiance", f"{int(diag['confidence'] * 100)}%")

        if diag.get("citations"):
            st.subheader("Sources vérifiables")
            for idx, c in enumerate(diag["citations"], start=1):
                st.info(f"**[S{idx}] {c['document']} — Page {c['page']}**\n\n{c['extrait']}")

    with col2:
        st.subheader("Historique MCP (`get_equipment_history`)")
        for h in res["history"]:
            st.write(f"- **{h['date']}** ({h['technicien']}) : {h['action']}")

        st.subheader("Tickets ouverts (`get_open_tickets`)")
        if res["open_tickets"]:
            for t in res["open_tickets"]:
                st.write(f"- `{t['ticket_id']}` : {t['title']}")
        else:
            st.write("Aucun ticket ouvert.")

    draft = diag.get("ticket_draft")
    if draft:
        st.subheader("Validation humaine requise — Brouillon de ticket")
        st.warning("Workflow interrompu (Human-in-the-Loop) : aucun ticket n'est créé sans votre approbation explicite.")
        st.json(draft)
        if st.button("Approuver et créer le ticket via MCP"):
            created = approve_and_submit_ticket(draft, approver=technician)
            st.success(f"Ticket créé : `{created['ticket_id']}` (token : `{created['approval_token']}`)")
            st.json(created)
