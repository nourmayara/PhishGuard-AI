import json
import hashlib
import logging
import numpy as np
import altair as alt
import re
import ipaddress
from pathlib import Path
from urllib.parse import urlsplit
from datetime import datetime
import joblib
import pandas as pd
import streamlit as st
from features import extract_url_features

st.set_page_config(page_title='PhishGuard AI', page_icon='🛡️', layout='wide', initial_sidebar_state='collapsed')

@st.cache_resource
def load():
    root = Path(__file__).resolve().parent / 'phishguard_artifacts'
    meta = json.loads((root / 'metadata.json').read_text(encoding='utf-8'))
    if hashlib.sha256((root / 'model.joblib').read_bytes()).hexdigest() != meta['model_sha256']:
        raise ValueError('Intégrité du modèle invalide')
    model = joblib.load(root / 'model.joblib')
    if list(model.feature_names_in_) != meta['feature_columns'] or set(model.classes_) != {0, 1}:
        raise ValueError('Schéma du modèle incompatible')
    return model, meta

def validate_url(raw):
    url = raw.strip()
    if not url or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in url) or '\\' in url:
        raise ValueError('Veuillez saisir une URL HTTP(S) valide, sans espaces.')
    try:
        parts = urlsplit(url)
        host = parts.hostname
        _ = parts.port
        if parts.scheme.lower() not in ('http', 'https') or not host:
            raise ValueError()
        try:
            ipaddress.ip_address(host)
        except ValueError:
            host = host.rstrip('.').encode('idna').decode('ascii')
            labels = host.split('.')
            if len(host) > 253 or len(labels) < 2 or labels[-1].isdigit() or not all(re.fullmatch(r'[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?', x) for x in labels):
                raise ValueError()
    except (ValueError, UnicodeError):
        raise ValueError('URL invalide. Exemple : https://www.google.com') from None
    return url

