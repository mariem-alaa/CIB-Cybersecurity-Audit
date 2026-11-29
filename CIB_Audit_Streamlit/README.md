# CIB Egypt — Cybersecurity Audit Checklist (Academic Simulation)

A Streamlit app containing all **32 checklist items**, transferred directly from `CIB_Cybersecurity_Audit_32_Items_Reviewed.docx`, covering six domains. Includes the seven required BINF 711 fields, verification steps, conditional remediation, TA preparation, evidence/answer capture, hide-completed behavior and prioritized unresolved action export.

## Run locally

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

Streamlit will display a local browser URL. Complete the simulated interview by selecting outcomes and recording evidence descriptions. Export the assessment JSON regularly. Import the JSON later to restore your records. Export the prioritized findings as CSV or Markdown.

## Deploy online (needed for course submission)

1. Create a GitHub repository containing `app.py`, `checklist.json`, and `requirements.txt` (and optionally this README).
2. Visit [Streamlit Community Cloud](https://share.streamlit.io/) and sign in with GitHub.
3. Choose **Create app**, select your GitHub repository and branch, and set the entry point to `app.py`.
4. Deploy and test the resulting public or authorized app URL from another browser before the TA session.
5. Keep a backup JSON export and test restoring it. Ask all four students to rehearse their assigned questions.

[Official Streamlit deployment instructions](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)

## Limitations / safeguards

- **Not deployed automatically.** You must publish it through GitHub / Streamlit Community Cloud, and verify accessibility at grading.
- **Not durable shared storage.** Session entries are browser-session-specific. Export JSON before closing or redeploying. Multi-user synchronized collaboration would require a separate persistent database/authentication design.
- **Academic simulation only.** Do not enter real customer information, passwords, sensitive configuration secrets or confidential bank evidence.
- **English content only.** Bilingual bonus is not implemented.
- **No actual CIB audit performed.** All checklist risks and remediation targets are provisional until the TA role-play verifies evidence.
- **No automatic compliance decisions.** Completed should be selected only after evidence verification; Not applicable needs scope justification.
- **Source controls:** NIST CSF 2.0 outcomes are not implementation mandates. PCI DSS items must be assessed using official v4.0.1 scope and applicability rules.

## Files

- `app.py` — Streamlit application.
- `checklist.json` — exact 32-item content from reviewed Word document, including all seven mandatory fields and TA study notes.
- `requirements.txt` — dependencies.
- `README.md` — usage and deployment.
