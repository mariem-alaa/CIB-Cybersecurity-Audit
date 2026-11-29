"""CIB Egypt BINF 711 simulated audit checklist. Run: streamlit run app.py."""
import io
import json
from datetime import date, datetime, timezone
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
ITEMS = json.loads((ROOT / 'checklist.json').read_text(encoding='utf-8'))
BY_ID = {i['id']: i for i in ITEMS}
DOMAINS = list(dict.fromkeys(i['section'] for i in ITEMS))
STATUSES = ['Not assessed', 'Pending evidence', 'Completed — evidence verified', 'Unresolved — gap confirmed', 'Not applicable — justified']
NIST = 'https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf'
PCI = 'https://www.pcisecuritystandards.org/document_library/'
DEFAULT_OWNER = ''

st.set_page_config(page_title='CIB | Cybersecurity Audit', page_icon='🔐', layout='wide', initial_sidebar_state='expanded')
st.markdown('''<style>
.block-container{padding-top:1.7rem;max-width:1250px}
h1,h2,h3{letter-spacing:-.02em}
.metric-card{border:1px solid #d9e2eb;border-radius:12px;padding:12px}
.smallnote{color:#657387;font-size:.89rem}
</style>''', unsafe_allow_html=True)

def blank():
    return {i['id']: {'status':'Not assessed', 'answer':'', 'evidence':'', 'finding':'', 'owner':'', 'due_date':'', 'risk_override':'Use proposed severity', 'remediation_selected':[], 'justification_na':'', 'last_updated':''} for i in ITEMS}

def validate_upload(obj):
    if not isinstance(obj,dict) or obj.get('format')!='cib-audit-v1' or not isinstance(obj.get('records'),dict):
        raise ValueError('File is not a supported CIB audit export.')
    rec=blank()
    for id_,v in obj['records'].items():
        if id_ not in BY_ID or not isinstance(v,dict):continue
        for k in rec[id_]:
            if k in v and isinstance(v[k],type(rec[id_][k])):
                rec[id_][k]=v[k]
        if rec[id_]['status'] not in STATUSES:rec[id_]['status']='Not assessed'
    return rec

if 'records' not in st.session_state:st.session_state.records=blank()
if 'audit_label' not in st.session_state:st.session_state.audit_label='Simulated CIB assessment'
if 'audit_date' not in st.session_state:st.session_state.audit_date=date.today().isoformat()
if 'filter_domain' not in st.session_state:st.session_state.filter_domain='All domains'

st.title('🔐 CIB Cybersecurity Audit Checklist')
st.caption('BINF 711 · Simulated assessment of retail digital banking and supporting IT · No verified findings about CIB')

with st.sidebar:
    st.header('Audit workspace')
    st.session_state.audit_label=st.text_input('Assessment title',st.session_state.audit_label)
    st.session_state.audit_date=st.text_input('Assessment date (YYYY-MM-DD)',st.session_state.audit_date)
    st.warning('Academic simulation only. Do not upload real bank data, confidential evidence, passwords or customer information.')
    st.subheader('Save / restore')
    payload={'format':'cib-audit-v1','assessment':st.session_state.audit_label,'date':st.session_state.audit_date,'exported_utc':datetime.now(timezone.utc).isoformat(),'records':st.session_state.records}
    st.download_button('⬇️ Export audit JSON',data=json.dumps(payload,ensure_ascii=False,indent=2),file_name='cib_audit_session.json',mime='application/json',use_container_width=True)
    uploaded=st.file_uploader('Restore a previous JSON export',type=['json'],key='importer')
    if uploaded is not None and st.button('Import saved assessment',use_container_width=True):
        try:
            obj=json.loads(uploaded.getvalue())
            st.session_state.records=validate_upload(obj)
            st.session_state.audit_label=str(obj.get('assessment',st.session_state.audit_label))[:100]
            st.session_state.audit_date=str(obj.get('date',st.session_state.audit_date))[:20]
            st.success('Assessment imported.')
            st.rerun()
        except (ValueError,UnicodeDecodeError,TypeError) as exc:st.error(str(exc))
    with st.expander('Reset assessment'):
        st.caption('Clears unsaved entries from this browser session.')
        if st.button('Clear all answers and findings'):
            st.session_state.records=blank();st.rerun()
    st.caption('Persistence: per-browser session only. Export JSON regularly. Uploaded JSON can restore your work; this demo does not provide a shared multi-user database.')

records=st.session_state.records
status_counts={s:sum(r['status']==s for r in records.values()) for s in STATUSES}
col1,col2,col3,col4=st.columns(4)
col1.metric('Checklist items',len(ITEMS))
col2.metric('Verified completed',status_counts[STATUSES[2]])
col3.metric('Open findings',status_counts[STATUSES[3]])
col4.metric('Pending evidence',status_counts[STATUSES[1]])
st.progress((status_counts[STATUSES[2]]+status_counts[STATUSES[3]]+status_counts[STATUSES[4]])/len(ITEMS),text='Assessed / resolved / classified items')

