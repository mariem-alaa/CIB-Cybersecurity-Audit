"""CIB Egypt — Cybersecurity Audit Checklist (BINF 711).

A bilingual (EN/AR) interactive audit workspace:
    streamlit run app.py
"""
import html
import json
from datetime import date, datetime, timezone
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from i18n import (
    DOMAIN_ICON, DOMAIN_SHORT, LEVELS, SEV_COLOR, STATUS_COLOR, STATUS_ICON, STATUS_LONG,
    STATUS_SHORT, STATUSES, URG_COLOR, URG_RANK, URGENCIES, domain_label, level_label, tr, urg_label,
)

ROOT = Path(__file__).parent
ITEMS = json.loads((ROOT / 'checklist.json').read_text(encoding='utf-8'))
BY_ID = {i['id']: i for i in ITEMS}
ORDER = {i['id']: n for n, i in enumerate(ITEMS)}
DOMAINS = list(dict.fromkeys(i['section'] for i in ITEMS))

NIST_PDF = 'https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf'
NIST_HOME = 'https://www.nist.gov/cyberframework'
PCI_LIB = 'https://www.pcisecuritystandards.org/document_library/'
EXPORT_FORMAT = 'cib-audit-v2'
OUTCOMES = [STATUSES[2], STATUSES[3]]   # interview result: Met / Not met
NAV_KEYS = ['dash', 'audit', 'plan', 'refs', 'about']

st.set_page_config(page_title='CIB | Cybersecurity Audit', page_icon='🛡️', layout='wide', initial_sidebar_state='expanded')


# ─────────────────────────── state ───────────────────────────
def blank():
    return {i['id']: {
        'status': STATUSES[0], 'answer': '', 'evidence': '', 'finding': '', 'owner': '', 'target': '',
        'risk_override': '', 'remediation_selected': [], 'justification_na': '', 'steps': [], 'last_updated': '',
    } for i in ITEMS}


def validate_upload(obj):
    if not isinstance(obj, dict) or obj.get('format') not in ('cib-audit-v1', EXPORT_FORMAT) or not isinstance(obj.get('records'), dict):
        raise ValueError('File is not a supported CIB audit export.')
    rec = blank()
    for id_, v in obj['records'].items():
        if id_ not in BY_ID or not isinstance(v, dict):
            continue
        for k, default in rec[id_].items():
            if k in v and isinstance(v[k], type(default)):
                rec[id_][k] = v[k]
        if rec[id_]['status'] not in STATUSES:
            rec[id_]['status'] = STATUSES[0]
        if rec[id_]['risk_override'] not in LEVELS:
            rec[id_]['risk_override'] = ''
        if rec[id_]['target'] not in URGENCIES:
            rec[id_]['target'] = ''
        rec[id_]['remediation_selected'] = [a for a in rec[id_]['remediation_selected'] if a in BY_ID[id_]['remediate']]
        rec[id_]['steps'] = [n for n in rec[id_]['steps'] if isinstance(n, int) and 0 <= n < len(BY_ID[id_]['verify'])]
    return rec


def preloaded():
    """If filled_assessment.json sits next to app.py, every new visitor starts from that filled checklist."""
    f = ROOT / 'filled_assessment.json'
    if not f.exists():
        return None
    try:
        obj = json.loads(f.read_text(encoding='utf-8'))
        return validate_upload(obj), obj
    except (ValueError, OSError):
        return None


def init_state():
    ss = st.session_state
    if 'records' not in ss:
        pre = preloaded()
        if pre:
            ss.records, obj = pre
            ss.audit_label = str(obj.get('assessment', 'Simulated CIB assessment'))[:100]
            try:
                ss.audit_date = date.fromisoformat(str(obj.get('date'))[:10])
            except ValueError:
                pass
    ss.setdefault('records', blank())
    ss.setdefault('rev', 0)           # bumped on import/reset so widgets re-read their values
    ss.setdefault('dirty', 0)
    ss.setdefault('audit_label', 'Simulated CIB assessment')
    ss.setdefault('audit_date', date.today())
    ss.setdefault('active', ITEMS[0]['id'])
    ss.setdefault('nav', 'dash')
    ss.setdefault('lang_choice', 'English')


init_state()
lang = 'ar' if st.session_state.lang_choice == 'العربية' else 'en'
RTL = lang == 'ar'
records = st.session_state.records


def t(key, **kw):
    return tr(lang, key, **kw)


def touch(id_=None):
    st.session_state.dirty += 1
    if id_:
        st.session_state.records[id_]['last_updated'] = datetime.now(timezone.utc).isoformat(timespec='seconds')


# ─────────────────────────── item helpers ───────────────────────────
def txt(item, field):
    """Item text in the active language (falls back to English)."""
    if lang == 'ar' and field in item.get('ar', {}):
        return item['ar'][field]
    return item[field]


def severity(item, r):
    return r['risk_override'] if r['risk_override'] in LEVELS else item['risk_level']


