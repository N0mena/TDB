"""
Odity Madagascar – Tableau de bord de pilotage + Balanced Scorecard
Application Streamlit basée sur le devoir « Présentation de l'entreprise et proposition d'un tableau de bord ».

Lancer :  streamlit run app.py
Les valeurs réalisées sont des EXEMPLES FICTIFS (cf. §3.5 et §3.6 du devoir) et les cibles sont des hypothèses (§3.4).
"""
from datetime import date

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Odity Madagascar · Pilotage", page_icon="📊", layout="wide")

GREEN, ORANGE, RED = "#2e9e5b", "#f0a030", "#d64545"
COLOR = {"Vert": GREEN, "Orange": ORANGE, "Rouge": RED}
ICON = {"Vert": "🟢", "Orange": "🟠", "Rouge": "🔴"}
SEVERITY = {"Rouge": 0, "Orange": 1, "Vert": 2}
SCORE = {"Vert": 1.0, "Orange": 0.5, "Rouge": 0.0}

AXES = {
    "Financier": dict(
        question="Le site est-il rentable et en croissance ?",
        objectif="Maîtriser la rentabilité et soutenir la croissance",
    ),
    "Opérationnel": dict(
        question="Les contacts sont-ils traités dans les délais et de façon efficace ?",
        objectif="Tenir les engagements contractuels de niveau de service",
    ),
    "Qualité et client": dict(
        question="Les clients finaux et les marques sont-ils satisfaits ?",
        objectif="Garantir une qualité d'exception",
    ),
    "RH et RSE": dict(
        question="Les équipes sont-elles stables, formées et engagées ?",
        objectif="Recruter, former, fidéliser et tenir l'engagement RSE",
    ),
}