st.markdown('<style>\n.stApp{background:radial-gradient(ellipse at 85% 10%,#172849 0,transparent 38%),radial-gradient(ellipse at 5% 80%,#102b38 0,transparent 35%),#070b15;color:#eaf2ff} [data-testid="stHeader"]{background:transparent} [data-testid="stToolbar"],[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"]{display:none!important}.block-container{max-width:1450px;padding:2rem 3rem 4rem!important}.stApp :is(h1,h2,h3,p,label){color:#eaf2ff}.stCaption p{color:#9caec7!important}.brand{display:flex;align-items:center;gap:12px;font-size:24px;font-weight:800;letter-spacing:-1px}.brand b{color:#76f5e1}.logo{display:grid;place-items:center;width:46px;height:46px;border:1px solid #65e7dc;border-radius:15px;background:linear-gradient(135deg,#224c65,#14263e);color:#8fffee;font-size:29px;box-shadow:0 0 30px #58e7d522}.live{font-size:11px;color:#80efc9;letter-spacing:2px;text-align:right;padding:15px}.st-key-nav [role=radiogroup]{display:flex;justify-content:space-evenly;gap:8px;background:#111b2caa;border:1px solid #33445c;border-radius:18px;padding:7px;flex-wrap:wrap;backdrop-filter:blur(18px)}.st-key-nav [role=radiogroup] label{flex:1;justify-content:center;padding:12px 16px;border-radius:12px;cursor:pointer;transition:.25s}.st-key-nav [role=radiogroup] label:hover{background:#20334a}.st-key-nav [role=radiogroup] label:has(input:checked){background:linear-gradient(110deg,#244d60,#293454);box-shadow:inset 0 -2px #77f5e1,0 4px 18px #0004}.st-key-nav [role=radiogroup] label>div:first-child{display:none}.st-key-nav [role=radiogroup] label p{font-size:14px;font-weight:650}.hero{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:20px;padding:34px 42px;border:1px solid #3a536d;border-radius:28px;background:linear-gradient(115deg,#14243a,#101a2d 55%,#20254c);box-shadow:0 24px 70px #0006;min-height:300px}.hero:before{content:\'\';position:absolute;inset:0;z-index:-1;background:linear-gradient(#7dc8ff0b 1px,transparent 1px),linear-gradient(90deg,#7dc8ff0b 1px,transparent 1px);background-size:32px 32px;mask-image:linear-gradient(90deg,transparent,#000)}.hero h1{font-size:clamp(32px,4vw,59px);line-height:1.04;letter-spacing:-2.8px;margin:14px 0}.hero h1 span{color:#82f3e2}.hero p{color:#aebfd6;max-width:550px;font-size:15px}.eyebrow{color:#81f5e2;font-size:11px;letter-spacing:2.5px;font-weight:800}.chips{display:flex;gap:8px;flex-wrap:wrap;margin-top:22px}.chips span{border:1px solid #456078;border-radius:30px;padding:7px 12px;font-size:11px;color:#c6d9ee;background:#ffffff08}.orbital{width:340px;max-width:42%;flex-shrink:0;filter:drop-shadow(0 0 25px #55e6e533)}.orbital .spin{transform-origin:180px 150px;animation:orbit 18s linear infinite}.orbital .float{animation:float 4s ease-in-out infinite}.orbital .sweep{transform-origin:180px 150px;animation:orbit 8s linear infinite}@keyframes orbit{to{transform:rotate(360deg)}}@keyframes float{50%{transform:translateY(-9px)}}.stat{position:relative;overflow:hidden;padding:20px 24px;background:linear-gradient(135deg,#17263c,#101827);border:1px solid #34445c;border-radius:20px;transition:.25s}.stat:hover{transform:translateY(-3px);border-color:#6be8db}.stat small{color:#a8bdd5;font-size:13px}.stat strong{display:block;font-size:38px;line-height:1.4;letter-spacing:-1px}.stat em{font-style:normal;color:#91a6bf;font-size:11px}.stApp [data-testid="stForm"],.stApp [data-testid="stVerticalBlockBorderWrapper"]{border-color:#34445c;border-radius:22px;background:#142035a0}.stApp input{background:#080f20!important;color:#eaf2ff!important;border-radius:12px;min-height:48px}.stApp button{border-radius:12px!important;background:#1c3048;color:#eaf2ff;border:1px solid #3b5870;transition:.2s}.stApp button:hover{border-color:#82f3e2;box-shadow:0 0 24px #5de5ec33;transform:translateY(-1px)}.stApp button[kind*="primary"],.stApp button[data-testid*="Primary"]{background:linear-gradient(100deg,#79f2db,#80b7ff)!important;color:#071725!important;border:0;min-height:50px}.stApp button[kind*="primary"] p,.stApp button[data-testid*="Primary"] p{color:#071725!important;font-weight:800}.notice{font-size:12px;color:#e8c68a;border-left:2px solid #e8c68a;padding:9px 12px;background:#e8c68a0a;border-radius:5px}.gauge{display:flex;align-items:center;gap:24px;flex-wrap:wrap;padding:14px}.gauge svg{width:170px;filter:drop-shadow(0 0 10px #70e8d333)}.muted{color:#9db2ca;font-size:12px}.stApp [data-testid="stDataFrame"]{border:1px solid #34445c;border-radius:12px}.engine{padding:20px;border:1px solid #34445c;border-radius:20px;background:linear-gradient(145deg,#17283d,#111a2b)}.engine h3{margin:8px 0}.engine p{font-size:13px;color:#a8bdd5}.pipeline{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:16px 0}.pipeline span{padding:8px;border:1px solid #38556a;border-radius:8px;color:#9df4e7;font-size:11px}.pipeline i{color:#7392ac}.foot{color:#8195af;font-size:11px;letter-spacing:1px;border-top:1px solid #27364c;padding-top:16px;margin-top:24px}@media(max-width:700px){.block-container{padding:1rem!important}.hero{padding:22px;min-height:0;flex-direction:column;align-items:start}.orbital{max-width:80%;width:230px;align-self:center}.st-key-nav [role=radiogroup] label{padding:6px}}@media(prefers-reduced-motion:reduce){.orbital *{animation:none!important}.stat,.stApp button{transition:none}}\n</style>', unsafe_allow_html=True)