def urgency(item, r):
    sev = severity(item, r)
    if r['target'] in URGENCIES:
        return r['target']
    base = item['urgency_level']
    if sev == 'High' and URG_RANK[base] > URG_RANK['1–2 Weeks']:
        return '1–2 Weeks'   # a confirmed High-severity gap is never left on the slow track
    return base


def status_idx(id_):
    return STATUSES.index(records[id_]['status'])


def badge(text, color, solid=False):
    style = f'background:{color};color:#fff;border-color:{color}' if solid else f'color:{color};border-color:{color}'
    return f'<span class="badge" style="{style}">{html.escape(str(text))}</span>'


def sev_badge(level):
    return badge(f"{t('risk')}: {level_label(lang, level)}", SEV_COLOR[level], solid=True)


def urg_badge(u):
    return badge(urg_label(lang, u), URG_COLOR[u])


def build_plan():
    rows = []
    for item in ITEMS:
        r = records[item['id']]
        if r['status'] != STATUSES[3]:
            continue
        sev, urg = severity(item, r), urgency(item, r)
        rows.append({
            'id': item['id'], 'domain': item['section'], 'title': item['title'], 'title_loc': txt(item, 'title'),
            'standard': item['standard'], 'severity': sev, 'urgency': urg, 'owner': r['owner'] or '',
            'finding': r['finding'], 'actions': r['remediation_selected'] or item['remediate'],
            'evidence': r['evidence'], 'question': item['question'],
        })
    rows.sort(key=lambda x: (URG_RANK[x['urgency']], LEVELS.index(x['severity']), ORDER[x['id']]))
    for n, row in enumerate(rows, 1):
        row['rank'] = n
    return rows


def counts():
    c = [0] * len(STATUSES)
    for r in records.values():
        c[STATUSES.index(r['status'])] += 1
    return c