tab_audit,tab_report,tab_sources=st.tabs(['📋 Conduct the audit','🚨 Prioritized unresolved report','📚 References & guidance'])

with tab_audit:
    a,b,c=st.columns([2.1,1.5,1.1])
    domain=a.selectbox('Functional domain',['All domains']+DOMAINS,key='filter_domain')
    state_filter=b.selectbox('Audit status',['All statuses']+STATUSES)
    hide_completed=c.checkbox('Hide completed',value=True)
    query=st.text_input('Search by item ID, topic, question or standard',placeholder='e.g. PCI 8.4.2, backups, IR-03')
    visible=[]
    for item in ITEMS:
        r=records[item['id']]
        if domain!='All domains' and item['section']!=domain:continue
        if state_filter!='All statuses' and r['status']!=state_filter:continue
        if hide_completed and r['status']==STATUSES[2]:continue
        if query and query.casefold() not in ' '.join([item['id'],item['title'],item['question'],item['standard']]).casefold():continue
        visible.append(item)
    st.caption(f'Showing {len(visible)} of {len(ITEMS)} items · Completed items can be restored by unchecking Hide completed')
    for item in visible:
        id_=item['id'];r=records[id_]
        with st.expander(f"{id_} · {item['title']}   |   {r['status']}",expanded=False):
            st.caption(f"**Section:** {item['section']}  ·  **Standard & Control:** {item['standard']}")
            st.markdown(f"**Audit question:** {item['question']}")
            url=PCI if 'PCI DSS' in item['standard'] else NIST
            st.link_button('Read official primary standard',url)
            with st.popover('💡 Explanation & TA preparation'):
                st.markdown(f"**Concept:** {item['concept']}")
                st.markdown(f"**Lecture link:** {item['lecture']}")
                st.markdown(f"**Possible TA question:** {item['ta_question']}")
                st.markdown(f"**Suggested answer:** {item['ta_answer']}")
                if item.get('scope_note'):st.info(item['scope_note'])
            st.markdown('**Associated Action Items — A. Verification during audit**')
            for action in item['verify']:st.markdown(f'- {action}')
            st.markdown('**Associated Action Items — B. Conditional remediation (only if gap confirmed)**')
            for action in item['remediate']:st.markdown(f'- {action}')
            x,y=st.columns(2)
            with x:
                st.markdown(f"**Proposed risk / severity:** {item['risk']}")
                st.markdown(f"**Proposed urgency:** {item['urgency']}")
            with y:
                st.markdown(f"**Justification:** {item['justification']}")
            st.divider()
            st.markdown('#### Interview outcome')
            newstatus=st.selectbox('Audit status',STATUSES,index=STATUSES.index(r['status']),key=f'{id_}_status')
            r['status']=newstatus
            r['answer']=st.text_area('Client answer / interview notes',value=r['answer'],key=f'{id_}_answer',height=90,placeholder='Summarize client response; avoid real confidential data')
            r['evidence']=st.text_area('Evidence reviewed or still needed',value=r['evidence'],key=f'{id_}_evidence',height=75,placeholder='Use document titles or safe references; not sensitive files')
            if newstatus==STATUSES[3]:
                r['finding']=st.text_area('Confirmed gap / outstanding issue',value=r['finding'],key=f'{id_}_finding',height=90,placeholder='State precisely what was not satisfied and how verified')
                r['risk_override']=st.selectbox('Actual finding severity',['Use proposed severity','Low','Medium','High'],index=['Use proposed severity','Low','Medium','High'].index(r.get('risk_override','Use proposed severity')),key=f'{id_}_risk')
                r['remediation_selected']=st.multiselect('Actions to put in unresolved report',options=item['remediate'],default=[v for v in r['remediation_selected'] if v in item['remediate']],key=f'{id_}_actions')
                r['owner']=st.text_input('Action owner / responsible role',value=r['owner'],key=f'{id_}_owner',placeholder='e.g. Network Security Team')
                r['due_date']=st.text_input('Target date or agreed timeline',value=r['due_date'],key=f'{id_}_due',placeholder='e.g. Within 1–2 weeks')
            elif newstatus==STATUSES[4]:
                r['justification_na']=st.text_area('Why is this control not applicable?',value=r['justification_na'],key=f'{id_}_na')
                if not r['justification_na'].strip():st.warning('Record a scope-based reason before relying on Not applicable.')
            elif newstatus==STATUSES[2] and not r['evidence'].strip():
                st.warning('Completed requires evidence verification: record supporting evidence before relying on this status.')
            st.caption('Entries are held in the current session until you export JSON. Mark Completed only with adequate verification; mark Unresolved only when a gap is supported by evidence.')