st.markdown('<style>\n.block-container{max-width:1560px;padding:1.4rem 3rem 3rem!important}.stApp{background:radial-gradient(ellipse at 80% 0%,#17264a 0,transparent 43%),radial-gradient(ellipse at 0% 65%,#10323b 0,transparent 35%),#080d18}.st-key-navigation{background:#101b2ce8;border:1px solid #30445d;border-radius:20px;padding:10px 18px;box-shadow:0 12px 45px #0005}.brand{font-size:21px;white-space:nowrap}.brand small{display:block;font-size:9px;letter-spacing:2px;color:#829bb8}.logo{width:42px;height:42px}.st-key-nav [role=radiogroup]{width:100%;flex-wrap:nowrap;gap:4px;border:0;background:transparent;padding:0}.st-key-nav [role=radiogroup] label{flex:1 1 auto;min-width:max-content;padding:10px 12px;white-space:nowrap}.st-key-nav [role=radiogroup] label p{white-space:nowrap;font-size:13px}.live{padding:0;line-height:1.6}.hero{min-height:220px;padding:24px 34px;border-radius:24px;background:radial-gradient(ellipse at 80% 50%,#244e6666,transparent 55%),linear-gradient(110deg,#101d30,#111a30 60%,#242449)}.hero h1{font-size:clamp(32px,3.5vw,52px);margin:10px 0}.hero p{margin:8px 0}.orbital{width:255px}.chips{margin-top:12px}.stat{padding:15px 20px;min-height:120px}.stat strong{font-size:32px}.stat svg{position:absolute;right:16px;bottom:20px;width:65px;opacity:.7}.stat .mini{font-size:10px;letter-spacing:1px;color:#839ab4}.notice{margin:8px 0}.stApp [data-testid="stForm"]{padding:18px;border:1px solid #3a536d;background:linear-gradient(140deg,#16263b,#0d1728)}.st-key-profile [role=radiogroup]{gap:8px}.st-key-profile [role=radiogroup] label{padding:9px 12px;border:1px solid #38516b;border-radius:12px;background:#111e30}.st-key-profile [role=radiogroup] label:has(input:checked){border-color:#78e9db;background:#234451}.st-key-profile [role=radiogroup] label>div:first-child{display:none}.core{padding:22px;border:1px solid #344d65;border-radius:22px;background:linear-gradient(140deg,#15283c,#101a2a)}.core h3{margin:8px 0}.core .step{display:flex;align-items:center;gap:12px;margin:12px 0;color:#c3d4e8;font-size:13px}.core .step b{display:grid;place-items:center;width:30px;height:30px;border-radius:9px;background:#234653;color:#8cf6e5;font-size:11px}.core .thresholds{display:flex;gap:12px;margin-top:16px}.core .thresholds div{flex:1;padding:10px;background:#0b1423;border-radius:12px;color:#9cb1ca;font-size:11px}.core .thresholds strong{display:block;color:#e5f4ff;font-size:24px}.orbital .particle{animation:pulse 3s ease-in-out infinite}@keyframes pulse{50%{opacity:.2}}.stApp button:focus-visible{outline:2px solid #81f5e2}.gauge{animation:appear .45s ease-out}@keyframes appear{from{opacity:0;transform:translateY(8px)}to{opacity:1;transform:none}}@media(max-width:900px){.block-container{padding:1rem!important}.st-key-nav [role=radiogroup]{flex-wrap:wrap}.st-key-nav [role=radiogroup] label{min-width:0;padding:8px}.hero{padding:22px}.brand{font-size:18px}}@media(prefers-reduced-motion:reduce){.gauge,.orbital *{animation:none!important}}\n</style>',unsafe_allow_html=True)

try:
    model, meta = load()
except Exception as exc:
    logging.exception("Model load failed")
    st.error("Chargement du modèle impossible.")
    st.stop()
