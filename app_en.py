"""
Odity Madagascar – Performance dashboard + Balanced Scorecard (English version)
Streamlit app based on the assignment "Company presentation and dashboard proposal".

Run:  streamlit run app_en.py
Actual values are ILLUSTRATIVE EXAMPLES (see §3.5 and §3.6) and targets are hypotheses (§3.4).
"""
from datetime import date
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
st.set_page_config(page_title='Odity Madagascar · Performance', page_icon='📊', layout='wide')
GREEN, ORANGE, RED = ('#2e9e5b', '#f0a030', '#d64545')
COLOR = {'Green': GREEN, 'Orange': ORANGE, 'Red': RED}
ICON = {'Green': '🟢', 'Orange': '🟠', 'Red': '🔴'}
SEVERITY = {'Red': 0, 'Orange': 1, 'Green': 2}
SCORE = {'Green': 1.0, 'Orange': 0.5, 'Red': 0.0}
AXES = {'Financial': dict(question='Is the site profitable and growing?', objectif='Control profitability and support growth'), 'Operational': dict(question='Are contacts handled on time and efficiently?', objectif='Meet contractual service-level commitments'), 'Quality & customer': dict(question='Are end customers and brands satisfied?', objectif='Deliver exceptional quality'), 'HR & CSR': dict(question='Are teams stable, trained and engaged?', objectif='Recruit, train, retain and deliver on the CSR commitment')}
KPIS = [dict(code='F1', axe='Financial', nom='Revenue growth', unite='%', dec=1, mode='higher', cible=8, cible_txt='+8 %', g=8, o=5, gauge=(-5, 15), ex=6.0, v0=8.5, formule='(Revenue − revenue same period last year) / revenue same period last year', source='Billing, accounting', freq='Monthly', resp='Site director', seuils=('≥ target', 'Gap ≤ 3 points', 'Gap > 3 points')), dict(code='F2', axe='Financial', nom='Operating margin by program', unite='%', dec=1, mode='higher', cible=12, cible_txt='12 %', g=12, o=11, gauge=(6, 16), ex=11.2, v0=12.4, formule='(Billing − direct costs) / billing', source='Cost accounting', freq='Monthly', resp='Finance manager', seuils=('≥ target', 'Gap ≤ 1 point', 'Gap > 1 point')), dict(code='F3', axe='Financial', nom='Cost per handled contact (index)', unite='idx', dec=0, mode='lower', cible=100, cible_txt='100', g=100, o=105, gauge=(90, 115), ex=104, v0=99, formule='Program costs / handled contacts', source='Accounting, telephony', freq='Monthly', resp='Operations manager', seuils=('≤ 100', '101 to 105', '> 105')), dict(code='O1', axe='Operational', nom='Service level', unite='%', dec=1, mode='higher', cible=80, cible_txt='80 %', g=80, o=70, gauge=(50, 100), ex=83.0, v0=82.0, formule='Calls answered within 20 s / calls received', source='Telephony', freq='Daily', resp='Supervisor', seuils=('≥ 80 %', '70 to 80 %', '< 70 %')), dict(code='O2', axe='Operational', nom='Abandonment rate', unite='%', dec=1, mode='lower', strict=True, cible=5, cible_txt='< 5 %', g=5, o=8, gauge=(0, 15), ex=6.2, v0=4.5, formule='Abandoned calls / calls received', source='Telephony', freq='Daily', resp='Supervisor', seuils=('< 5 %', '5 to 8 %', '> 8 %')), dict(code='O3', axe='Operational', nom='Average handling time (AHT)', unite='s', dec=0, mode='lower', cible=300, cible_txt='300 s', g=300, o=330, gauge=(250, 400), ex=318, v0=305, formule='Total handling time / handled contacts', source='Telephony, CRM', freq='Daily', resp='Team leader', seuils=('≤ target', 'Up to +10 %', '> +10 %')), dict(code='O4', axe='Operational', nom='Occupancy rate', unite='%', dec=1, mode='range', cible=None, cible_txt='75 to 85 %', g_lo=75, g_hi=85, o_lo=70, o_hi=90, gauge=(50, 100), ex=88.0, v0=80.0, formule='(Talk time + after-call work) / logged-in time', source='Telephony, planning', freq='Daily', resp='Supervisor', seuils=('75 to 85 %', '70 to 75 % or 85 to 90 %', '< 70 % or > 90 %')), dict(code='Q1', axe='Quality & customer', nom='Quality score', unite='%', dec=1, mode='higher', cible=85, cible_txt='85 %', g=85, o=80, gauge=(60, 100), ex=87.0, v0=86.0, formule='Average of monitoring and audit scores', source='Audit scorecards', freq='Weekly', resp='Quality manager', seuils=('≥ 85 %', '80 to 85 %', '< 80 %')), dict(code='Q2', axe='Quality & customer', nom='Customer satisfaction (CSAT)', unite='%', dec=1, mode='higher', cible=85, cible_txt='85 %', g=85, o=80, gauge=(60, 100), ex=83.0, v0=86.5, formule='Customers rating 4 or 5 out of 5 / customers who responded', source='Post-contact surveys', freq='Weekly', resp='Quality manager', seuils=('≥ 85 %', '80 to 85 %', '< 80 %')), dict(code='Q3', axe='Quality & customer', nom='First-contact resolution', unite='%', dec=1, mode='higher', cible=75, cible_txt='75 %', g=75, o=70, gauge=(50, 100), ex=78.0, v0=76.0, formule='Contacts resolved without callback / handled contacts', source='CRM', freq='Weekly', resp='Operations manager', seuils=('≥ 75 %', '70 to 75 %', '< 70 %')), dict(code='Q4', axe='Quality & customer', nom='Client brand satisfaction', unite='/10', dec=1, mode='higher', cible=8, cible_txt='8 / 10', g=8, o=7, gauge=(5, 10), ex=8.4, v0=8.2, formule='Average score from account reviews', source='Account reviews', freq='Quarterly', resp='Account director', seuils=('≥ 8', '7 to 8', '< 7')), dict(code='R1', axe='HR & CSR', nom='Absenteeism rate', unite='%', dec=1, mode='lower', strict=True, cible=8, cible_txt='< 8 %', g=8, o=10, gauge=(0, 15), ex=9.1, v0=7.2, formule='Absence hours / scheduled hours', source='Planning, payroll', freq='Monthly', resp='HR manager', seuils=('< 8 %', '8 to 10 %', '> 10 %')), dict(code='R2', axe='HR & CSR', nom='Attrition rate (monthly)', unite='%', dec=1, mode='lower', strict=True, cible=3, cible_txt='< 3 %', g=3, o=4, gauge=(0, 8), ex=4.3, v0=2.6, formule='Departures in period / average headcount', source='SIRH', freq='Monthly', resp='HR manager', seuils=('< 3 %', '3 to 4 %', '> 4 %')), dict(code='R3', axe='HR & CSR', nom='Ramp-up at 8 weeks', unite='%', dec=1, mode='higher', cible=85, cible_txt='85 %', g=85, o=75, gauge=(60, 100), ex=80.0, v0=86.0, formule='New agents autonomous at 8 weeks / new agents trained', source='Training, quality', freq='Monthly', resp='Training manager', seuils=('≥ 85 %', '75 to 85 %', '< 75 %')), dict(code='R4', axe='HR & CSR', nom='CSR plan completion', unite='%', dec=1, mode='higher', cible=100, cible_txt='100 %', g=100, o=80, gauge=(60, 100), ex=90.0, v0=95.0, formule='CSR actions completed / actions planned', source='CSR tracking', freq='Quarterly', resp='CSR manager', seuils=('100 %', '80 to 99 %', '< 80 %'))]
K = {k['code']: k for k in KPIS}
CODES = [k['code'] for k in KPIS]
ACTIONS = [dict(action='Retention plan (career paths, recognition, exit interviews)', probleme='Attrition and absenteeism', resp='HR manager', delai='3 months', kpi='R1, R2', axe='HR & CSR'), dict(action='Early hiring and schedule adjustments to volume forecasts', probleme='Overload and abandoned calls', resp='Operations and planning manager', delai='1 month', kpi='O1, O2, O4', axe='Operational'), dict(action='Enhanced mentoring and coaching of new agents by quality auditors', probleme='Slow ramp-up', resp='Training and quality', delai='2 months', kpi='R3, O3, Q2', axe='HR & CSR'), dict(action='Targeted call monitoring and coaching on handling time and satisfaction', probleme='AHT and CSAT', resp='Team leaders', delai='1 month', kpi='O3, Q2', axe='Quality & customer'), dict(action='Cost review by program and discussion of contract terms', probleme='Margin and cost per contact', resp='Management and finance', delai='1 quarter', kpi='F2, F3', axe='Financial'), dict(action='Detailed CSR plan schedule with milestones', probleme='CSR delay', resp='CSR manager', delai='1 quarter', kpi='R4', axe='HR & CSR')]
MONTHS = ['Dec 2025', 'Jan 2026', 'Feb 2026', 'Mar 2026', 'Apr 2026', 'May 2026', 'Jun 2026', 'Jul 2026', 'Aug 2026', 'Sep 2026', 'Oct 2026', 'Nov 2026']