# ---------------------------------------------------------------------------
# Les 15 KPI (§3.3 formules/sources, §3.4 cibles et seuils, §3.5-3.6 exemple fictif)
# mode : higher (plus haut = mieux) | lower (plus bas = mieux) | range (cible = fourchette)
# g = seuil vert, o = seuil orange ; strict = seuil vert exclusif (« < 5 % »)
# ex = valeur d'exemple du devoir ; v0 = valeur fictive d'il y a 12 mois (pour les courbes)
# ---------------------------------------------------------------------------
KPIS = [
    dict(code="F1", axe="Financier", nom="Évolution du chiffre d'affaires", unite="%", dec=1, mode="higher",
         cible=8, cible_txt="+8 %", g=8, o=5, gauge=(-5, 15), ex=6.0, v0=8.5,
         formule="(CA période − CA même période N-1) / CA période N-1", source="Facturation, comptabilité",
         freq="Mensuelle", resp="Directeur de site",
         seuils=("≥ cible", "Écart ≤ 3 points", "Écart > 3 points")),
    dict(code="F2", axe="Financier", nom="Marge opérationnelle par programme", unite="%", dec=1, mode="higher",
         cible=12, cible_txt="12 %", g=12, o=11, gauge=(6, 16), ex=11.2, v0=12.4,
         formule="(Facturation − coûts directs) / facturation", source="Comptabilité analytique",
         freq="Mensuelle", resp="Responsable financier",
         seuils=("≥ cible", "Écart ≤ 1 point", "Écart > 1 point")),
    dict(code="F3", axe="Financier", nom="Coût par contact traité (indice)", unite="idx", dec=0, mode="lower",
         cible=100, cible_txt="100", g=100, o=105, gauge=(90, 115), ex=104, v0=99,
         formule="Coûts du programme / contacts traités", source="Comptabilité, téléphonie",
         freq="Mensuelle", resp="Responsable d'exploitation",
         seuils=("≤ 100", "101 à 105", "> 105")),
    dict(code="O1", axe="Opérationnel", nom="Niveau de service", unite="%", dec=1, mode="higher",
         cible=80, cible_txt="80 %", g=80, o=70, gauge=(50, 100), ex=83.0, v0=82.0,
         formule="Appels décrochés en 20 s / appels reçus", source="Téléphonie",
         freq="Quotidienne", resp="Superviseur",
         seuils=("≥ 80 %", "70 à 80 %", "< 70 %")),
    dict(code="O2", axe="Opérationnel", nom="Taux d'abandon", unite="%", dec=1, mode="lower", strict=True,
         cible=5, cible_txt="< 5 %", g=5, o=8, gauge=(0, 15), ex=6.2, v0=4.5,
         formule="Appels abandonnés / appels reçus", source="Téléphonie",
         freq="Quotidienne", resp="Superviseur",
         seuils=("< 5 %", "5 à 8 %", "> 8 %")),
    dict(code="O3", axe="Opérationnel", nom="Durée moyenne de traitement (DMT)", unite="s", dec=0, mode="lower",
         cible=300, cible_txt="300 s", g=300, o=330, gauge=(250, 400), ex=318, v0=305,
         formule="Temps total de traitement / contacts traités", source="Téléphonie, CRM",
         freq="Quotidienne", resp="Team leader",
         seuils=("≤ cible", "Jusqu'à +10 %", "> +10 %")),
    dict(code="O4", axe="Opérationnel", nom="Taux d'occupation", unite="%", dec=1, mode="range",
         cible=None, cible_txt="75 à 85 %", g_lo=75, g_hi=85, o_lo=70, o_hi=90, gauge=(50, 100), ex=88.0, v0=80.0,
         formule="(Temps de communication + post-appel) / temps connecté", source="Téléphonie, planification",
         freq="Quotidienne", resp="Superviseur",
         seuils=("75 à 85 %", "70 à 75 % ou 85 à 90 %", "< 70 % ou > 90 %")),
    dict(code="Q1", axe="Qualité et client", nom="Score qualité", unite="%", dec=1, mode="higher",
         cible=85, cible_txt="85 %", g=85, o=80, gauge=(60, 100), ex=87.0, v0=86.0,
         formule="Moyenne des notes d'écoute et d'audit", source="Grilles d'audit",
         freq="Hebdomadaire", resp="Responsable qualité",
         seuils=("≥ 85 %", "80 à 85 %", "< 80 %")),
    dict(code="Q2", axe="Qualité et client", nom="Satisfaction client (CSAT)", unite="%", dec=1, mode="higher",
         cible=85, cible_txt="85 %", g=85, o=80, gauge=(60, 100), ex=83.0, v0=86.5,
         formule="Clients notant 4 ou 5 sur 5 / clients ayant répondu", source="Enquêtes post-contact",
         freq="Hebdomadaire", resp="Responsable qualité",
         seuils=("≥ 85 %", "80 à 85 %", "< 80 %")),
    dict(code="Q3", axe="Qualité et client", nom="Résolution au premier contact", unite="%", dec=1, mode="higher",
         cible=75, cible_txt="75 %", g=75, o=70, gauge=(50, 100), ex=78.0, v0=76.0,
         formule="Contacts résolus sans rappel / contacts traités", source="CRM",
         freq="Hebdomadaire", resp="Responsable d'exploitation",
         seuils=("≥ 75 %", "70 à 75 %", "< 70 %")),
    dict(code="Q4", axe="Qualité et client", nom="Satisfaction des donneurs d'ordre", unite="/10", dec=1, mode="higher",
         cible=8, cible_txt="8 / 10", g=8, o=7, gauge=(5, 10), ex=8.4, v0=8.2,
         formule="Moyenne des notes des revues de compte", source="Revues de compte",
         freq="Trimestrielle", resp="Directeur de compte",
         seuils=("≥ 8", "7 à 8", "< 7")),
    dict(code="R1", axe="RH et RSE", nom="Taux d'absentéisme", unite="%", dec=1, mode="lower", strict=True,
         cible=8, cible_txt="< 8 %", g=8, o=10, gauge=(0, 15), ex=9.1, v0=7.2,
         formule="Heures d'absence / heures planifiées", source="Planification, paie",
         freq="Mensuelle", resp="Responsable RH",
         seuils=("< 8 %", "8 à 10 %", "> 10 %")),
    dict(code="R2", axe="RH et RSE", nom="Taux d'attrition (mensuel)", unite="%", dec=1, mode="lower", strict=True,
         cible=3, cible_txt="< 3 %", g=3, o=4, gauge=(0, 8), ex=4.3, v0=2.6,
         formule="Départs de la période / effectif moyen", source="SIRH",
         freq="Mensuelle", resp="Responsable RH",
         seuils=("< 3 %", "3 à 4 %", "> 4 %")),
    dict(code="R3", axe="RH et RSE", nom="Montée en compétence à 8 semaines", unite="%", dec=1, mode="higher",
         cible=85, cible_txt="85 %", g=85, o=75, gauge=(60, 100), ex=80.0, v0=86.0,
         formule="Nouveaux conseillers autonomes à 8 sem. / nouveaux conseillers formés", source="Formation, qualité",
         freq="Mensuelle", resp="Responsable formation",
         seuils=("≥ 85 %", "75 à 85 %", "< 75 %")),
    dict(code="R4", axe="RH et RSE", nom="Réalisation du plan RSE", unite="%", dec=1, mode="higher",
         cible=100, cible_txt="100 %", g=100, o=80, gauge=(60, 100), ex=90.0, v0=95.0,
         formule="Actions RSE réalisées / actions planifiées", source="Suivi RSE",
         freq="Trimestrielle", resp="Responsable RSE",
         seuils=("100 %", "80 à 99 %", "< 80 %")),
]
K = {k["code"]: k for k in KPIS}
CODES = [k["code"] for k in KPIS]