for key, default in [('history', []), ('result', None)]:
    if key not in st.session_state:
        st.session_state[key] = default
with st.container(key='navigation'):
    brand,nav,status=st.columns([2,5,1.5],vertical_alignment='center')
    brand.markdown('<div class="brand"><span class="logo">◈</span><div>PhishGuard <b>AI</b><small> N E X U S / 09</small></div></div>',unsafe_allow_html=True)
    with nav:
        page=st.radio('Navigation',['Vue générale','Scanner','Historique','Modèle'],horizontal=True,label_visibility='collapsed',key='nav')
    status.markdown('<div class="live">● LEXICAL<br>ENGINE</div>',unsafe_allow_html=True)
if not meta.get('external_evaluation_completed'):
    st.markdown('<div class="notice">PROTOTYPE EXPÉRIMENTAL · Validation externe en attente</div>',unsafe_allow_html=True)
st.caption('Démonstrateur académique : la validation externe révèle une forte limite de généralisation.')
history=st.session_state.history

def stats():
    alerts=sum(r['Résultat']=='Phishing suspecté' for r in history)
    for col,label,n,color,sub in zip(st.columns(3),['Analyses','Alertes phishing','Classées légitimes'],[len(history),alerts,len(history)-alerts],['#69e7ef','#ff8297','#75e6b4'],['Session actuelle','Détections du modèle','Non garanties sûres']):
        col.markdown(f'<div class="stat"><small>{label}</small><strong style="color:{color}">{n:02d}</strong><em>{sub}</em><svg viewBox="0 0 70 45" aria-hidden="true"><circle cx="35" cy="22" r="19" fill="none" stroke="{color}" stroke-opacity=".25" stroke-width="4"/><path d="M24 22h22M35 11v22" stroke="{color}" stroke-width="2" opacity=".65"/></svg></div>',unsafe_allow_html=True)

def journal():
    if not history:
        st.info('Aucune analyse dans cette session.')
        return
    df=pd.DataFrame(history[::-1]); st.dataframe(df,hide_index=True,use_container_width=True)
    safe=df.copy(); safe['URL']=safe['URL'].map(lambda s: "'"+s if s.startswith(('=','+','-','@','\t','\r')) else s)
    st.download_button('Exporter CSV',safe.to_csv(index=False).encode('utf-8-sig'),'phishguard_analyses.csv','text/csv')

FEATURE_LABELS = {'url_length': 'Longueur URL', 'hostname_length': 'Longueur du domaine', 'path_length': 'Longueur du chemin', 'count_dots': 'Points', 'count_hyphens': 'Tirets', 'count_at': 'Arobases', 'count_question': 'Points d’interrogation', 'count_equal': 'Signes égal', 'count_slash': 'Barres obliques', 'count_digits': 'Chiffres', 'digit_ratio': 'Proportion de chiffres', 'count_subdomains_approx': 'Sous-domaines (approx.)', 'has_ip_host': 'Adresse IP', 'uses_https': 'Utilisation de HTTPS', 'count_percent': 'Signes pourcentage', 'count_ampersand': 'Esperluettes'}