def statut(k, v):
    m = k['mode']
    if m == 'higher':
        return 'Green' if v >= k['g'] else 'Orange' if v >= k['o'] else 'Red'
    if m == 'lower':
        ok = v < k['g'] if k.get('strict') else v <= k['g']
        return 'Green' if ok else 'Orange' if v <= k['o'] else 'Red'
    if k['g_lo'] <= v <= k['g_hi']:
        return 'Green'
    return 'Orange' if k['o_lo'] <= v <= k['o_hi'] else 'Red'

def ecart(k, v):
    if k['mode'] == 'range':
        return 0.0 if k['g_lo'] <= v <= k['g_hi'] else v - k['g_hi'] if v > k['g_hi'] else v - k['g_lo']
    return v - k['cible']

def num(v, dec):
    return f'{v:.{dec}f}'

def fmt(v, k):
    suffix = {'%': ' %', 's': ' s', 'idx': '', '/10': ' / 10'}[k['unite']]
    return num(v, k['dec']) + suffix

def fmt_ecart(k, v):
    e = ecart(k, v)
    suffix = {'%': ' pts', 's': ' s', 'idx': '', '/10': ''}[k['unite']]
    sign = '+' if e > 0 else '−' if e < 0 else '±'
    return f'{sign}{num(abs(e), k['dec'])}{suffix}'