with tab_report:
    st.subheader('Outstanding action items — prioritized')
    st.caption('Only confirmed unresolved findings appear here; pending evidence is tracked separately. Severity and urgency are proposed until the auditor records the actual assessed priority.')
    def severity(item,r):
        if r['risk_override'] in ['Low','Medium','High']:return r['risk_override']
        return 'High' if item['risk'].lstrip().lower().startswith('high') else ('Medium' if item['risk'].lstrip().lower().startswith('medium') else 'Low')
    def urgency_order(item,r):
        t=(r.get('due_date') or item['urgency']).lower()
        if 'immediate' in t:return 0
        if '1–2 week' in t or '1-2 week' in t:return 1
        if '1–3 month' in t or '1-3 month' in t:return 2
        return 3
    rows=[]
    for item in ITEMS:
        r=records[item['id']]
        if r['status']!=STATUSES[3]:continue
        rows.append({'ID':item['id'],'Domain':item['section'],'Control':item['title'],'Standard':item['standard'],'Severity':severity(item,r),'Proposed urgency':item['urgency'],'Agreed target':r['due_date'] or 'Not assigned','Action owner':r['owner'] or 'Unassigned','Finding':r['finding'] or '(Finding details pending)','Remediation actions':'\n'.join(r['remediation_selected']) or '\n'.join(item['remediate']),'Evidence notes':r['evidence'],'Question':item['question']})
    rank={'High':0,'Medium':1,'Low':2}
    rows.sort(key=lambda r:(0 if 'immediate' in (r['Agreed target']+' '+r['Proposed urgency']).lower() else 1 if ('1–2 week' in r['Agreed target'] or '1-2 week' in r['Agreed target'] or '1–2 week' in r['Proposed urgency']) else 2,rank.get(r['Severity'],3),r['ID']))
    st.metric('Confirmed unresolved items',len(rows))
    if rows:
        df=pd.DataFrame(rows)
        st.dataframe(df,use_container_width=True,hide_index=True)
        st.download_button('⬇️ Download prioritized actions (CSV)',df.to_csv(index=False).encode('utf-8-sig'),file_name='cib_unresolved_actions.csv',mime='text/csv')
        lines=[f"# {st.session_state.audit_label}",f"Assessment date: {st.session_state.audit_date}","## Prioritized unresolved actions",'']
        for j,r in enumerate(rows,1):
            lines += [f"### {j}. {r['ID']} — {r['Control']}",f"- Standard: {r['Standard']}",f"- Severity: {r['Severity']}",f"- Proposed urgency: {r['Proposed urgency']}",f"- Target: {r['Agreed target']}",f"- Owner: {r['Action owner']}",f"- Finding: {r['Finding']}",f"- Actions: {r['Remediation actions'].replace(chr(10), '; ')}",'']
        st.download_button('⬇️ Download report (Markdown)','\n'.join(lines),file_name='cib_unresolved_actions.md',mime='text/markdown')
    else:st.info('No confirmed unresolved findings recorded. This does not establish that CIB is compliant; continue assessing and collecting evidence.')
    pending=[i for i in ITEMS if records[i['id']]['status']==STATUSES[1]]
    if pending:
        with st.expander(f'⏳ Pending verification ({len(pending)})'):
            for i in pending:st.write(f"**{i['id']} — {i['title']}** · {records[i['id']]['evidence'] or 'Evidence not yet recorded'}")

with tab_sources:
    st.subheader('Primary standards and project rules')
    st.markdown(f'- [NIST Cybersecurity Framework 2.0, CSWP 29]({NIST}) — Appendix A identifies the NIST subcategories used in the checklist.')
    st.markdown(f'- [PCI DSS official document library]({PCI}) — use v4.0.1 and its applicability/testing notes for AC-01, AC-05, AC-07 and AV-04.')
    st.markdown('- **BINF 711 guideline §2.4:** Section; Standard & Control; Audit Question; Associated Action Items; Risk / Severity; Urgency; Justification.')
    st.markdown('- **Associated Action Items:** verification steps are used to assess compliance; conditional remediation steps become actionable only if an applicable gap is confirmed.')
    st.markdown('- **Risk and urgency:** values included in the source Word document are proposed. Adjust to the evidence and include only outstanding actions in the final report.')
    st.warning('Never treat client statements as automatically verified. Check applicability, collect non-sensitive evidence descriptions, and document why a control is completed or not applicable.')
    st.info('The bilingual 2.5% bonus is NOT implemented in this version: the checklist text remains English. The real-time hide-completed and clarifications features are included.')