def scanner():
    st.subheader('Scanner de liens')
    with st.form('scan'):
        mode=st.radio('Profil de détection',['Standard','Sensibilité renforcée (expérimental)'],horizontal=True,key='profile')
        st.caption('Ne saisissez pas de liens privés contenant des jetons ou des données personnelles.')
        url=st.text_input('Adresse HTTP(S)',placeholder='https://www.example.com',max_chars=8192)
        submitted=st.form_submit_button('Lancer le scan  →',type='primary',use_container_width=True)
    if submitted:
        st.session_state.result=None
        st.session_state.pop('shap_data', None)
        try:
            url=validate_url(url)
            threshold=float(meta['reference_threshold' if mode=='Standard' else 'experimental_threshold'])
            features=extract_url_features(url)
            X=pd.DataFrame([features],columns=meta['feature_columns'])
            with st.spinner("Extraction lexicale et classification en cours…"):
                score=float(model.predict_proba(X)[0,list(model.classes_).index(0)])
            suspicious=score>=threshold
            row={'Date':datetime.now().isoformat(timespec='seconds'),'URL':url,'Mode':mode,'Seuil':threshold,'Score phishing':score,'Résultat':'Phishing suspecté' if suspicious else 'Légitime selon le modèle'}
            history.append(row); history[:] = history[-200:]; st.session_state.result=(row,features,suspicious)
        except ValueError as exc: st.error(str(exc))
        except Exception:
            logging.exception('Prediction failed')
            st.error('Analyse impossible. Veuillez réessayer.')
    if st.session_state.result:
        row,features,suspicious=st.session_state.result
        score=row['Score phishing']; color='#ff8297' if suspicious else '#75e6b4'
        with st.container(border=True):
            st.markdown(f'''<div class="gauge"><svg viewBox="0 0 150 150"><circle cx="75" cy="75" r="61" fill="none" stroke="#26394e" stroke-width="10"/><circle cx="75" cy="75" r="61" fill="none" stroke="{color}" stroke-width="10" stroke-linecap="round" stroke-dasharray="{383.274*score:.3f} 383.274" transform="rotate(-90 75 75)"/><text x="75" y="80" text-anchor="middle" font-size="24" fill="{color}">{score:.2%}</text></svg><div><div class="eyebrow">RÉSULTAT DU SCAN</div><h3 style="color:{color}">{row['Résultat']}</h3><div class="muted">Score non calibré · Seuil {row['Seuil']:.0%}</div></div></div>''',unsafe_allow_html=True)
            st.text(row['URL']); st.caption('Une URL classée légitime ne garantit pas sa sécurité.')
            with st.expander('Caractéristiques lexicales'):
                st.dataframe(pd.DataFrame({'Caractéristique': [FEATURE_LABELS.get(k,k) for k in features], 'Valeur': list(features.values())}), hide_index=True, use_container_width=True)
                st.caption('Entrées du modèle, pas une explication causale.')
            with st.expander('Explication SHAP (optionnelle)'):
                if st.button('Calculer les contributions', key='shap_result'):
                    try:
                        import shap
                        X = pd.DataFrame([features], columns=meta['feature_columns'])
                        with st.spinner('Calcul des contributions…'):
                            rf = model.named_steps['model']
                            selector = model.named_steps['select']
                            Xt = model[:-1].transform(X)
                            selected = X.columns[selector.get_support()].tolist()
                            explainer = shap.TreeExplainer(rf)
                            values = explainer.shap_values(Xt)
                            idx = list(rf.classes_).index(0)
                            arr = np.asarray(values[idx][0] if isinstance(values, list) else values[0, :, idx])
                            if arr.shape != (len(selected),):
                                raise ValueError('Dimensions SHAP incompatibles')
                            contributions = pd.DataFrame({'Variable': selected, 'Contribution': arr})
                            contributions = contributions.sort_values('Contribution', key=abs, ascending=False)
                            st.session_state.shap_data = contributions
                    except Exception:
                        logging.exception('SHAP failed')
                        st.info('Explication SHAP indisponible ; le résultat du scan reste affiché.')
                if 'shap_data' in st.session_state:
                    chart_data = st.session_state.shap_data.copy()
                    chart_data['Caractéristique'] = chart_data['Variable'].map(FEATURE_LABELS)
                    chart_data['Effet'] = np.where(chart_data['Contribution'] >= 0, 'Hausse', 'Baisse')
                    chart = alt.Chart(chart_data).mark_bar(cornerRadius=3).encode(
                        x=alt.X('Contribution:Q', title='Contribution au score phishing'),
                        y=alt.Y('Caractéristique:N', sort=chart_data['Caractéristique'].tolist(), title=None),
                        color=alt.Color('Effet:N', scale=alt.Scale(domain=['Hausse','Baisse'], range=['#ff8297','#75e6b4']), legend=alt.Legend(title=None)),
                        tooltip=['Caractéristique:N', alt.Tooltip('Contribution:Q', format='.4f')]
                    ).properties(height=360)
                    st.altair_chart(chart, use_container_width=True)
                    st.caption('Contributions SHAP non causales : hausse ou baisse du score phishing par rapport à la référence.')