def make_history():
    rng = np.random.default_rng(42)
    data = {}
    for k in KPIS:
        lo, hi = k['gauge']
        s = np.linspace(k['v0'], k['ex'], len(MONTHS)) + rng.normal(0, (hi - lo) * 0.008, len(MONTHS))
        s[-1] = k['ex']
        data[k['code']] = np.round(s, k['dec'])
    return pd.DataFrame(data, index=MONTHS)
if 'hist' not in st.session_state:
    st.session_state.hist = make_history()
if 'comments' not in st.session_state:
    st.session_state.comments = {}

def current(month):
    """Actual values of the selected month and the previous month."""
    h = st.session_state.hist
    i = list(h.index).index(month)
    cur = h.iloc[i]
    prev = h.iloc[i - 1] if i > 0 else None
    return (cur, prev)

def card(k, v, prev=None):
    s = statut(k, v)
    delta = ''
    if prev is not None:
        d = v - prev[k['code']]
        arrow = '▲' if d > 0 else '▼' if d < 0 else '■'
        delta = f' · {arrow} {num(abs(d), k['dec'])} vs prev. month'
    st.markdown(f'<div style="border-left:6px solid {COLOR[s]};padding:10px 14px;border-radius:6px;\n        background:rgba(128,128,128,0.08);margin-bottom:10px">\n        <div style="font-size:12px;opacity:.75">{k['code']} · {k['nom']}</div>\n        <div style="font-size:28px;font-weight:700;line-height:1.2">{fmt(v, k)}</div>\n        <div style="font-size:12px;opacity:.85">Target: {k['cible_txt']} · {ICON[s]} {s}{delta}</div>\n        </div>', unsafe_allow_html=True)

