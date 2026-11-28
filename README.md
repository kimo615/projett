# Projet Intégrateur — MAINTiDOC (IA Générative Multimodale et Agentique)

**Module :** IA Générative Multi Modale (5 IADADA — EMSI)  
**Encadrant :** Pr. Mohamed YOUSSFI  
**Étudiant :** Youness Mezzaoui

## Présentation générale
**MAINTiDOC** est un assistant documentaire multimodal et agentique destiné aux techniciens de maintenance. Il exploite des manuels techniques, des schémas et des photographies pour :
1. Produire des **réponses sourcées et structurées** (Pydantic : citations vérifiables, niveau de confiance, incertitudes).
2. Consulter l'**historique des interventions** et les tickets ouverts d'un équipement via un **serveur MCP** (`get_equipment_history`, `get_open_tickets`).
3. Préparer un **brouillon de ticket de maintenance** et interrompre le workflow (**Human-in-the-Loop**) afin d'exiger une **validation humaine explicite** avant la création effective (`create_ticket` avec `approval_token` et contrôle d'idempotence).

> **Sécurité :** Le système ne pilote aucun équipement industriel et ne remplace pas un technicien habilité.

## Architecture (4 étapes de la feuille de route)
* **Étape 1 (Socle documentaire & RAG)** : `src/rag_multimodal.py` + `data/manuel_maintenance_px200.md` + API `src/api.py` (FastAPI) + `app_streamlit.py`.
* **Étape 2 (Multimodalité & sorties structurées)** : `src/schemas.py` (modèles Pydantic `DiagnosticResponse`, `TicketDraft`) + analyse d'images/photos de panneaux de commande.
* **Étape 3 (Orchestration LangGraph & MCP)** : `src/mcp_maintenance_server.py` (serveur MCP exposant les 3 outils imposés avec idempotence) + `src/orchestrator.py` (graphe LangGraph avec interruption Human-in-the-Loop).
* **Étape 4 (Sécurité & Déploiement)** : authentification par rôle/token dans FastAPI + `docker-compose.yml`.

## Scénario de démonstration rapide (pour le contrôle)
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app_streamlit.py
```
1. Dans l'interface Streamlit, sélectionnez l'équipement **`CMP-450`** (ou **`PX-200`**).
2. Chargez une photo du panneau de commande (optionnel) et posez la question :  
   *« Voici une photo du panneau de commande. Que signifie ce voyant orange ? Consulte les dernières interventions et prépare un ticket si nécessaire. »*
3. Montrez au professeur :
   * la **réponse sourcée** (document + page + citation exacte),
   * l'**historique MCP** consulté automatiquement (`get_equipment_history` + `get_open_tickets`),
   * le **brouillon de ticket** bloqué en attente de **validation humaine**, puis cliquez sur **« Approuver et créer le ticket (MCP) »** pour démontrer l'idempotence et le token d'approbation.