if page=='Vue générale':
    st.markdown('<div class="hero"><div><div class="eyebrow">PHISHGUARD / CYBER NEXUS</div><h1>Analysez avant<br><span>de cliquer.</span></h1><p>Votre centre de contrôle intelligent. Inspectez les signatures lexicales des liens sans ouvrir les sites analysés.</p><div class="chips"><span>01 / Analyse lexicale</span><span>02 / Machine Learning</span><span>03 / Aucun site visité</span></div></div><svg class="orbital" viewBox="0 0 360 300" aria-hidden="true"><defs><linearGradient id="shield" x2="1" y2="1"><stop stop-color="#a5fff0"/><stop offset=".45" stop-color="#478dbd"/><stop offset="1" stop-color="#7164dc"/></linearGradient><radialGradient id="glow"><stop stop-color="#5ee8e0" stop-opacity=".22"/><stop offset="1" stop-color="#5ee8e0" stop-opacity="0"/></radialGradient></defs><circle cx="180" cy="150" r="145" fill="url(#glow)"/><g fill="none" stroke="#80e9e1" opacity=".35"><circle cx="180" cy="150" r="132" stroke-dasharray="2 7"/><circle cx="180" cy="150" r="112"/><circle cx="180" cy="150" r="88"/><path d="M20 150H340M180 5V295" stroke-dasharray="4 9"/></g><g class="particle" fill="#a3fff0"><circle cx="70" cy="55" r="2"/><circle cx="280" cy="70" r="3"/><circle cx="300" cy="200" r="2"/><circle cx="95" cy="240" r="3"/></g><g class="spin" fill="none" stroke="#81f5e2"><circle cx="180" cy="150" r="132" stroke-dasharray="55 360 40 375" stroke-width="2"/><circle cx="180" cy="18" r="5" fill="#81f5e2"/><circle cx="48" cy="150" r="3" fill="#81f5e2"/></g><path class="sweep" d="M180 150 L180 38 A112 112 0 0 1 259 71 Z" fill="#75f4e2" opacity=".12"/><g class="float"><path d="M190 64 249 88V150Q249 203 190 235Q131 203 131 150V88Z" fill="#25395f" stroke="#7c9bc9"/><path d="M180 54 239 78V140Q239 193 180 225Q121 193 121 140V78Z" fill="url(#shield)" stroke="#c3fff8" stroke-width="2"/><path d="M180 68 226 87V140Q226 181 180 210Q134 181 134 140V87Z" fill="#0c223b" fill-opacity=".38" stroke="#b0f7f1" stroke-opacity=".6"/><rect x="155" y="125" width="50" height="43" rx="9" fill="#d9fff8"/><path d="M163 125V113a17 17 0 0 1 34 0v12" fill="none" stroke="#d9fff8" stroke-width="7"/><circle cx="180" cy="142" r="5" fill="#28496b"/><path d="M180 145v10" stroke="#28496b" stroke-width="4"/></g><g fill="#a3d9e8" font-size="9" font-family="monospace"><text x="8" y="25">LEXICAL / 01</text><text x="255" y="280">LOCAL ENGINE</text></g></svg></div>',unsafe_allow_html=True)
    stats_slot=st.container()
    with st.expander('Architecture du moteur de détection'):
        st.subheader('Moteur de détection')
        st.markdown(f'''<div class="core"><div class="eyebrow">DETECTION CORE / RANDOM FOREST</div><h3>Pipeline intelligent</h3><div class="step"><b>01</b> Validation syntaxique</div><div class="step"><b>02</b> Extraction lexicale</div><div class="step"><b>03</b> Sélection de 12 variables sur 16</div><div class="step"><b>04</b> Random Forest</div><div class="step"><b>05</b> Verdict et score</div><div class="thresholds"><div>STANDARD<strong>{float(meta['reference_threshold']):.0%}</strong></div><div>RENFORCÉ<strong>{float(meta['experimental_threshold']):.0%}</strong></div></div></div>''',unsafe_allow_html=True)
    scanner()
    with stats_slot: stats()