ACTIONS = [
    dict(action="Plan de fidélisation (parcours de carrière, reconnaissance, entretiens de départ)",
         probleme="Attrition et absentéisme", resp="Responsable RH", delai="3 mois", kpi="R1, R2", axe="RH et RSE"),
    dict(action="Recrutement anticipé et ajustement des plannings aux prévisions de volume",
         probleme="Surcharge et abandons", resp="Responsable d'exploitation et planification", delai="1 mois",
         kpi="O1, O2, O4", axe="Opérationnel"),
    dict(action="Tutorat et coaching renforcé des nouveaux conseillers par les auditeurs qualité",
         probleme="Montée en compétence lente", resp="Formation et qualité", delai="2 mois",
         kpi="R3, O3, Q2", axe="RH et RSE"),
    dict(action="Écoutes ciblées et coaching sur la durée de traitement et la satisfaction",
         probleme="DMT et CSAT", resp="Team leaders", delai="1 mois", kpi="O3, Q2", axe="Qualité et client"),
    dict(action="Revue des coûts par programme et discussion des conditions contractuelles",
         probleme="Marge et coût par contact", resp="Direction et finance", delai="1 trimestre",
         kpi="F2, F3", axe="Financier"),
    dict(action="Calendrier précis du plan RSE avec jalons",
         probleme="Retard RSE", resp="Responsable RSE", delai="1 trimestre", kpi="R4", axe="RH et RSE"),
]

MONTHS = ["Déc 2025", "Jan 2026", "Fév 2026", "Mar 2026", "Avr 2026", "Mai 2026",
          "Juin 2026", "Juil 2026", "Août 2026", "Sep 2026", "Oct 2026", "Nov 2026"]


# ----------------------------------------------------------------------------- calculs
def statut(k, v):
    m = k["mode"]
    if m == "higher":
        return "Vert" if v >= k["g"] else "Orange" if v >= k["o"] else "Rouge"
    if m == "lower":
        ok = v < k["g"] if k.get("strict") else v <= k["g"]
        return "Vert" if ok else "Orange" if v <= k["o"] else "Rouge"
    if k["g_lo"] <= v <= k["g_hi"]:
        return "Vert"
    return "Orange" if k["o_lo"] <= v <= k["o_hi"] else "Rouge"


def ecart(k, v):
    if k["mode"] == "range":
        return 0.0 if k["g_lo"] <= v <= k["g_hi"] else (v - k["g_hi"] if v > k["g_hi"] else v - k["g_lo"])
    return v - k["cible"]