def gauge(k, v, key):
    lo, hi = k['gauge']
    m = k['mode']
    if m == 'higher':
        steps = [(lo, k['o'], RED), (k['o'], k['g'], ORANGE), (k['g'], hi, GREEN)]
    elif m == 'lower':
        steps = [(lo, k['g'], GREEN), (k['g'], k['o'], ORANGE), (k['o'], hi, RED)]
    else:
        steps = [(lo, k['o_lo'], RED), (k['o_lo'], k['g_lo'], ORANGE), (k['g_lo'], k['g_hi'], GREEN), (k['g_hi'], k['o_hi'], ORANGE), (k['o_hi'], hi, RED)]
    suffix = {'%': ' %', 's': ' s', 'idx': '', '/10': ''}[k['unite']]
    gauge_cfg = dict(axis=dict(range=[lo, hi]), bar=dict(color='#3b6fb6', thickness=0.28), steps=[dict(range=[a, b], color=c) for a, b, c in steps])
    if k['cible'] is not None:
        gauge_cfg['threshold'] = dict(line=dict(color='#888', width=3), thickness=0.85, value=k['cible'])
    fig = go.Figure(go.Indicator(mode='gauge+number', value=v, number=dict(suffix=suffix, valueformat=f'.{k['dec']}f', font=dict(size=30)), title=dict(text=f'<b>{k['code']}</b> · {k['nom']}', font=dict(size=13)), gauge=gauge_cfg))
    fig.update_layout(height=215, margin=dict(l=25, r=25, t=60, b=10), paper_bgcolor='rgba(0,0,0,0)', separators='.,')
    st.plotly_chart(fig, width='stretch', key=key)

def trend(code, month, key, height=280):
    k = K[code]
    h = st.session_state.hist
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(h.index), y=h[code], mode='lines+markers', name=k['nom'], line=dict(color='#3b6fb6', width=2)))
    v = h.loc[month, code]
    fig.add_trace(go.Scatter(x=[month], y=[v], mode='markers', showlegend=False, marker=dict(size=14, color=COLOR[statut(k, v)], line=dict(width=2, color='white'))))
    if k['cible'] is not None:
        fig.add_hline(y=k['cible'], line_dash='dash', line_color='#888', annotation_text=f'Target {k['cible_txt']}')
    else:
        fig.add_hrect(y0=k['g_lo'], y1=k['g_hi'], fillcolor=GREEN, opacity=0.12, line_width=0)
    fig.update_layout(title=f'{code} · {k['nom']}', height=height, margin=dict(l=10, r=10, t=45, b=10), showlegend=False, paper_bgcolor='rgba(0,0,0,0)', separators='.,')
    st.plotly_chart(fig, width='stretch', key=key)

def table(codes, cur):
    rows = []
    for c in codes:
        k = K[c]
        v = cur[c]
        s = statut(k, v)
        rows.append({'Code': c, 'KPI': k['nom'], 'Target': k['cible_txt'], 'Actual': fmt(v, k), 'Gap': fmt_ecart(k, v), 'Status': f'{ICON[s]} {s}'})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')

def vigilance(codes, cur):
    bad = [(statut(K[c], cur[c]), c) for c in codes if statut(K[c], cur[c]) != 'Green']
    bad.sort(key=lambda t: SEVERITY[t[0]])
    if not bad:
        st.success('All indicators in this view are on target.')
        return
    for s, c in bad:
        k = K[c]
        msg = f'{ICON[s]} **{c} · {k['nom']}** : {fmt(cur[c], k)} (target {k['cible_txt']}, gap {fmt_ecart(k, cur[c])})'
        (st.error if s == 'Red' else st.warning)(msg)

def axe_score(axe, cur):
    codes = [k['code'] for k in KPIS if k['axe'] == axe]
    return 100 * np.mean([SCORE[statut(K[c], cur[c])] for c in codes])

def tdb_page(title, axes, month, cur, prev, who, rythme):
    st.header(title)
    st.caption(f'Audience: {who} · Reading rhythm: {rythme} · Period: {month}')
    codes = [k['code'] for k in KPIS if k['axe'] in axes]
    table(codes, cur)
    st.subheader('Gauges')
    for i in range(0, len(codes), 3):
        cols = st.columns(3)
        for col, c in zip(cols, codes[i:i + 3]):
            with col:
                gauge(K[c], cur[c], key=f'g_{title}_{c}')
    st.subheader('12-month trend')
    choix = st.selectbox('Indicator', codes, format_func=lambda c: f'{c} · {K[c]['nom']}', key=f'sel_{title}')
    trend(choix, month, key=f't_{title}_{choix}')
    st.subheader('Watch points')
    vigilance(codes, cur)