elif page=='Scanner':
    scanner(); stats()
elif page=='Historique':
    st.header('Journal de sécurité'); stats(); journal()
    st.caption('Historique temporaire. Les URL peuvent contenir des informations sensibles.')
    if st.button('Effacer les analyses'):
        st.session_state.history=[]; st.session_state.result=None; st.session_state.pop('shap_data', None); st.rerun()
else:
    st.header('Informations sur le modèle')
    st.write('Random Forest — classification lexicale des URL. Classe 0 : phishing, classe 1 : légitime.')
    base = Path(__file__).resolve().parent / 'phishguard_artifacts'
    internal = pd.read_csv(base / 'internal_metrics.csv')
    external = pd.read_csv(base / 'external_metrics.csv')
    ref = internal.loc[internal['Threshold'].eq(0.5)].iloc[0]
    st.subheader('Évaluation interne — PhiUSIIL')
    for col, label, field in zip(st.columns(4), ['Accuracy','Rappel phishing','F1 phishing','ROC AUC'], ['Accuracy','Recall phishing','F1 phishing','ROC AUC']):
        col.markdown(f'<div class="stat"><small>{label}</small><strong style="color:#81f5e2">{ref[field]:.2%}</strong><em>PhiUSIIL · seuil 0,50</em></div>', unsafe_allow_html=True)
    st.caption('Test groupé déjà consulté durant le développement ; seuil standard 0,50.')
    st.dataframe(internal, hide_index=True)
    fn, fp = int(ref['Missed phishing']), int(ref['False alerts'])
    positives = round(fn / (1 - ref['Recall phishing']))
    tp, tn = positives - fn, int(ref['URLs']) - positives - fp
    st.subheader('Matrice de confusion — seuil standard')
    cm = pd.DataFrame({'Réel':['Phishing','Phishing','Légitime','Légitime'], 'Prédit':['Phishing','Légitime','Phishing','Légitime'], 'Nombre':[tp,fn,fp,tn], 'Correct':[True,False,False,True]})
    heat = alt.Chart(cm).encode(x=alt.X('Prédit:N', sort=['Phishing','Légitime']), y=alt.Y('Réel:N', sort=['Phishing','Légitime']))
    st.altair_chart((heat.mark_rect(cornerRadius=8).encode(color=alt.Color('Correct:N', scale=alt.Scale(domain=[True,False], range=['#23695e','#743b50']), legend=None), tooltip=['Réel','Prédit','Nombre']) + heat.mark_text(color='white', size=20).encode(text='Nombre:Q')).properties(height=200), use_container_width=True)
    st.subheader('Validation externe — LegitPhish')
    st.dataframe(external, hide_index=True)
    st.warning('100 % de faux positifs sur les URL légitimes de ce test externe. L’accuracy élevée est trompeuse en raison du déséquilibre des classes. Le modèle ne convient pas à un usage opérationnel.')
    st.write('16 caractéristiques lexicales extraites, dont 12 sélectionnées par le Pipeline ; aucune consultation des sites, du DNS ou de leur réputation.')
    st.caption('Scores non calibrés. Le seuil 0,18 est expérimental. Les performances internes ne garantissent pas la généralisation.')
    with st.expander('Variables du modèle'):
        st.dataframe(pd.DataFrame({'Variable':meta['feature_columns'], 'Description':[FEATURE_LABELS.get(k,k) for k in meta['feature_columns']], 'Sélectionnée':model.named_steps['select'].get_support()}), hide_index=True, use_container_width=True)

st.markdown('<div class="foot">PHISHGUARD AI / CYBER NEXUS &nbsp; · &nbsp; PROTOTYPE ACADÉMIQUE &nbsp; · &nbsp; SCORES NON CALIBRÉS</div>',unsafe_allow_html=True)