# ─────────────────────────── styling ───────────────────────────
def inject_css():
    font = "'Cairo','Inter'" if RTL else "'Inter'"
    rtl_css = """
    [data-testid="stMain"] .block-container, [data-testid="stSidebar"] {direction: rtl; text-align: right;}
    [data-testid="stMain"] .stMarkdown, [data-testid="stMain"] label, [data-testid="stMain"] p,
    [data-testid="stSidebar"] label, [data-testid="stSidebar"] p {text-align: right;}
    [data-testid="stDataFrame"], .stAltairChart, [data-testid="stCodeBlock"] {direction: ltr;}
    textarea, input {direction: rtl; text-align: right;}
    """ if RTL else ''
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Cairo:wght@400;600;700&display=swap');
html, body, .stApp, .stMarkdown, p, label, h1, h2, h3, h4, button, input, textarea, select, [data-baseweb] {{font-family:{font},system-ui,-apple-system,'Segoe UI',sans-serif;}}
[data-testid="stIconMaterial"], span[class*="material"], .material-icons {{font-family:'Material Symbols Rounded','Material Icons' !important;}}
.block-container {{padding-top:1.2rem; max-width:1320px;}}
header[data-testid="stHeader"] {{background:transparent;}}
h1,h2,h3,h4 {{letter-spacing:-.01em; color:#0B2545;}}
[data-testid="stSidebar"] {{background:#F4F7FB; border-inline-end:1px solid #E2E8F0;}}
.hero {{background:linear-gradient(120deg,#0B2545 0%,#13315C 55%,#0E7490 100%); color:#fff; border-radius:16px;
        padding:22px 28px; margin-bottom:14px; box-shadow:0 6px 24px rgba(11,37,69,.18);}}
.hero h1 {{color:#fff; margin:0 0 4px 0; font-size:1.7rem;}}
.hero p {{color:#CFE3F3; margin:0; font-size:.93rem;}}
.kpi-row {{display:grid; grid-template-columns:repeat(6,1fr); gap:12px; margin:6px 0 18px 0;}}
.kpi {{background:#fff; border:1px solid #E2E8F0; border-radius:14px; padding:14px 16px; border-top:4px solid var(--c,#0E7490);
       box-shadow:0 1px 3px rgba(15,23,42,.06);}}
.kpi .v {{font-size:1.85rem; font-weight:700; color:#0B2545; line-height:1.1;}}
.kpi .l {{font-size:.8rem; color:#64748B; text-transform:uppercase; letter-spacing:.04em; margin-top:2px;}}
.badge {{display:inline-block; font-size:.74rem; font-weight:600; border:1.5px solid; border-radius:999px; padding:1px 10px; margin:0 6px 4px 0; white-space:nowrap;}}
.card {{background:#fff; border:1px solid #E2E8F0; border-radius:14px; padding:14px 18px; margin-bottom:10px; box-shadow:0 1px 3px rgba(15,23,42,.05);}}
.qbox {{background:#EFF6FF; border-inline-start:5px solid #1D4ED8; border-radius:10px; padding:14px 18px; margin:8px 0 12px 0; font-size:1.04rem; color:#0F172A;}}
.qbox .cap {{font-size:.74rem; text-transform:uppercase; letter-spacing:.06em; color:#1D4ED8; font-weight:700; margin-bottom:4px;}}
.refbox {{background:#F8FAFC; border:1px solid #E2E8F0; border-radius:10px; padding:12px 16px; margin-bottom:10px; font-size:.92rem;}}
.refbox .k {{color:#64748B; font-size:.75rem; text-transform:uppercase; letter-spacing:.05em;}}
.refbox blockquote {{margin:6px 0 2px 0; padding-inline-start:12px; border-inline-start:3px solid #0E7490; color:#1E293B; font-style:italic; direction:ltr; text-align:left;}}
.plan-card {{background:#fff; border:1px solid #E2E8F0; border-inline-start:6px solid var(--c); border-radius:12px; padding:12px 18px; margin-bottom:10px;}}
.plan-card .h {{font-weight:700; color:#0B2545;}}
.plan-card ul {{margin:6px 0 0 0; padding-inline-start:20px; color:#334155; font-size:.9rem;}}
.band {{font-weight:700; font-size:1.02rem; margin:18px 0 8px 0; color:#0B2545;}}
.small {{color:#64748B; font-size:.85rem;}}
.stButton>button {{border-radius:10px;}}
div[data-testid="stVerticalBlockBorderWrapper"] .stButton>button {{text-align:start; justify-content:flex-start;}}
@media (max-width:900px){{.kpi-row{{grid-template-columns:repeat(2,1fr);}}}}
{rtl_css}
</style>""", unsafe_allow_html=True)


# ─────────────────────────── sidebar ───────────────────────────
def mark_exported():
    st.session_state.dirty = 0


def do_reset():
    st.session_state.records = blank()
    st.session_state.rev += 1
    st.session_state.dirty = 0
    st.toast(t('reset_done'), icon='🧹')


def sidebar():
    with st.sidebar:
        st.radio(t('a_lang'), ['English', 'العربية'], key='lang_choice', horizontal=True)
        st.markdown(f"### 🛡️ {t('sidebar_ws')}")
        st.text_input(t('a_title'), key='audit_label')
        st.date_input(t('a_date'), key='audit_date')

        st.markdown(f"### 💾 {t('save_restore')}")
        payload = {
            'format': EXPORT_FORMAT, 'assessment': st.session_state.audit_label,
            'date': st.session_state.audit_date.isoformat(), 'exported_utc': datetime.now(timezone.utc).isoformat(),
            'records': st.session_state.records,
        }
        st.download_button(t('export_json'), data=json.dumps(payload, ensure_ascii=False, indent=2),
                           file_name='cib_audit_session.json', mime='application/json', width='stretch', on_click=mark_exported)
        n = st.session_state.dirty
        if n:
            st.caption(f'🟠 {t("unsaved", n=n)}')
        else:
            st.caption(f'🟢 {t("saved_ok")}')
        uploaded = st.file_uploader(t('restore_json'), type=['json'], key=f"uploader_{st.session_state.rev}")
        if uploaded is not None and st.button(t('import_btn'), width='stretch'):
            try:
                obj = json.loads(uploaded.getvalue())
                st.session_state.records = validate_upload(obj)
                st.session_state.audit_label = str(obj.get('assessment', st.session_state.audit_label))[:100]
                try:
                    st.session_state.audit_date = date.fromisoformat(str(obj.get('date'))[:10])
                except ValueError:
                    pass
                st.session_state.rev += 1
                st.session_state.dirty = 0
                st.toast(t('imported'), icon='✅')
                st.rerun()
            except (ValueError, UnicodeDecodeError, TypeError) as exc:
                st.error(str(exc))
        with st.expander(f"🧹 {t('reset')}"):
            st.caption(t('reset_help'))
            st.button(t('reset_btn'), on_click=do_reset, type='secondary')
        st.caption(t('persist_note'))


# ─────────────────────────── dashboard ───────────────────────────
def kpi_row(c, plan):
    assessed = c[2] + c[3] + c[4]
    high = sum(1 for r in plan if r['severity'] == 'High')
    cards = [
        (len(ITEMS), t('kpi_items'), '#0E7490'),
        (f'{round(100 * assessed / len(ITEMS))}%', t('kpi_assessed'), '#1D4ED8'),
        (c[2], t('kpi_met'), STATUS_COLOR[2]),
        (c[3], t('kpi_gaps'), STATUS_COLOR[3]),
        (high, t('kpi_high'), SEV_COLOR['High']),
        (c[0], t('kpi_remaining'), STATUS_COLOR[0]),
    ]
    st.markdown('<div class="kpi-row">' + ''.join(
        f'<div class="kpi" style="--c:{col}"><div class="v">{v}</div><div class="l">{html.escape(str(l))}</div></div>'
        for v, l, col in cards) + '</div>', unsafe_allow_html=True)
    st.progress(assessed / len(ITEMS))


def domain_stats():
    rows = []
    for d in DOMAINS:
        its = [i for i in ITEMS if i['section'] == d]
        sts = [records[i['id']]['status'] for i in its]
        rows.append({
            'domain': d, 'items': len(its), 'met': sts.count(STATUSES[2]), 'gap': sts.count(STATUSES[3]),
            'pending': sts.count(STATUSES[1]), 'na': sts.count(STATUSES[4]), 'open': sts.count(STATUSES[0]),
            'done': round(100 * (sts.count(STATUSES[2]) + sts.count(STATUSES[3]) + sts.count(STATUSES[4])) / len(its)),
        })
    return rows


def view_dashboard():
    c, plan = counts(), build_plan()
    kpi_row(c, plan)
    left, right = st.columns([3, 2], gap='large')
    ds = domain_stats()
    with left:
        st.markdown(f"#### {t('dash_progress')}")
        labels = [STATUS_SHORT[lang][k] for k in (0, 2, 3)]
        df = pd.DataFrame([
            {'domain': f"{DOMAIN_ICON[r['domain']]} {domain_label(lang, r['domain']) if RTL else DOMAIN_SHORT[r['domain']]}",
             'status': STATUS_SHORT[lang][k], 'count': r[key]}
            for r in ds for k, key in ((0, 'open'), (2, 'met'), (3, 'gap'))
        ])
        order = list(dict.fromkeys(df['domain']))
        chart = alt.Chart(df).mark_bar(cornerRadiusEnd=3, height=22).encode(
            x=alt.X('sum(count):Q', title=None, axis=alt.Axis(tickMinStep=1, grid=True)),
            y=alt.Y('domain:N', sort=order, title=None, axis=alt.Axis(labelLimit=240)),
            color=alt.Color('status:N', scale=alt.Scale(domain=labels, range=[STATUS_COLOR[k] for k in (0, 2, 3)]), legend=alt.Legend(orient='bottom', title=None)),
            tooltip=['domain', 'status', 'count'],
        ).properties(height=270)
        st.altair_chart(chart, width='stretch')
    with right:
        st.markdown(f"#### {t('dash_top')}")
        if not plan:
            st.info(t('dash_empty'))
        for row in plan[:5]:
            st.markdown(
                f'<div class="plan-card" style="--c:{SEV_COLOR[row["severity"]]}"><div class="h">#{row["rank"]} · {row["id"]} — {html.escape(row["title_loc"])}</div>'
                f'{sev_badge(row["severity"])}{urg_badge(row["urgency"])}</div>', unsafe_allow_html=True)
    st.markdown(f"#### {t('dash_domain_tbl')}")
    tbl = pd.DataFrame([{
        t('col_domain'): f"{DOMAIN_ICON[r['domain']]} {domain_label(lang, r['domain'])}", t('col_items'): r['items'],
        t('col_done'): r['done'], t('kpi_met'): r['met'], t('col_gaps'): r['gap'],
    } for r in ds])
    st.dataframe(tbl, hide_index=True, width='stretch', column_config={
        t('col_done'): st.column_config.ProgressColumn(t('col_done'), min_value=0, max_value=100, format='%d%%')})


# ─────────────────────────── audit workspace ───────────────────────────
def visible_items():
    ss = st.session_state
    domain, status_f, query, hide = ss.get('f_domain', 'ALL'), ss.get('f_status', 'ALL'), ss.get('f_search', ''), ss.get('f_hide', True)
    out = []
    for item in ITEMS:
        r = records[item['id']]
        if domain != 'ALL' and item['section'] != domain:
            continue
        if status_f != 'ALL' and r['status'] != status_f:
            continue
        if hide and status_f == 'ALL' and r['status'] == STATUSES[2]:
            continue
        if query:
            hay = ' '.join([item['id'], item['title'], item['question'], item['standard'], item['ar']['title']]).casefold()
            if query.casefold() not in hay:
                continue
        out.append(item)
    return out


def open_item(id_):
    st.session_state.active = id_


def reopen_item(id_):
    records[id_]['status'] = STATUSES[0]
    touch(id_)
    st.session_state.active = id_


def set_field(id_, field, key):
    records[id_][field] = st.session_state[key]
    touch(id_)


def set_step(id_, k, key):
    steps = set(records[id_]['steps'])
    (steps.add if st.session_state[key] else steps.discard)(k)
    records[id_]['steps'] = sorted(steps)
    touch(id_)


def set_status(id_, key):
    value = st.session_state.get(key)
    new = value if value in STATUSES else STATUSES[0]
    records[id_]['status'] = new
    touch(id_)
    if new == STATUSES[2]:
        st.toast(t('toast_done', id=id_), icon='✅')
    elif new == STATUSES[3]:
        st.toast(t('toast_gap', id=id_), icon='🚨')


def set_risk(id_, key):
    v = st.session_state[key]
    records[id_]['risk_override'] = v if v in LEVELS else ''
    touch(id_)


def set_target(id_, key):
    v = st.session_state[key]
    records[id_]['target'] = v if v in URGENCIES else ''
    touch(id_)


def set_actions(id_, key):
    records[id_]['remediation_selected'] = list(st.session_state[key])
    touch(id_)


def item_list(vis):
    st.text_input(t('f_search'), key='f_search', label_visibility='collapsed', placeholder='🔎 ' + t('f_search'))
    c1, c2 = st.columns(2)
    c1.selectbox(t('f_domain'), ['ALL'] + DOMAINS, key='f_domain',
                 format_func=lambda d: t('f_all') if d == 'ALL' else f"{DOMAIN_ICON[d]} {domain_label(lang, d)}")
    c2.selectbox(t('f_status'), ['ALL', STATUSES[0]] + OUTCOMES, key='f_status',
                 format_func=lambda s: t('f_all') if s == 'ALL' else f"{STATUS_ICON[STATUSES.index(s)]} {STATUS_LONG[lang][STATUSES.index(s)]}")
    st.toggle(t('f_hide'), value=True, key='f_hide')
    st.caption(t('list_count', a=len(vis), b=len(ITEMS)))
    with st.container(height=560, border=True):
        if not vis:
            st.caption(t('no_items'))
        last_domain = None
        for item in vis:
            if item['section'] != last_domain:
                last_domain = item['section']
                st.markdown(f"<div class='small'><b>{DOMAIN_ICON[last_domain]} {html.escape(domain_label(lang, last_domain))}</b></div>", unsafe_allow_html=True)
            idx = status_idx(item['id'])
            st.button(f"{STATUS_ICON[idx]}  {item['id']} · {txt(item, 'title')}", key=f"open_{item['id']}",
                      type='primary' if item['id'] == st.session_state.active else 'secondary',
                      on_click=open_item, args=(item['id'],), width='stretch')
    done = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[2]]
    if done:
        with st.expander(t('completed_shelf', n=len(done))):
            for item in done:
                a, b = st.columns([4, 1])
                a.markdown(f"🟢 **{item['id']}** · {txt(item, 'title')}")
                b.button(t('reopen'), key=f"reopen_{item['id']}", on_click=reopen_item, args=(item['id'],))


def neighbours(vis, id_):
    pos = ORDER[id_]
    prev = [i for i in vis if ORDER[i['id']] < pos]
    nxt = [i for i in vis if ORDER[i['id']] > pos]
    return (prev[-1]['id'] if prev else None), (nxt[0]['id'] if nxt else None)


def item_detail(vis):
    item = BY_ID.get(st.session_state.active)
    if item is None:
        st.info(t('pick_item'))
        return
    id_, rev = item['id'], st.session_state.rev
    r = records[id_]
    prev_id, next_id = neighbours(vis, id_)

    top_l, top_r = st.columns([3, 2])
    top_l.caption(t('item_of', i=ORDER[id_] + 1, n=len(ITEMS)))
    p, n = top_r.columns(2)
    p.button(t('prev'), key='btn_prev', disabled=prev_id is None, on_click=open_item, args=(prev_id,), width='stretch')
    n.button(t('next'), key='btn_next', disabled=next_id is None, on_click=open_item, args=(next_id,), width='stretch')

    idx = status_idx(id_)
    dom_text = DOMAIN_ICON[item['section']] + ' ' + domain_label(lang, item['section'])
    st.markdown(
        badge(dom_text, '#0E7490')
        + badge(item['framework'] + ' · ' + item['control_id'], '#1D4ED8')
        + badge(STATUS_ICON[idx] + ' ' + STATUS_LONG[lang][idx], STATUS_COLOR[idx], solid=True),
        unsafe_allow_html=True)
    st.markdown(f"### {id_} · {txt(item, 'title')}")

    en_q = f"<div class='small' style='direction:ltr;text-align:left;margin-top:6px'>EN: {html.escape(item['question'])}</div>" if RTL else ''
    st.markdown(f"<div class='qbox'><div class='cap'>{t('audit_q')}</div>{html.escape(txt(item, 'question'))}{en_q}</div>", unsafe_allow_html=True)

    # Standard reference box
    ref = item['ref']
    ref_html = (f"<div class='refbox'><span class='k'>{t('standard_ctrl')}</span><br><b>{html.escape(item['standard'])}</b><br>"
                f"<span class='k'>{t('nist_func') + ' → ' + t('nist_cat') if ref['outcome'] else t('pci_req')}</span> "
                + (f"{html.escape(ref['function'])} → {html.escape(ref['category'])}" if ref['outcome'] else html.escape(ref['category'])))
    if ref['outcome']:
        ref_html += f"<blockquote>“{html.escape(ref['outcome'])}”</blockquote>"
        if ref['outcome'].endswith('…'):
            ref_html += f"<div class='small'>{t('nist_trunc')}</div>"
    else:
        ref_html += f"<div class='small' style='margin-top:6px'>{t('pci_note')}</div>"
    st.markdown(ref_html + '</div>', unsafe_allow_html=True)
    b1, b2 = st.columns([1, 1])
    b1.link_button('🔗 ' + ref['link_text'], ref['url'], width='stretch')
    if ref.get('url2'):
        st.link_button('📘 ' + ref['link_text2'], ref['url2'], width='stretch')
    with b2.popover(t('explain'), width='stretch'):
        st.markdown(f"**{t('concept')}:** {item['concept']}")
        st.markdown(f"**{t('lecture')}:** {item['lecture']}")
        st.markdown(f"**{t('ta_q')}:** {item['ta_question']}")
        st.markdown(f"**{t('ta_a')}:** {item['ta_answer']}")
        if item.get('scope_note'):
            st.info(item['scope_note'])

    st.markdown(f"{sev_badge(item['risk_level'])}{urg_badge(item['urgency_level'])}", unsafe_allow_html=True)
    with st.expander(t('escalation')):
        st.markdown(f"**{t('risk')}:** {item['risk_note']}")
        st.markdown(f"**{t('urgency')}:** {item['urgency_note']}")
    st.markdown(f"**{t('why')}** — {txt(item, 'justification')}")

    # verification steps (tickable)
    st.markdown(f"##### {t('verify')}")
    ticked = set(r['steps'])
    for k, action in enumerate(item['verify']):
        key = f'step_{id_}_{k}_{rev}'
        c_box, c_txt = st.columns([1, 18], vertical_alignment='top')
        c_box.checkbox(f'{id_} step {k + 1}', value=k in ticked, key=key, label_visibility='collapsed', on_change=set_step, args=(id_, k, key))
        c_txt.markdown(action)
    st.caption(t('steps_done', a=len(r['steps']), b=len(item['verify'])))
    with st.expander(t('remediate')):
        for action in item['remediate']:
            st.markdown(f'- {action}')

    # interview outcome
    st.divider()
    st.markdown(f"#### 🎙️ {t('outcome')}")
    st.caption(t('outcome_hint'))
    skey = f'status_{id_}_{rev}'
    st.segmented_control(
        t('outcome'), OUTCOMES, key=skey, label_visibility='collapsed',
        default=r['status'] if r['status'] in OUTCOMES else None,
        format_func=lambda s: f"{STATUS_ICON[STATUSES.index(s)]} {STATUS_SHORT[lang][STATUSES.index(s)]}",
        on_change=set_status, args=(id_, skey))

    def area(field, label, height, placeholder=''):
        key = f'{field}_{id_}_{rev}'
        st.text_area(label, value=r[field], key=key, height=height, placeholder=placeholder, on_change=set_field, args=(id_, field, key))

    area('answer', t('answer'), 90)
    area('evidence', t('evidence'), 80)
    status = r['status']
    if status == STATUSES[2] and not r['evidence'].strip():
        st.warning(t('warn_ev'))
    if status == STATUSES[3]:
        area('finding', t('finding'), 90)
        c1, c2 = st.columns(2)
        rk = f'risk_{id_}_{rev}'
        c1.selectbox(t('sev_actual'), [''] + LEVELS, index=([''] + LEVELS).index(r['risk_override']), key=rk,
                     format_func=lambda v: f"{t('sev_use')} ({level_label(lang, item['risk_level'])})" if v == '' else level_label(lang, v),
                     on_change=set_risk, args=(id_, rk))
        tk = f'target_{id_}_{rev}'
        c2.selectbox(t('target'), [''] + URGENCIES, index=([''] + URGENCIES).index(r['target']), key=tk,
                     format_func=lambda v: f"{t('target_use')} ({urg_label(lang, urgency(item, {**r, 'target': ''}))})" if v == '' else urg_label(lang, v),
                     on_change=set_target, args=(id_, tk))
        ak = f'actions_{id_}_{rev}'
        st.multiselect(t('actions_sel'), item['remediate'], default=r['remediation_selected'], key=ak, on_change=set_actions, args=(id_, ak))
        area('owner', t('owner'), 68)
    elif status == STATUSES[4]:
        area('justification_na', t('na_why'), 80)
        if not r['justification_na'].strip():
            st.warning(t('warn_na'))


def view_audit():
    vis = visible_items()
    left, right = st.columns([5, 8], gap='large')
    with left:
        item_list(vis)
    with right:
        item_detail(vis)


# ─────────────────────────── action plan & exports ───────────────────────────
def plan_markdown(plan):
    ss = st.session_state
    lines = [f'# {ss.audit_label}', f'Assessment date: {ss.audit_date.isoformat()}', '', '## Prioritized unresolved action items', '']
    for row in plan:
        lines += [f"### {row['rank']}. {row['id']} — {row['title']}",
                  f"- Standard: {row['standard']}", f"- Severity: {row['severity']}  |  Urgency: {row['urgency']}",
                  f"- Owner: {row['owner'] or 'Unassigned'}", f"- Finding: {row['finding'] or '(details pending)'}",
                  '- Actions:'] + [f'  - {a}' for a in row['actions']] + ['']
    return '\n'.join(lines)


def plan_html(plan):
    ss, c = st.session_state, counts()
    e = html.escape
    pending = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[1]]
    na = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[4]]
    met = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[2]]
    body = []
    for u in URGENCIES:
        grp = [r for r in plan if r['urgency'] == u]
        if not grp:
            continue
        body.append(f'<h2>{e(u)} <span class="n">({len(grp)})</span></h2>')
        for r in grp:
            acts = ''.join(f'<li>{e(a)}</li>' for a in r['actions'])
            body.append(
                f'<div class="item {r["severity"].lower()}"><div class="t"><b>#{r["rank"]} · {e(r["id"])}</b> — {e(r["title"])}'
                f'<span class="sev {r["severity"].lower()}">{r["severity"]}</span></div>'
                f'<div class="m">{e(r["standard"])} · Owner: {e(r["owner"] or "Unassigned")}</div>'
                f'<p><b>Finding:</b> {e(r["finding"] or "(details pending)")}</p><ul>{acts}</ul></div>')
    if not plan:
        body.append('<p>No confirmed gaps recorded.</p>')

    def simple_list(title, its, extra):
        if not its:
            return ''
        return f'<h2>{title} <span class="n">({len(its)})</span></h2><ul>' + ''.join(
            f'<li><b>{e(i["id"])}</b> — {e(i["title"])}: {e(extra(records[i["id"]]))}</li>' for i in its) + '</ul>'
    css = ('body{font-family:Inter,Segoe UI,Arial,sans-serif;max-width:900px;margin:30px auto;color:#0F172A;line-height:1.45}'
           'h1{color:#0B2545;margin-bottom:0}h2{color:#0B2545;border-bottom:2px solid #E2E8F0;padding-bottom:4px;margin-top:28px}'
           '.n{color:#64748B;font-weight:400}.sum{display:flex;gap:10px;margin:14px 0}.sum div{flex:1;border:1px solid #E2E8F0;border-radius:10px;padding:10px;text-align:center}'
           '.sum b{display:block;font-size:1.5rem}.item{border:1px solid #E2E8F0;border-left:6px solid #B45309;border-radius:8px;padding:10px 14px;margin:10px 0;page-break-inside:avoid}'
           '.item.high{border-left-color:#B91C1C}.item.low{border-left-color:#1D4ED8}.m{color:#64748B;font-size:.85rem}'
           '.sev{float:right;font-size:.75rem;font-weight:700;color:#fff;border-radius:99px;padding:1px 10px;background:#C2410C}.sev.high{background:#B91C1C}.sev.low{background:#1D4ED8}'
           '@media print{body{margin:0}}')
    summary = (f'<div class="sum"><div><b>{len(ITEMS)}</b>Items</div><div><b>{c[2]}</b>Met</div><div><b>{c[3]}</b>Gaps</div>'
               f'<div><b>{sum(1 for r in plan if r["severity"] == "High")}</b>High severity</div><div><b>{c[1]}</b>Pending</div></div>')
    return (f'<!doctype html><html><head><meta charset="utf-8"><title>{e(ss.audit_label)}</title><style>{css}</style></head><body>'
            f'<h1>{e(ss.audit_label)}</h1><div class="m">Assessment date: {ss.audit_date.isoformat()} · Standards: NIST CSF 2.0, PCI DSS v4.0.1 · Academic simulation (BINF 711)</div>'
            f'{summary}<h1 style="font-size:1.3rem;margin-top:22px">Prioritized unresolved action items</h1>{"".join(body)}'
            + simple_list('Pending verification', pending, lambda r: r['evidence'] or 'evidence not yet recorded')
            + simple_list('Not applicable', na, lambda r: r['justification_na'] or 'no justification recorded')
            + simple_list('Verified as met', met, lambda r: r['evidence'] or 'no evidence note')
            + '</body></html>')


def view_plan():
    plan = build_plan()
    st.markdown(f"### {t('plan_title')}")
    st.caption(t('plan_sub'))
    if not plan:
        st.info(t('plan_empty'))
    for u in URGENCIES:
        grp = [r for r in plan if r['urgency'] == u]
        if not grp:
            continue
        st.markdown(f"<div class='band'>{badge(urg_label(lang, u), URG_COLOR[u], solid=True)} &nbsp;{len(grp)}</div>", unsafe_allow_html=True)
        for r in grp:
            acts = ''.join(f'<li>{html.escape(a)}</li>' for a in r['actions'])
            st.markdown(
                f'<div class="plan-card" style="--c:{SEV_COLOR[r["severity"]]}"><div class="h">#{r["rank"]} · {r["id"]} — {html.escape(r["title_loc"])}</div>'
                f'{sev_badge(r["severity"])}{badge(r["standard"], "#1D4ED8")}{badge(t("col_owner") + ": " + (r["owner"] or t("unassigned")), "#475569")}'
                f'<div class="small" style="margin-top:4px"><b>{t("col_finding")}:</b> {html.escape(r["finding"] or "—")}</div><ul>{acts}</ul></div>',
                unsafe_allow_html=True)
    pending = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[1]]
    if pending:
        with st.expander(t('pending_pending', n=len(pending))):
            for i in pending:
                st.write(f"**{i['id']} — {txt(i, 'title')}** · {records[i['id']]['evidence'] or '—'}")
    na = [i for i in ITEMS if records[i['id']]['status'] == STATUSES[4]]
    if na:
        with st.expander(t('na_list', n=len(na))):
            for i in na:
                st.write(f"**{i['id']} — {txt(i, 'title')}** · {records[i['id']]['justification_na'] or '—'}")
    if plan:
        st.divider()
        df = pd.DataFrame([{
            t('col_rank'): r['rank'], t('col_id'): r['id'], t('col_domain'): r['domain'], t('col_control'): r['title'],
            t('col_standard'): r['standard'], t('col_sev'): r['severity'], t('col_urg'): r['urgency'],
            t('col_owner'): r['owner'] or 'Unassigned', t('col_finding'): r['finding'], t('col_actions'): '\n'.join(r['actions']),
        } for r in plan])
        with st.expander('📄 Table view'):
            st.dataframe(df, hide_index=True, width='stretch')
        a, b, c = st.columns(3)
        a.download_button(t('dl_csv'), df.to_csv(index=False).encode('utf-8-sig'), 'cib_unresolved_actions.csv', 'text/csv', width='stretch')
        b.download_button(t('dl_md'), plan_markdown(plan), 'cib_unresolved_actions.md', 'text/markdown', width='stretch')
        c.download_button(t('dl_html'), plan_html(plan), 'cib_audit_report.html', 'text/html', width='stretch')
        st.caption(t('dl_html_hint'))


# ─────────────────────────── standards & about ───────────────────────────
def view_refs():
    st.markdown(f"### {t('refs_title')}")
    st.caption(t('refs_sub'))
    df = pd.DataFrame([{
        'ID': i['id'], t('col_domain'): domain_label(lang, i['section']), t('col_control'): txt(i, 'title'),
        t('framework'): i['framework'], 'Control': i['control_id'], t('nist_cat'): f"{i['ref']['function']} → {i['ref']['category']}",
        'Link': i['ref']['url'],
    } for i in ITEMS])
    st.dataframe(df, hide_index=True, width='stretch', height=420,
                 column_config={'Link': st.column_config.LinkColumn('Official source', display_text='open ↗')})
    st.markdown(f"#### {t('refs_links')}")
    st.markdown(f'- [NIST Cybersecurity Framework 2.0 (CSWP 29, PDF)]({NIST_PDF}) · [NIST CSF landing page]({NIST_HOME})\n'
                f'- [PCI SSC document library]({PCI_LIB}) — PCI DSS v4.0.1 (free registration to download)')
    st.markdown(f"#### {t('refs_rules')}")
    st.markdown('Section · Standard & Control · Audit Question · Associated Action Items · Risk / Severity · Urgency · Justification — '
                'all seven fields appear on every item. At least 32 items across the six functional domains.')
    st.info('NIST CSF outcomes describe *what* to achieve, not how; they are not implementation mandates. '
            'PCI DSS items apply only to in-scope system components (the CDE and connected systems) — always confirm scope first.')


def view_about():
    st.markdown(f"### {t('about_title')}")
    st.markdown("""
**What it is.** An interactive audit checklist for a simulated assessment of CIB Egypt's retail digital banking, built for the BINF 711 cybersecurity audit project.
It holds **32 items in 6 functional domains**, each mapped to a NIST CSF 2.0 subcategory or a PCI DSS v4.0.1 requirement.

**How to use it in the TA session**
1. **Audit workspace** → pick an item, read the audit question aloud, tick the verification steps as the client answers.
2. Choose the outcome: 🟢 Met · 🔴 Not met. Met items move to the *Completed* shelf (hidden by default).
3. For a gap: describe it, confirm severity and the agreed remediation window, pick actions, name an owner.
4. **Action plan** → the prioritized list (urgency first, then severity). Download CSV / Markdown / printable HTML.
5. **Export JSON** before closing the tab; import it to continue.

**Prioritization logic.** Urgency band (agreed window, else the proposed one) → severity (High › Medium › Low) → checklist order.
A confirmed *High* gap is never left on the 1–3 months track: it is raised to *1–2 Weeks* unless you set a window yourself.

**Verification vs. remediation.** Verification steps are what you do during the interview; remediation actions apply only if a gap is confirmed.

**Limits.** Session-only storage (export JSON). Arabic covers titles, audit questions, justifications and the interface; action-item text and standards quotes stay in English.
No real audit of CIB was performed; all findings come from your role-play.
""")


# ─────────────────────────── main ───────────────────────────
inject_css()
sidebar()
st.markdown(f"<div class='hero'><h1>🛡️ {html.escape(t('app_title'))}</h1><p>{html.escape(t('app_sub'))}</p></div>", unsafe_allow_html=True)

nav = st.segmented_control('nav', NAV_KEYS, key='nav_ctl', default=st.session_state.nav, label_visibility='collapsed',
                           format_func=lambda k: t('nav_' + k))
if nav:
    st.session_state.nav = nav
{'dash': view_dashboard, 'audit': view_audit, 'plan': view_plan, 'refs': view_refs, 'about': view_about}[st.session_state.nav]()