def num(v, dec):
    return f"{v:.{dec}f}".replace(".", ",")


def fmt(v, k):
    suffix = {"%": " %", "s": " s", "idx": "", "/10": " / 10"}[k["unite"]]
    return num(v, k["dec"]) + suffix


def fmt_ecart(k, v):
    e = ecart(k, v)
    suffix = {"%": " pts", "s": " s", "idx": "", "/10": ""}[k["unite"]]
    sign = "+" if e > 0 else "−" if e < 0 else "±"
    return f"{sign}{num(abs(e), k['dec'])}{suffix}"


def make_history():
    rng = np.random.default_rng(42)
    data = {}
    for k in KPIS:
        lo, hi = k["gauge"]
        s = np.linspace(k["v0"], k["ex"], len(MONTHS)) + rng.normal(0, (hi - lo) * 0.008, len(MONTHS))
        s[-1] = k["ex"]
        data[k["code"]] = np.round(s, k["dec"])
    return pd.DataFrame(data, index=MONTHS)


if "hist" not in st.session_state:
    st.session_state.hist = make_history()
if "comments" not in st.session_state:
    st.session_state.comments = {}


def current(month):
    """Valeurs réalisées du mois sélectionné et du mois précédent."""
    h = st.session_state.hist
    i = list(h.index).index(month)
    cur = h.iloc[i]
    prev = h.iloc[i - 1] if i > 0 else None
    return cur, prev


# ----------------------------------------------------------------------------- composants
def card(k, v, prev=None):
    s = statut(k, v)
    delta = ""
    if prev is not None:
        d = v - prev[k["code"]]
        arrow = "▲" if d > 0 else "▼" if d < 0 else "■"
        delta = f" · {arrow} {num(abs(d), k['dec'])} vs mois préc."
    st.markdown(
        f"""<div style="border-left:6px solid {COLOR[s]};padding:10px 14px;border-radius:6px;
        background:rgba(128,128,128,0.08);margin-bottom:10px">
        <div style="font-size:12px;opacity:.75">{k['code']} · {k['nom']}</div>
        <div style="font-size:28px;font-weight:700;line-height:1.2">{fmt(v, k)}</div>
        <div style="font-size:12px;opacity:.85">Cible : {k['cible_txt']} · {ICON[s]} {s}{delta}</div>
        </div>""",
        unsafe_allow_html=True,
    )