st.sidebar.title('📊 Odity Madagascar')
st.sidebar.caption('Performance dashboard · Balanced Scorecard')
PAGES = ['Summary', 'Financial & Operational Dashboard', 'Quality & HR Dashboard', 'Balanced Scorecard', 'Cross-reading & action plan', 'KPI sheets', 'Data']
page = st.sidebar.radio('Navigation', PAGES, key='page')
months = list(st.session_state.hist.index)
month = st.sidebar.selectbox('Period', months, index=len(months) - 1)
cur, prev = current(month)
st.sidebar.divider()
st.sidebar.caption('⚠️ Illustrative actual values and hypothetical targets (§3.4 to §3.6). Replace them with real data in the Data tab.')
if page == 'Summary':
    st.title('Summary · Antananarivo site')
    st.caption(f'Period: {month} · Scope: site · Updated: {date.today().strftime('%m/%d/%Y')}')
    statuts = {c: statut(K[c], cur[c]) for c in CODES}
    n = {s: sum((1 for v in statuts.values() if v == s)) for s in COLOR}
    c1, c2, c3 = st.columns(3)
    c1.metric('🟢 On target', n['Green'])
    c2.metric('🟠 To monitor', n['Orange'])
    c3.metric('🔴 Corrective action', n['Red'])
    st.subheader('The 6 most critical KPIs')
    worst = sorted(CODES, key=lambda c: (SEVERITY[statuts[c]], CODES.index(c)))[:6]
    for i in range(0, 6, 3):
        cols = st.columns(3)
        for col, c in zip(cols, worst[i:i + 3]):
            with col:
                card(K[c], cur[c], prev)
    st.subheader('Key trends')
    cols = st.columns(3)
    for col, c in zip(cols, ['R2', 'O1', 'Q2']):
        with col:
            trend(c, month, key=f'syn_{c}', height=260)
    st.subheader('Comments and actions')
    st.session_state.comments[month] = st.text_area('Causes of gaps, decided actions, owners', value=st.session_state.comments.get(month, ''), height=120, key=f'com_{month}')
elif page == 'Financial & Operational Dashboard':
    tdb_page('Financial & Operational Dashboard', ['Financial', 'Operational'], month, cur, prev, 'management, finance, operations', 'daily and monthly')
elif page == 'Quality & HR Dashboard':
    tdb_page('Quality & HR Dashboard', ['Quality & customer', 'HR & CSR'], month, cur, prev, 'management, quality, HR, training', 'weekly and monthly')
elif page == 'Balanced Scorecard':
    st.header('Balanced Scorecard')
    st.caption('Four axes adapted to a customer contact center, after Kaplan and Norton (§3.2).')
    scores = {a: axe_score(a, cur) for a in AXES}
    cols = st.columns(4)
    for col, (a, sc) in zip(cols, scores.items()):
        col.metric(a, f'{sc:.0f} / 100')
    left, right = st.columns([1, 1])
    with left:
        st.subheader('Strategy map')
        st.graphviz_chart('\n        digraph G {\n            rankdir=BT; node [shape=box, style="rounded,filled", fillcolor="#e8eef7", fontname="Helvetica"];\n            rh [label="4. HR & CSR\\nStable, trained, engaged teams"];\n            op [label="2. Operational\\nContacts handled on time"];\n            ql [label="3. Quality & customer\\nSatisfied customers and brands"];\n            fi [label="1. Financial\\nProfitability and growth"];\n            rh -> op -> ql -> fi;\n        }\n        ')
        st.caption('Chain of causes: stable, trained teams handle contacts better, which improves perceived quality, brand confidence and then margin.')
    with right:
        st.subheader('Performance profile')
        labels = list(scores)
        fig = go.Figure(go.Scatterpolar(r=[scores[a] for a in labels] + [scores[labels[0]]], theta=labels + [labels[0]], fill='toself', line=dict(color='#3b6fb6')))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100])), height=330, showlegend=False, margin=dict(l=40, r=40, t=20, b=20), paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, width='stretch', key='radar')
        st.caption('Axis score = share of KPIs on target (green = 1, orange = 0.5, red = 0).')
    for i, (a, info) in enumerate(AXES.items(), start=1):
        st.divider()
        st.subheader(f'{i}. {a}  ·  {scores[a]:.0f} / 100')
        st.markdown(f'**Question:** {info['question']}  \n**Strategic objective:** {info['objectif']}')
        codes = [k['code'] for k in KPIS if k['axe'] == a]
        table(codes, cur)
        acts = [x for x in ACTIONS if x['axe'] == a]
        if acts:
            st.markdown('**Initiatives:**')
            for x in acts:
                st.markdown(f'- {x['action']} *(KPI {x['kpi']} · {x['resp']} · {x['delai']})*')