def gauge(k, v, key):
    lo, hi = k["gauge"]
    m = k["mode"]
    if m == "higher":
        steps = [(lo, k["o"], RED), (k["o"], k["g"], ORANGE), (k["g"], hi, GREEN)]
    elif m == "lower":
        steps = [(lo, k["g"], GREEN), (k["g"], k["o"], ORANGE), (k["o"], hi, RED)]
    else:
        steps = [(lo, k["o_lo"], RED), (k["o_lo"], k["g_lo"], ORANGE), (k["g_lo"], k["g_hi"], GREEN),
                 (k["g_hi"], k["o_hi"], ORANGE), (k["o_hi"], hi, RED)]
    suffix = {"%": " %", "s": " s", "idx": "", "/10": ""}[k["unite"]]
    gauge_cfg = dict(
        axis=dict(range=[lo, hi]),
        bar=dict(color="#3b6fb6", thickness=0.28),
        steps=[dict(range=[a, b], color=c) for a, b, c in steps],
    )
    if k["cible"] is not None:
        gauge_cfg["threshold"] = dict(line=dict(color="#888", width=3), thickness=0.85, value=k["cible"])
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=v,
        number=dict(suffix=suffix, valueformat=f".{k['dec']}f", font=dict(size=30)),
        title=dict(text=f"<b>{k['code']}</b> · {k['nom']}", font=dict(size=13)),
        gauge=gauge_cfg,
    ))
    fig.update_layout(height=215, margin=dict(l=25, r=25, t=60, b=10), paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch", key=key)


def trend(code, month, key, height=280):
    k = K[code]
    h = st.session_state.hist
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=list(h.index), y=h[code], mode="lines+markers", name=k["nom"],
                             line=dict(color="#3b6fb6", width=2)))
    v = h.loc[month, code]
    fig.add_trace(go.Scatter(x=[month], y=[v], mode="markers", showlegend=False,
                             marker=dict(size=14, color=COLOR[statut(k, v)], line=dict(width=2, color="white"))))
    if k["cible"] is not None:
        fig.add_hline(y=k["cible"], line_dash="dash", line_color="#888", annotation_text=f"Cible {k['cible_txt']}")
    else:
        fig.add_hrect(y0=k["g_lo"], y1=k["g_hi"], fillcolor=GREEN, opacity=0.12, line_width=0)
    fig.update_layout(title=f"{code} · {k['nom']}", height=height, margin=dict(l=10, r=10, t=45, b=10),
                      showlegend=False, paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch", key=key)


def table(codes, cur):
    rows = []
    for c in codes:
        k = K[c]
        v = cur[c]
        s = statut(k, v)
        rows.append({"Code": c, "KPI": k["nom"], "Cible": k["cible_txt"], "Réalisé": fmt(v, k),
                     "Écart": fmt_ecart(k, v), "Statut": f"{ICON[s]} {s}"})
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")


def vigilance(codes, cur):
    bad = [(statut(K[c], cur[c]), c) for c in codes if statut(K[c], cur[c]) != "Vert"]
    bad.sort(key=lambda t: SEVERITY[t[0]])
    if not bad:
        st.success("Tous les indicateurs de cette vue sont conformes à leur cible.")
        return
    for s, c in bad:
        k = K[c]
        msg = f"{ICON[s]} **{c} · {k['nom']}** : {fmt(cur[c], k)} (cible {k['cible_txt']}, écart {fmt_ecart(k, cur[c])})"
        (st.error if s == "Rouge" else st.warning)(msg)


def axe_score(axe, cur):
    codes = [k["code"] for k in KPIS if k["axe"] == axe]
    return 100 * np.mean([SCORE[statut(K[c], cur[c])] for c in codes])


def tdb_page(title, axes, month, cur, prev, who, rythme):
    st.header(title)
    st.caption(f"Destinataires : {who} · Rythme de lecture : {rythme} · Période : {month}")
    codes = [k["code"] for k in KPIS if k["axe"] in axes]
    table(codes, cur)
    st.subheader("Jauges")
    for i in range(0, len(codes), 3):
        cols = st.columns(3)
        for col, c in zip(cols, codes[i:i + 3]):
            with col:
                gauge(K[c], cur[c], key=f"g_{title}_{c}")
    st.subheader("Tendance sur 12 mois")
    choix = st.selectbox("Indicateur", codes, format_func=lambda c: f"{c} · {K[c]['nom']}", key=f"sel_{title}")
    trend(choix, month, key=f"t_{title}_{choix}")
    st.subheader("Points de vigilance")
    vigilance(codes, cur)


# ----------------------------------------------------------------------------- navigation
st.sidebar.title("📊 Odity Madagascar")
st.sidebar.caption("Tableau de bord de pilotage · Balanced Scorecard")
PAGES = ["Synthèse", "TDB Financier & Opérationnel", "TDB Qualité & RH", "Balanced Scorecard",
         "Lecture croisée & plan d'action", "Fiches KPI", "Données"]
page = st.sidebar.radio("Navigation", PAGES, key="page")
months = list(st.session_state.hist.index)
month = st.sidebar.selectbox("Période", months, index=len(months) - 1)
cur, prev = current(month)
st.sidebar.divider()
st.sidebar.caption("⚠️ Valeurs réalisées fictives et cibles hypothétiques (devoir §3.4 à §3.6). "
                   "À remplacer par les données réelles dans l'onglet « Données ».")

# ----------------------------------------------------------------------------- pages
if page == "Synthèse":
    st.title("Synthèse · Site d'Antananarivo")
    st.caption(f"Période : {month} · Périmètre : site · Mise à jour : {date.today().strftime('%d/%m/%Y')}")

    statuts = {c: statut(K[c], cur[c]) for c in CODES}
    n = {s: sum(1 for v in statuts.values() if v == s) for s in COLOR}
    c1, c2, c3 = st.columns(3)
    c1.metric("🟢 Dans la cible", n["Vert"])
    c2.metric("🟠 À surveiller", n["Orange"])
    c3.metric("🔴 Action corrective", n["Rouge"])

    st.subheader("Les 6 KPI les plus critiques")
    worst = sorted(CODES, key=lambda c: (SEVERITY[statuts[c]], CODES.index(c)))[:6]
    for i in range(0, 6, 3):
        cols = st.columns(3)
        for col, c in zip(cols, worst[i:i + 3]):
            with col:
                card(K[c], cur[c], prev)

    st.subheader("Tendances clés")
    cols = st.columns(3)
    for col, c in zip(cols, ["R2", "O1", "Q2"]):
        with col:
            trend(c, month, key=f"syn_{c}", height=260)

    st.subheader("Commentaires et actions")
    st.session_state.comments[month] = st.text_area(
        "Causes des écarts, actions décidées, responsables",
        value=st.session_state.comments.get(month, ""), height=120, key=f"com_{month}")

elif page == "TDB Financier & Opérationnel":
    tdb_page("TDB Financier & Opérationnel", ["Financier", "Opérationnel"], month, cur, prev,
             "direction, finance, exploitation", "quotidien et mensuel")

elif page == "TDB Qualité & RH":
    tdb_page("TDB Qualité & RH", ["Qualité et client", "RH et RSE"], month, cur, prev,
             "direction, qualité, RH, formation", "hebdomadaire et mensuel")

elif page == "Balanced Scorecard":
    st.header("Balanced Scorecard")
    st.caption("Quatre axes adaptés à un centre de relation client, d'après Kaplan et Norton (devoir §3.2).")

    scores = {a: axe_score(a, cur) for a in AXES}
    cols = st.columns(4)
    for col, (a, sc) in zip(cols, scores.items()):
        col.metric(a, f"{sc:.0f} / 100")

    left, right = st.columns([1, 1])
    with left:
        st.subheader("Carte stratégique")
        st.graphviz_chart("""
        digraph G {
            rankdir=BT; node [shape=box, style="rounded,filled", fillcolor="#e8eef7", fontname="Helvetica"];
            rh [label="4. RH et RSE\\nÉquipes stables, formées, engagées"];
            op [label="2. Opérationnel\\nContacts traités dans les délais"];
            ql [label="3. Qualité et client\\nClients et marques satisfaits"];
            fi [label="1. Financier\\nRentabilité et croissance"];
            rh -> op -> ql -> fi;
        }
        """)
        st.caption("Chaîne de causes : des équipes stables et formées traitent mieux les contacts, "
                   "ce qui améliore la qualité perçue, la confiance des marques, puis la marge.")
    with right:
        st.subheader("Profil de performance")
        labels = list(scores)
        fig = go.Figure(go.Scatterpolar(r=[scores[a] for a in labels] + [scores[labels[0]]],
                                        theta=labels + [labels[0]], fill="toself", line=dict(color="#3b6fb6")))
        fig.update_layout(polar=dict(radialaxis=dict(range=[0, 100])), height=330, showlegend=False,
                          margin=dict(l=40, r=40, t=20, b=20), paper_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig, width="stretch", key="radar")
        st.caption("Score d'axe = part des KPI dans la cible (vert = 1, orange = 0,5, rouge = 0).")

    for i, (a, info) in enumerate(AXES.items(), start=1):
        st.divider()
        st.subheader(f"{i}. {a}  ·  {scores[a]:.0f} / 100")
        st.markdown(f"**Question :** {info['question']}  \n**Objectif stratégique :** {info['objectif']}")
        codes = [k["code"] for k in KPIS if k["axe"] == a]
        table(codes, cur)
        acts = [x for x in ACTIONS if x["axe"] == a]
        if acts:
            st.markdown("**Initiatives :**")
            for x in acts:
                st.markdown(f"- {x['action']} *(KPI {x['kpi']} · {x['resp']} · {x['delai']})*")

elif page == "Lecture croisée & plan d'action":
    st.header("Lecture croisée des indicateurs")
    st.caption("Certains KPI ne doivent pas se lire seuls (devoir §3.3).")
    groups = [
        ("Charge et service", ["O1", "O4"], "Un bon niveau de service obtenu avec des conseillers saturés ne durera pas."),
        ("Vitesse et qualité", ["O3", "Q1", "Q3"], "Une durée plus courte au détriment de la qualité n'est pas une amélioration."),
        ("Santé des équipes", ["R1", "R2", "R3"], "Attrition, absentéisme et montée en compétence sont des indicateurs avancés."),
    ]
    for titre, codes, note in groups:
        st.subheader(titre)
        st.caption(note)
        cols = st.columns(len(codes))
        for col, c in zip(cols, codes):
            with col:
                card(K[c], cur[c], prev)

    st.header("Chaîne de causes (exemple du devoir)")
    st.markdown(
        "1. L'**attrition** et l'**absentéisme** réduisent les effectifs disponibles.\n"
        "2. Les équipes restantes sont plus **occupées**, ce qui augmente les **abandons**.\n"
        "3. Les nouveaux conseillers, plus nombreux, sont moins vite autonomes : la **durée de traitement** "
        "s'allonge et la **satisfaction client** baisse.\n"
        "4. Heures supplémentaires, recrutement et formation font monter le **coût par contact** et réduisent la **marge**."
    )
    st.info("Ce raisonnement correspond au mois fictif de référence (Nov 2026). Sur d'autres données, "
            "relisez-le à l'aide des points de vigilance.")

    st.header("Plan d'action")
    st.dataframe(pd.DataFrame(ACTIONS).rename(columns={
        "action": "Action", "probleme": "Problème visé", "resp": "Responsable", "delai": "Délai",
        "kpi": "KPI suivis", "axe": "Axe"}), hide_index=True, width="stretch")

elif page == "Fiches KPI":
    st.header("Fiches d'identité des KPI")
    st.caption("Définition, formule, source, fréquence, responsable et seuils de chaque indicateur (§3.3 et §3.4).")
    rows = [{"Code": k["code"], "Axe": k["axe"], "KPI": k["nom"], "Formule": k["formule"],
             "Source": k["source"], "Fréquence": k["freq"], "Responsable": k["resp"], "Cible": k["cible_txt"],
             "🟢 Vert": k["seuils"][0], "🟠 Orange": k["seuils"][1], "🔴 Rouge": k["seuils"][2]} for k in KPIS]
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.markdown("**Règle d'escalade :** vert = aucune action ; orange = écart à expliquer à la prochaine revue ; "
                "rouge = action corrective avec responsable et échéance. Rouge deux périodes de suite : "
                "remontée à la direction.")

else:  # Données
    st.header("Données")
    st.caption("Saisissez les valeurs réalisées par mois (une ligne = un mois, une colonne = un KPI).")
    edited = st.data_editor(st.session_state.hist, width="stretch", num_rows="fixed", key="editor")
    if st.button("Enregistrer les modifications", type="primary"):
        st.session_state.hist = edited
        st.success("Données mises à jour.")
        st.rerun()

    c1, c2, c3 = st.columns(3)
    c1.download_button("Exporter en CSV", st.session_state.hist.to_csv().encode("utf-8"),
                       "odity_kpi.csv", "text/csv")
    up = c2.file_uploader("Importer un CSV", type="csv", label_visibility="collapsed")
    if up is not None:
        try:
            df = pd.read_csv(up, index_col=0)
            manquants = [c for c in CODES if c not in df.columns]
            if manquants:
                st.error(f"Colonnes manquantes : {', '.join(manquants)}")
            else:
                st.session_state.hist = df[CODES].astype(float)
                st.success("Fichier importé.")
                st.rerun()
        except Exception as e:  # noqa: BLE001
            st.error(f"Import impossible : {e}")
    if c3.button("Réinitialiser (données fictives)"):
        st.session_state.hist = make_history()
        st.rerun()