elif page == 'Cross-reading & action plan':
    st.header('Cross-reading of indicators')
    st.caption('Some KPIs should not be read alone (§3.3).')
    groups = [('Workload and service', ['O1', 'O4'], 'A good service level reached with overloaded agents will not last.'), ('Speed and quality', ['O3', 'Q1', 'Q3'], 'A shorter handling time at the expense of quality is not an improvement.'), ('Team health', ['R1', 'R2', 'R3'], 'Attrition, absenteeism and ramp-up are leading indicators.')]
    for titre, codes, note in groups:
        st.subheader(titre)
        st.caption(note)
        cols = st.columns(len(codes))
        for col, c in zip(cols, codes):
            with col:
                card(K[c], cur[c], prev)
    st.header('Chain of causes')
    st.markdown('1. **Attrition** and **absenteeism** reduce available headcount.\n2. The remaining teams are busier (**occupancy**), which increases **abandonment**.\n3. More new agents who take longer to become autonomous: **handling time** increases and **customer satisfaction** drops.\n4. Overtime, hiring and training push up the **cost per contact** and reduce **margin**.')
    st.info('This reasoning matches the illustrative reference month (Nov 2026). With other data, re-read it using the watch points.')
    st.header('Action plan')
    st.table(pd.DataFrame(ACTIONS).rename(columns={'action': 'Action', 'probleme': 'Issue addressed', 'resp': 'Owner', 'delai': 'Timeline', 'kpi': 'KPIs tracked', 'axe': 'Axis'}).set_index('Action'))
elif page == 'KPI sheets':
    st.header('KPI identity sheets')
    st.caption('Definition, formula, source, frequency, owner and thresholds of each indicator (§3.3 and §3.4).')
    rows = [{'Code': k['code'], 'Axis': k['axe'], 'KPI': k['nom'], 'Formula': k['formule'], 'Source': k['source'], 'Frequency': k['freq'], 'Owner': k['resp'], 'Target': k['cible_txt'], '🟢 Green': k['seuils'][0], '🟠 Orange': k['seuils'][1], '🔴 Red': k['seuils'][2]} for k in KPIS]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width='stretch')
    st.markdown('**Escalation rule:** green = no action; orange = gap to explain at the next review; red = corrective action with owner and deadline. Red two periods in a row: escalate to management.')
else:
    st.header('Data')
    st.caption('Enter actual values by month (one row = one month, one column = one KPI).')
    edited = st.data_editor(st.session_state.hist, width='stretch', num_rows='fixed', key='editor')
    if st.button('Save changes', type='primary'):
        st.session_state.hist = edited
        st.success('Data updated.')
        st.rerun()
    c1, c2, c3 = st.columns(3)
    c1.download_button('Export as CSV', st.session_state.hist.to_csv().encode('utf-8'), 'odity_kpi.csv', 'text/csv')
    up = c2.file_uploader('Import a CSV', type='csv', label_visibility='collapsed')
    if up is not None:
        try:
            df = pd.read_csv(up, index_col=0)
            manquants = [c for c in CODES if c not in df.columns]
            if manquants:
                st.error(f'Missing columns: {', '.join(manquants)}')
            else:
                st.session_state.hist = df[CODES].astype(float)
                st.success('File imported.')
                st.rerun()
        except Exception as e:
            st.error(f'Import failed: {e}')
    if c3.button('Reset (illustrative data)'):
        st.session_state.hist = make_history()
        st.rerun()
