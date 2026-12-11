import os
import base64
import ast
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.io as pio
import plotly.graph_objects as go

# Shared transparent chart theme for Algeria and USA
econova_template = go.layout.Template(pio.templates["plotly_dark"])
econova_template.update(
    layout=dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F1F5F9"),
        title=dict(font=dict(color="#FFFFFF")),
        xaxis=dict(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)"
        ),
        yaxis=dict(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)"
        ),
        legend=dict(font=dict(color="#F1F5F9"))
    )
)
pio.templates["econova"] = econova_template
pio.templates["econova"] = go.layout.Template(
    layout=go.Layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#F1F5F9"),
        title=dict(font=dict(color="#FFFFFF")),
        xaxis=dict(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)"
        ),
        yaxis=dict(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)"
        ),
        legend=dict(font=dict(color="#F1F5F9"))
    )
)
px.defaults.template = "econova"



st.set_page_config(page_title="ECONOVA | Trade Intelligence", page_icon="📊", layout="wide")

# ECONOVA_FORCE_TRANSPARENT_PLOTLY
# Apply transparent backgrounds to every Plotly chart in Algeria and USA.
_original_plotly_chart = st.plotly_chart

def _econova_plotly_chart(figure, *args, **kwargs):
    if hasattr(figure, "update_layout"):
        figure.update_layout(
            template="none",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="#F1F5F9"),
            title=dict(font=dict(color="#FFFFFF")),
            legend=dict(font=dict(color="#F1F5F9")),
        )
        figure.update_xaxes(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)",
        )
        figure.update_yaxes(
            color="#E2E8F0",
            gridcolor="rgba(255,255,255,0.16)",
            zerolinecolor="rgba(255,255,255,0.35)",
        )
    return _original_plotly_chart(figure, *args, **kwargs)

st.plotly_chart = _econova_plotly_chart

# ECONOVA_GLASS_TABLE_RENDERER
# Replace Glide canvas tables with styled static tables in both countries.
_original_dataframe = st.dataframe

def _econova_glass_dataframe(data, *args, **kwargs):
    if isinstance(data, pd.DataFrame):
        frame = data.copy()

        # Make duplicate column labels unique before pandas Styler.
        seen = {}
        unique_columns = []
        for col in frame.columns:
            label = str(col)
            count = seen.get(label, 0)
            unique_columns.append(
                label if count == 0 else f"{label} ({count + 1})"
            )
            seen[label] = count + 1
        frame.columns = unique_columns

        # Styler also requires a unique index.
        if not frame.index.is_unique:
            frame = frame.reset_index(drop=True)

        styler = frame.style.set_properties(**{
            "background-color": "rgba(8, 20, 35, 0.38)",
            "color": "#F1F5F9",
            "border": "1px solid rgba(255,255,255,0.18)",
            "text-align": "center",
        }).set_table_styles([
            {
                "selector": "table",
                "props": [
                    ("background-color", "rgba(8,20,35,0.25)"),
                    ("border-collapse", "collapse"),
                    ("width", "100%"),
                ],
            },
            {
                "selector": "thead th",
                "props": [
                    ("background-color", "rgba(12,45,68,0.88)"),
                    ("color", "#FFFFFF"),
                    ("font-weight", "bold"),
                    ("border", "1px solid rgba(255,255,255,0.25)"),
                    ("text-align", "center"),
                ],
            },
            {
                "selector": "tbody td",
                "props": [
                    ("background-color", "rgba(8,20,35,0.38)"),
                    ("color", "#F1F5F9"),
                    ("border", "1px solid rgba(255,255,255,0.16)"),
                ],
            },
        ], overwrite=True)

        if kwargs.get("hide_index", False):
            styler = styler.hide(axis="index")

        return st.table(styler)

    return _original_dataframe(data, *args, **kwargs)

st.dataframe = _econova_glass_dataframe


ROOT = os.path.dirname(__file__)
TRAIN = os.path.join(ROOT, "ECONOVA_training_2010_2024.csv")
REF26 = os.path.join(ROOT, "ECONOVA_2026_reference_Jan-Jul.csv")
SHADOW = os.path.join(ROOT, "summary_all_horizons.csv")
DIRECTION = os.path.join(ROOT, "direction_evaluation_summary.csv")
GRU = os.path.join(ROOT, "gru_multioutput_summary.csv")


# Shared ECONOVA interface
def tr(ar, fr):
    return ar if st.session_state.get("language_selector", "العربية") == "العربية" else fr

st.title("ECONOVA")
st.caption(tr(
    "منصة ذكية لتحليل تدفقات التجارة الدولية والتنبؤ بالميزان التجاري",
    "Plateforme intelligente d'analyse des flux commerciaux internationaux et de prévision du solde commercial"
))

# Centered language and country selection
outer_left, outer_center, outer_right = st.columns([1, 2, 1])
with outer_center:
    with st.container(border=True):
        lang_col, country_col = st.columns(2)
        with lang_col:
            lang = st.radio(
                "اللغة / Langue",
                ["العربية", "Français"],
                horizontal=True,
                key="language_selector"
            )
        with country_col:
            country = st.selectbox(
                tr("اختر الدولة", "Choisir le pays"),
                ["Home", "Algeria", "USA"],
                format_func=lambda x: {
                    "Home": tr("الرئيسية", "Accueil"),
                    "Algeria": "الجزائر 🇩🇿",
                    "USA": "الولايات المتحدة 🇺🇸"
                }[x],
                key="country_selector",
            )


def set_background(image_name):
    image_path = os.path.join(ROOT, "assets", "backgrounds", image_name)
    if not os.path.exists(image_path):
        st.error(f"Background image not found: {image_path}")
        return

    with open(image_path, "rb") as image_file:
        encoded = base64.b64encode(image_file.read()).decode("utf-8")

    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image:
                linear-gradient(rgba(7, 18, 30, 0.72), rgba(7, 18, 30, 0.82)),
                url("data:image/jpeg;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-attachment: fixed;
        }}
        [data-testid="stHeader"] {{
            background: rgba(0,0,0,0);
        }}
        [data-testid="stSidebar"] {{
            background: rgba(5, 15, 27, 0.82);
        }}
        
        [data-testid="stVerticalBlockBorderWrapper"] {{
            background: rgba(255,255,255,0.09) !important;
            border: 1px solid rgba(255,255,255,0.25) !important;
            border-radius: 16px !important;
        }}
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"] {{
            background: rgba(8,20,35,0.38) !important;
            border: 1px solid rgba(255,255,255,0.22) !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }}
        [data-testid="stPlotlyChart"] {{
            background: rgba(8,20,35,0.18) !important;
            border: 1px solid rgba(255,255,255,0.15);
            border-radius: 12px;
            padding: 6px;
        }}


        /* ECONOVA_GLASS_TABLES */
        [data-testid="stDataFrame"],
        [data-testid="stDataEditor"] {{
            --gdg-bg-cell: rgba(8, 20, 35, 0.48);
            --gdg-bg-cell-medium: rgba(8, 20, 35, 0.55);
            --gdg-bg-header: rgba(12, 35, 55, 0.78);
            --gdg-bg-header-hover: rgba(25, 55, 78, 0.88);
            --gdg-bg-header-has-focus: rgba(25, 55, 78, 0.9);
            --gdg-text-dark: #F1F5F9;
            --gdg-text-medium: #E2E8F0;
            --gdg-text-light: #CBD5E1;
            --gdg-border-color: rgba(255, 255, 255, 0.20);
            --gdg-horizontal-border-color: rgba(255, 255, 255, 0.16);
            --gdg-link-color: #7DD3FC;
            --gdg-accent-color: #38BDF8;
            background: rgba(8, 20, 35, 0.30) !important;
            border: 1px solid rgba(255, 255, 255, 0.22) !important;
            border-radius: 12px !important;
        }}

        [data-testid="stDataFrame"] > div,
        [data-testid="stDataEditor"] > div {{
            background: transparent !important;
        }}

        [data-testid="stDataFrame"] canvas,
        [data-testid="stDataEditor"] canvas {{
            border-radius: 10px;
        }}

        </style>
        """,
        unsafe_allow_html=True,
    )

backgrounds = {
    "Home": "home.JPG",
    "Algeria": "algeria.jpeg",
    "USA": "usa.jpg",
}
set_background(backgrounds[country])

if country == "Home":
    st.markdown(
        """
        <div style="text-align:center; padding:70px 15px 90px 15px;">
            <h2 style="color:white;">Welcome to ECONOVA</h2>
            <p style="color:#e2e8f0; font-size:19px;">
                Select a country to explore international trade data,
                economic indicators and forecasting models.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.stop()

if country == "USA":
    from usa_mode import render_usa_mode
    render_usa_mode(tr)
    st.stop()

@st.cache_data
def load_all():
    d = pd.read_csv(TRAIN, encoding="utf-8-sig")
    d["date"] = pd.to_datetime(d["period_yyyymm"].astype(str), format="%Y%m")
    d["tb_calc"] = d["exports_musd"] - d["imports_musd"]
    r = pd.read_csv(REF26)
    r["date"] = pd.to_datetime(r["period"], format="%Y-%m")
    s = pd.read_csv(SHADOW)
    direction = pd.read_csv(DIRECTION)
    gru = pd.read_csv(GRU) if os.path.exists(GRU) else pd.DataFrame()
    return d, r, s, direction, gru

df, ref26, shadow, direction_eval, gru_eval = load_all()

RIDGE = os.path.join(ROOT, "ridge_lag1_summary.csv")
ridge_eval = pd.read_csv(RIDGE) if os.path.exists(RIDGE) else pd.DataFrame()
latest = df.iloc[-1]

def metric_label(model):
    names = {
        "persistence": tr("الاستمرارية", "Persistence"),
        "dlinear_brent_level": tr("DLinear + Brent", "DLinear + Brent"),
        "dlinear_brent_gas_log_dev36": tr("DLinear + Brent + صدمة الغاز", "DLinear + Brent + gas shock"),
    }
    return names.get(model, model)

st.warning(tr(
    "نسخة بحثية محدثة: بيانات التدريب تنتهي في ديسمبر 2024. بيانات 2025 في اختبار ظلي غير نهائي، وبيانات 2026 المتاحة هنا مرجعية مقربة حتى يوليو فقط. لا تعرض هذه النسخة تنبؤًا آنيًا لعام 2027.",
    "Version de recherche : entraînement jusqu'en décembre 2024. Les données 2025 sont utilisées dans un backtest exploratoire, et les données 2026 disponibles ici sont indicatives et arrondies jusqu'en juillet. Cette version ne produit pas de prévision opérationnelle 2027."
))

mode_labels = {
    "baseline": tr("1. النمط الأساسي — Baseline", "1. Mode de base — Baseline"),
    "economic": tr("2. النمط الاقتصادي الموسّع", "2. Mode économique élargi"),
    "geo": tr("3. نمط المخاطر الجيوسياسية", "3. Mode risque géopolitique"),
    "ensemble": tr("4. المزيج الذكي — Smart Ensemble", "4. Ensemble intelligent"),
}
mode_left, mode_center, mode_right = st.columns([1, 2, 1])
with mode_center:
    mode = st.selectbox(
        tr("اختر نمط التحليل", "Choisir le mode d'analyse"),
        list(mode_labels),
        format_func=lambda x: mode_labels[x],
        key="analysis_mode"
    )

pages = st.tabs([
    tr("لوحة المؤشرات", "Tableau de bord"),
    tr("التدفقات التجارية", "Flux commerciaux"),
    tr("مختبر النماذج", "Laboratoire des modèles"),
    tr("تدقيق 2025–2026", "Audit 2025–2026"),
    tr("المنهجية والجاهزية", "Méthodologie et préparation"),
    tr("\u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0645\u0633\u062a\u0642\u0628\u0644\u064a\u0629", "Previsions futures"),
])

with pages[0]:
    st.subheader(tr("آخر مشاهدة في قاعدة التدريب", "Dernière observation de la base d'entraînement"))
    a,b,c,e = st.columns(4)
    a.metric(tr("الصادرات", "Exportations"), f"{latest.exports_musd:,.1f} MUSD", "2010–12/2024")
    b.metric(tr("الواردات", "Importations"), f"{latest.imports_musd:,.1f} MUSD", "2010–12/2024")
    c.metric(tr("الميزان التجاري", "Solde commercial"), f"{latest.tb_calc:,.1f} MUSD", tr("عجز" if latest.tb_calc < 0 else "فائض", "Déficit" if latest.tb_calc < 0 else "Excédent"))
    e.metric(tr("المشاهدات الشهرية", "Observations mensuelles"), f"{len(df)}", "Jan 2010 – Déc 2024")

    st.subheader(tr("المؤشرات الاقتصادية والطاقوية", "Indicateurs économiques et énergétiques"))
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("Brent", f"{latest.brent_usd_per_barrel:.2f} USD/bbl")
    c2.metric(tr("الغاز الأوروبي", "Gaz européen"), f"{latest.natural_gas_europe_usd_per_mmbtu:.2f} USD/MMBtu")
    c3.metric("USD/DZD", f"{latest.usd_dzd:.2f}")
    c4.metric("GPR", f"{latest.GPR:.1f}")
    fig = px.line(df, x="date", y=["exports_musd", "imports_musd"], labels={"value":"MUSD", "date":tr("التاريخ","Date"), "variable":""}, title=tr("الصادرات والواردات الشهرية", "Exportations et importations mensuelles"))
    st.plotly_chart(fig, use_container_width=True, theme=None)
    fig2 = px.line(df, x="date", y="tb_calc", title=tr("الميزان التجاري: الصادرات ناقص الواردات", "Solde commercial : exportations moins importations"), labels={"tb_calc":"MUSD", "date":tr("التاريخ","Date")})
    fig2.add_hline(y=0, line_dash="dash")
    st.plotly_chart(fig2, use_container_width=True, theme=None)

with pages[1]:
    st.subheader(tr("تحليل التدفقات التجارية", "Analyse des flux commerciaux"))
    year_range = st.slider(tr("الفترة الزمنية", "Période"), 2010, 2024, (2010,2024))
    v = df[df.date.dt.year.between(*year_range)]
    series = st.selectbox(tr("المؤشر", "Indicateur"), ["exports_musd", "imports_musd", "tb_calc"], format_func=lambda x:{"exports_musd":tr("الصادرات","Exportations"),"imports_musd":tr("الواردات","Importations"),"tb_calc":tr("الميزان التجاري","Solde commercial")}[x])
    f = px.line(v, x="date", y=series, labels={series:"MUSD", "date":tr("التاريخ","Date")})
    if series == "tb_calc": f.add_hline(y=0, line_dash="dash")
    st.plotly_chart(f, use_container_width=True, theme=None)
    ex = px.line(df, x="date", y=["brent_usd_per_barrel", "natural_gas_europe_usd_per_mmbtu"], title=tr("مؤشرات الطاقة (بوحدات مختلفة)", "Indicateurs énergétiques (unités différentes)"))
    st.plotly_chart(ex, use_container_width=True, theme=None)
    fx = px.line(df, x="date", y="usd_dzd", title="USD/DZD")
    st.plotly_chart(fx, use_container_width=True, theme=None)
    gp = px.line(df, x="date", y=["GPR", "GPRT", "GPRA"], title=tr("مؤشرات المخاطر الجيوسياسية", "Indices de risque géopolitique"))
    st.plotly_chart(gp, use_container_width=True, theme=None)
    st.caption(tr("هذه المتغيرات محفوظة في قاعدة البيانات وتُختبر تنبؤيًا؛ وجودها في لوحة المؤشرات لا يعني أنها تحسن دقة التنبؤ.", "Ces variables sont conservées et testées ; leur présence dans le tableau de bord ne signifie pas qu'elles améliorent la précision."))

with pages[2]:
    task = st.radio(
        tr("نوع التنبؤ المطلوب", "Type de prévision"),
        ["direction", "value", "integrated"], horizontal=True,
        format_func=lambda x: {"direction":tr("اتجاه الميزان: عجز أم فائض؟", "Direction : déficit ou excédent ?"), "value":tr("قيمة الميزان التجاري", "Valeur du solde commercial"), "integrated":tr("تحليل متكامل: الاتجاه والقيمة", "Analyse intégrée : direction et valeur")}[x]
    )
    if task in ("direction", "integrated"):
        st.subheader(tr("التنبؤ باتجاه الميزان التجاري", "Prévision de la direction du solde commercial"))
        st.caption(tr(f"استراتيجية التحليل المختارة: {mode_labels[mode]}. المصنف الحالي مشترك بين الأوضاع ولم يُعَد تدريبه بعد لكل استراتيجية على حدة.", f"Stratégie sélectionnée : {mode_labels[mode]}. Le classificateur actuel est commun aux modes et n'a pas encore été réentraîné séparément pour chaque stratégie."))
        st.markdown(tr("هذا المسار يستخدم نموذج تصنيف مستقلًا (Logistic Regression) لتحديد **عجز** أو **فائض**، ولا يقدّر القيمة المالية. تتم مقارنة نتائجه بمرجع Persistence. المصنف الحالي لم يُدرّب بعد بصورة مستقلة لكل نمط من الأنماط الأربعة.", "Ce parcours utilise un classificateur indépendant (régression logistique) pour prévoir **déficit** ou **excédent**, sans estimer le montant. Il est comparé à Persistence. Le classificateur n’est pas encore entraîné séparément pour chacun des quatre modes."))
        period = st.selectbox(tr("فترة التقييم", "Période d'évaluation"), ["2021-2024", "2025_shadow_h1", "2025_shadow_h3", "2025_shadow_h6"], format_func=lambda x: {"2021-2024":"2021–2024 · اختبار تاريخي خارج العينة", "2025_shadow_h1":"2025 · أفق شهر واحد (ظلي)", "2025_shadow_h3":"2025 · أفق 3 أشهر (ظلي)", "2025_shadow_h6":"2025 · أفق 6 أشهر (ظلي)"}[x])
        h = st.selectbox(tr("أفق التنبؤ", "Horizon"), [1,3,6], index=1, format_func=lambda x: f"{x} {tr('شهر','mois')}" )
        de = direction_eval[(direction_eval.evaluation_period == period) & (direction_eval.horizon_months == h)].copy()
        if de.empty:
            st.info(tr("لا توجد نتائج لهذا الاختيار.", "Aucun résultat pour cette sélection."))
        else:
            de["model_label"] = de.model.map({"logistic":tr("نموذج التصنيف", "Classificateur"), "persistence":tr("الاستمرارية المرجعية", "Référence Persistence")})
            cols = ["model_label", "n", "accuracy_pct", "balanced_accuracy_pct", "macro_f1_pct", "deficit_recall_pct", "surplus_recall_pct"]
            show = de[cols].rename(columns={"model_label":tr("النموذج", "Modèle"), "n":tr("عدد الحالات", "Cas"), "accuracy_pct":"Accuracy %", "balanced_accuracy_pct":"Balanced Accuracy %", "macro_f1_pct":"Macro F1 %", "deficit_recall_pct":tr("استدعاء العجز %", "Recall déficit %"), "surplus_recall_pct":tr("استدعاء الفائض %", "Recall excédent %")})
            st.dataframe(show, use_container_width=True, hide_index=True)
            st.markdown(tr("**مصفوفات الالتباس** (الصفوف: الفعلي، الأعمدة: المتوقع)", "**Matrices de confusion** (lignes : réel, colonnes : prévu)"))
            cm_cols = st.columns(2)
            for j, model_name in enumerate(["logistic", "persistence"]):
                row = de[de.model == model_name]
                if not row.empty:
                    matrix = ast.literal_eval(str(row.iloc[0]["confusion_matrix"]))
                    cm = pd.DataFrame(matrix, index=[tr("فعلي: عجز", "Réel : déficit"), tr("فعلي: فائض", "Réel : excédent")], columns=[tr("متوقع: عجز", "Prévu : déficit"), tr("متوقع: فائض", "Prévu : excédent")])
                    with cm_cols[j]:
                        st.caption(tr("نموذج التصنيف", "Classificateur") if model_name == "logistic" else tr("Persistence", "Persistence"))
                        st.dataframe(cm, use_container_width=True)
            st.markdown(tr("**قراءة النتائج:** لا تكفي Accuracy وحدها؛ يجب فحص Balanced Accuracy وF1 واستدعاء كل فئة. إذا لم تظهر حالات فائض فعلية في عينة الاختبار، فلا يمكن الحكم على قدرة النموذج على اكتشاف الفائض.", "**Lecture :** l'Accuracy seule ne suffit pas ; il faut examiner Balanced Accuracy, F1 et le rappel de chaque classe. Si aucun excédent réel n'apparaît dans l'échantillon, la capacité à détecter les excédents ne peut pas être évaluée."))
            if period.startswith("2025"):
                st.warning(tr("اختبار 2025 ظلي وصغير (12 حالة). في هذه العينة لم تظهر إلا حالة فائض واحدة، لذلك لا نعتبر النسب دليلًا كافيًا على موثوقية التصنيف، كما أن بيانات 2025 ما زالت قيد المصالحة.", "Backtest 2025 exploratoire et petit (12 cas). Un seul excédent apparaît dans cet échantillon ; ces pourcentages ne prouvent donc pas la fiabilité du classificateur. Les données 2025 restent à réconcilier."))
            else:
                st.warning(tr("النتيجة الأولية لا تدعم اعتماد Logistic Regression: Persistence يتفوق عليه في الدقة المتوازنة وMacro F1 في الآفاق الثلاثة. النموذج تصنيفي تجريبي وليس معتمدًا بعد.", "Les résultats préliminaires ne valident pas la régression logistique : Persistence la dépasse en Balanced Accuracy et Macro F1 sur les trois horizons. Le classificateur reste expérimental."))
            st.caption(tr("مصفوفة الالتباس مرتبة كالتالي: الصفوف = الفئة الفعلية (عجز، فائض)، الأعمدة = الفئة المتوقعة (عجز، فائض). تُحفظ التفاصيل الشهرية في ملفات direction_h*_forecasts.csv داخل الحزمة.", "Matrice de confusion : lignes = classe réelle (déficit, excédent), colonnes = classe prévue (déficit, excédent). Les détails mensuels sont fournis dans direction_h*_forecasts.csv."))
    if task in ("value", "integrated"):
        st.subheader(tr("الأنماط الأربعة المعتمدة في تصميم ECONOVA", "Les quatre modes de conception d'ECONOVA"))
        if mode == "baseline":
            st.info(tr("النمط الأساسي: Persistence مرجع ثابت، مع نماذج بسيطة مستقرة عند توفرها. لا توجد إضافة خارجية مفروضة.", "Mode de base : Persistence comme référence stable, sans variables externes imposées."))
            selected = shadow[(shadow.horizon_months==3)&(shadow.model=="persistence")]
        elif mode == "economic":
            st.info(tr("النمط الاقتصادي الموسّع: اختبار Brent والغاز الطبيعي بصيغ level وlog_dev36 وتأخيرات مناسبة. نتائج 2025 الظلية لا تدعم اعتماد DLinear الحالي كأفضل من Persistence.", "Mode économique élargi : tests du Brent et du gaz (niveau, log_dev36 et retards). Le backtest exploratoire 2025 ne valide pas la supériorité du DLinear actuel."))
            selected = shadow[(shadow.horizon_months==3)&(shadow.model.isin(["dlinear_brent_level","dlinear_brent_gas_log_dev36"]))]
        elif mode == "geo":
            st.info(tr("نمط المخاطر الجيوسياسية: يحتفظ بمتغيرات GPR وGPRT وGPRA ويختبرها منفردة ومجتمعة مع الطاقة والصرف. لا توجد في هذه النسخة نتائج موحدة موثقة تكفي لعرض مقارنة أداء نهائية لهذا النمط؛ لذلك لن نعرض أرقاماً غير قابلة لإعادة التحقق.", "Mode géopolitique : GPR, GPRT et GPRA sont conservés et testés individuellement et conjointement avec l'énergie et le change. Cette version ne contient pas encore de résultats harmonisés et reproductibles suffisants pour une comparaison finale ; aucun chiffre non vérifiable ne sera affiché."))
            selected = pd.DataFrame()
        else:
            st.warning(tr("المزيج الذكي غير مفعّل بعد: لن نضع أوزانًا اعتباطية. يجب أن يتعلم المزيج أوزانه من تنبؤات تاريخية خارج العينة وأن يثبت تحسنًا مستقرًا قبل اعتماده.", "L'ensemble intelligent n'est pas activé : aucun poids arbitraire. Les poids doivent être appris sur des prévisions historiques hors échantillon et démontrer un gain stable."))
            selected = pd.DataFrame()
        if not selected.empty:
            st.dataframe(selected, use_container_width=True, hide_index=True)
        st.markdown("---")

        st.subheader(tr("مقارنة النماذج الجديدة حسب الأفق الزمني", "Comparaison des nouveaux modèles par horizon"))

        if not ridge_eval.empty:
            ridge_h = st.selectbox(
                tr("أفق التنبؤ", "Horizon de prévision"),
                [1, 3, 6, 12, 24],
                index=1,
                format_func=lambda x: f"{x} {tr('أشهر', 'mois')}",
                key="ridge_lag1_horizon"
            )

            rh = ridge_eval[ridge_eval["horizon_months"] == ridge_h].copy()
            model_names = {
                "persistence": "Persistence",
                "ma3": "MA3",
                "ridge_brent_gas_log_nested": "Ridge + Brent + Gas (log)",
                "ridge_brent_lags_log_nested": "Ridge + Brent (lags, log)",
                "ridge_brent_gas_lvl_nested": "Ridge + Brent + Gas (level)"
            }
            rh["model_label"] = rh["model"].map(model_names).fillna(rh["model"])

            name_col = tr("النموذج", "Modèle")
            n_col = tr("عدد الحالات", "Nombre de cas")
            bias_col = tr("الانحياز: المتوقع مقابل الفعلي", "Biais : prévu vs réel")
            dir_col = tr("دقة الاتجاه %", "Précision directionnelle %")

            display = rh.rename(columns={
                "model_label": name_col,
                "n": n_col,
                "MAE": "MAE (MUSD)",
                "RMSE": "RMSE (MUSD)",
                "bias_ME": bias_col,
                "direction_acc_pct": dir_col,
                "rMAE_vs_bench": "MAE / Persistence",
                "rRMSE_vs_bench": "RMSE / Persistence"
            })

            cols = [
                name_col, n_col, "MAE (MUSD)", "RMSE (MUSD)",
                bias_col, dir_col, "MAE / Persistence",
                "RMSE / Persistence"
            ]
            st.dataframe(display[cols], use_container_width=True, hide_index=True)
            st.caption(tr(
                "يشير الانحياز الموجب إلى المبالغة في التقدير، بينما يشير الانحياز السالب إلى التقليل من التقدير. وتقيس الدقة الاتجاهية اتجاه التغير، وليس تصنيف العجز أو الفائض. النتائج ناتجة عن اختبار تاريخي خارج العينة.",
                "Un biais positif indique une surestimation et un biais négatif une sous-estimation. La précision directionnelle mesure le sens de variation, et non la classification déficit/excédent. Résultats d'un backtest historique hors échantillon."
            ))
        else:
            st.warning(tr("ملف نتائج Ridge غير موجود.", "Fichier des résultats Ridge introuvable."))

        st.markdown("---")

        st.subheader(tr("مقارنة الاختبار الظلي لعام 2025 حسب الأفق الزمني", "Comparaison du backtest exploratoire 2025 par horizon"))
        sh = shadow.copy()
        sh["model_label"] = sh.model.map(metric_label)
        st.dataframe(sh.rename(columns={"horizon_months":tr("الأفق (شهر)","Horizon (mois)"),"model_label":tr("النموذج","Modèle"),"n_origins":tr("عدد الأصول","Origines"),"MAE_MUSD":"MAE (MUSD)","RMSE_MUSD":"RMSE (MUSD)","bias_actual_minus_forecast_MUSD":tr("الانحياز (الفعلي−المتنبأ)","Biais (réel−prévu)"),"direction_accuracy_pct":tr("دقة الاتجاه %","Précision directionnelle %")})[[tr("الأفق (شهر)","Horizon (mois)"),tr("النموذج","Modèle"),tr("عدد الأصول","Origines"),"MAE (MUSD)","RMSE (MUSD)",tr("الانحياز (الفعلي−المتنبأ)","Biais (réel−prévu)"),tr("دقة الاتجاه %","Précision directionnelle %")]], use_container_width=True, hide_index=True)
        st.caption(tr("الاختبار ظلي لأن مصدر 2025 يحتاج إلى مصالحة. كل أفق شمل 12 أصل تنبؤ، وفحص عدم التسرب ناجح. النتائج لا تُستخدم بعد لاعتماد نموذج إنتاج.", "Backtest exploratoire car la source 2025 doit être réconciliée. Chaque horizon comprend 12 origines ; les contrôles de fuite sont réussis. Ces résultats ne valident pas un modèle de production."))
        st.markdown("---")
        st.subheader(tr("تجربة التعلم العميق: GRU متعدد المخرجات", "Expérience deep learning : GRU multi-sorties"))
        if not gru_eval.empty:
            gh = st.selectbox(tr("أفق GRU", "Horizon GRU"), sorted(gru_eval.horizon_months.unique()), key="gru_horizon")
            gm = gru_eval[gru_eval.horizon_months == gh].copy()
            st.dataframe(gm, use_container_width=True, hide_index=True)
            st.warning(tr("هذه تجربة بحثية أولية على 48 أصل تنبؤ (2021–2024). في الاختبارات الحالية لم يتفوق GRU متعدد المخرجات على Persistence في خطأ الميزان التجاري أو دقة اتجاهه؛ لذلك لا يدخل بعد في التنبؤ المعتمد أو Smart Ensemble.", "Pilote de recherche sur 48 origines (2021–2024). Dans les tests actuels, le GRU multi-sorties ne dépasse pas Persistence pour l'erreur du solde ni sa précision directionnelle ; il n'est donc pas intégré à la prévision validée ni au Smart Ensemble."))
        else:
            st.info(tr("نتائج تجربة GRU غير متاحة في هذه installation.", "Résultats GRU indisponibles dans cette installation."))

with pages[3]:
    st.subheader(tr("بيانات 2025 الرسمية ومرجع 2026", "Données officielles 2025 et référence 2026"))
    st.markdown(tr("**ONS — النصف الأول 2025 (مليار دينار):** الصادرات 3,055.6؛ الواردات 3,767.0؛ الميزان −711.5. بيانات النصف الأول 2025 مؤقتة.", "**ONS — premier semestre 2025 (milliards DZD) :** exportations 3 055,6 ; importations 3 767,0 ; solde −711,5. Les données du S1 2025 sont provisoires."))
    st.markdown("Source : [ONS, Indices du commerce extérieur de marchandises — S1 2025](https://www.ons.dz/IMG/pdf/indice_commerce_exterieur_s1_2025.pdf)")
    st.markdown(tr("**2026 — يناير إلى يوليو:** قيم شهرية عالمية من World Flows / IMF، مقربة إلى 0.1 مليار دولار. لا تُستخدم للتدريب أو التحقق الدقيق.", "**2026 — janvier à juillet :** données mensuelles mondiales World Flows / IMF, arrondies à 0,1 milliard USD. Non utilisées pour l'entraînement ou une validation précise."))
    chart = px.line(ref26, x="date", y=["exports_musd_rounded", "imports_musd_rounded"], labels={"value":"MUSD", "date":tr("الشهر","Mois"), "variable":""}, title=tr("التجارة السلعية العالمية — مرجع مقرب", "Commerce mondial de marchandises — référence arrondie"))
    st.plotly_chart(chart, use_container_width=True, theme=None)
    st.dataframe(ref26[["period","exports_musd_rounded","imports_musd_rounded","trade_balance_musd_rounded","status"]], use_container_width=True, hide_index=True)
    st.markdown("Source : [World Flows — Algeria trade](https://worldflows.org/trade/algeria) · [IMF IMTS dataset](https://data.imf.org/Datasets/IMTS)")
    st.warning(tr("بيانات الولايات المتحدة الثنائية إلى سبتمبر 2026 لا تمثل إجمالي تجارة الجزائر؛ لذلك لا ندمجها في سلسلة التجارة العالمية.", "Les données bilatérales États-Unis–Algérie jusqu'en septembre 2026 ne représentent pas le commerce total de l'Algérie ; elles ne sont donc pas fusionnées."))

with pages[4]:
    st.subheader(tr("ما الذي يمنع إصدار توقع 2027 الآن؟", "Pourquoi ne pas publier une prévision 2027 maintenant ?"))
    blockers = [
        tr("سلسلة التجارة العالمية الشهرية الدقيقة لعام 2026 غير مكتملة في المصادر التي تم التحقق منها.", "La série mensuelle mondiale précise pour 2026 est incomplète dans les sources vérifiées."),
        tr("بيانات 2025 تحتاج إلى توحيد التغطية والتقييم والتوقيت مع بيانات ONS.", "Les données 2025 doivent être harmonisées avec l'ONS en couverture, valorisation et calendrier."),
        tr("إطار التنبؤ الحالي يستهدف الميزان التجاري فقط؛ يجب بناء نموذجين للصادرات والواردات ثم اشتقاق الميزان منهما.", "Le cadre actuel prédit uniquement le solde ; il faut modéliser séparément exportations et importations puis en déduire le solde."),
        tr("لم يثبت بعد تفوق DLinear على Persistence خارج العينة في اختبار 2025 الظلي.", "La supériorité du DLinear sur Persistence n'est pas démontrée dans le backtest exploratoire 2025."),
    ]
    for item in blockers: st.markdown(f"- {item}")
    st.subheader(tr("قواعد المنهجية", "Règles méthodologiques"))
    st.markdown(tr(
        "- الهدف النهائي: TB = الصادرات − الواردات.\n- المقاييس: MAE وRMSE والانحياز ودقة الاتجاه.\n- Persistence مرجع إلزامي.\n- أربعة أنماط محفوظة: الأساسي، الاقتصادي الموسّع، الجيوسياسي، والمزيج الذكي.\n- لا حذف للمتغيرات؛ نختبر صيغها وتأخيراتها واختيارها داخل نافذة التدريب فقط.\n- فواصل عدم اليقين وسيناريوهات شرطية لا تُعرض كتوقعات مؤكدة.",
        "- Cible finale : TB = exportations − importations.\n- Mesures : MAE, RMSE, biais et précision directionnelle.\n- Persistence reste la référence obligatoire.\n- Quatre modes : base, économique élargi, géopolitique et ensemble intelligent.\n- Aucune variable n'est supprimée ; transformations, retards et sélection sont testés dans la fenêtre d'entraînement.\n- Les intervalles d'incertitude et scénarios conditionnels ne sont pas des certitudes."
    ))
    st.caption(tr("التقرير التفصيلي موجود في ملف DATA_AUDIT_AND_SHADOW_BACKTEST_2026-12-05.md داخل الحزمة.", "Le rapport détaillé se trouve dans DATA_AUDIT_AND_SHADOW_BACKTEST_2026-12-05.md dans le paquet."))


with pages[5]:
    st.subheader(tr(
        "التوقعات الشهرية للصادرات والواردات والميزان التجاري",
        "Previsions mensuelles des exportations, importations et du solde"
    ))

    forecast_path = os.path.join(
        ROOT, "results", "ECONOVA_MONTHLY_FORECASTS_2026_2027.csv"
    )
    performance_path = os.path.join(
        ROOT, "results", "econova_weighted_ensemble_holdout.csv"
    )
    weights_path = os.path.join(
        ROOT, "results", "econova_ensemble_weights_2021_2022.csv"
    )

    if os.path.exists(forecast_path):
        fc = pd.read_csv(forecast_path, encoding="utf-8-sig")
        fc["date"] = pd.to_datetime(fc["target"], format="%Y-%m")
        fc = fc.sort_values("date").reset_index(drop=True)

        st.info(tr(
            "هذه توقعات استكشافية انطلاقاً من بيانات مرجعية تصل إلى أغسطس 2026، وليست قيماً فعلية أو بيانات رسمية نهائية. الأفق المختبَر تاريخياً يصل إلى 12 شهراً.",
            "Ces previsions sont exploratoires et utilisent des donnees de reference jusqu'en aout 2026. Elles ne representent pas des valeurs reelles ni des donnees officielles definitives. L'horizon teste historiquement va jusqu'a 12 mois."
        ))

        st.caption(
            tr("تاريخ الانطلاق: ", "Origine : ")
            + str(fc["origin"].iloc[0])
            + " | "
            + tr("عدد الأشهر: ", "Nombre de mois : ")
            + str(len(fc))
        )

        all_years = tr("كل السنوات", "Toutes les annees")
        years = [all_years] + sorted(fc["date"].dt.year.unique().tolist())

        chosen_year = st.selectbox(
            tr("السنة المعروضة", "Annee affichee"),
            years,
            key="econova_monthly_forecast_year"
        )

        view = fc.copy() if chosen_year == all_years else fc[
            fc["date"].dt.year == int(chosen_year)
        ].copy()

        if not view.empty:
            last = view.iloc[-1]

            st.caption(tr(
                "المؤشرات التالية تخص آخر شهر في الفترة المعروضة.",
                "Les indicateurs correspondent au dernier mois de la periode affichee."
            ))

            a, b, c = st.columns(3)
            a.metric(
                tr("الصادرات المتوقعة", "Exportations prevues"),
                f'{last["exports_MUSD"]:,.2f} MUSD'
            )
            b.metric(
                tr("الواردات المتوقعة", "Importations prevues"),
                f'{last["imports_MUSD"]:,.2f} MUSD'
            )
            c.metric(
                tr("الميزان التجاري المتوقع", "Solde commercial prevu"),
                f'{last["trade_balance_MUSD"]:,.2f} MUSD'
            )

            trade_chart = px.line(
                view,
                x="date",
                y=["exports_MUSD", "imports_MUSD"],
                markers=True,
                labels={
                    "date": tr("الشهر", "Mois"),
                    "value": "MUSD",
                    "variable": tr("المؤشر", "Indicateur")
                },
                title=tr(
                    "المسار المتوقع للصادرات والواردات",
                    "Evolution prevue des exportations et importations"
                )
            )
            st.plotly_chart(
                trade_chart, use_container_width=True, theme=None
            )

            balance_chart = px.line(
                view,
                x="date",
                y="trade_balance_MUSD",
                markers=True,
                labels={
                    "date": tr("الشهر", "Mois"),
                    "trade_balance_MUSD": "MUSD"
                },
                title=tr(
                    "مسار الميزان التجاري المتوقع",
                    "Evolution prevue du solde commercial"
                )
            )
            balance_chart.add_hline(y=0, line_dash="dash")
            st.plotly_chart(
                balance_chart, use_container_width=True, theme=None
            )

            shown = view[[
                "target",
                "horizon",
                "weights_source_horizon",
                "exports_MUSD",
                "imports_MUSD",
                "trade_balance_MUSD",
                "status",
                "validation_scope"
            ]].copy()

            shown["status"] = shown["status"].map({
                "Deficit": tr("عجز", "Deficit"),
                "Surplus": tr("فائض", "Excedent")
            }).fillna(shown["status"])

            shown["validation_scope"] = shown["validation_scope"].map({
                "Within tested 12-month horizon":
                    tr("ضمن الأفق المختبَر", "Dans l'horizon teste"),
                "Beyond tested horizon - exploratory":
                    tr("استكشافي خارج الأفق المختبَر", "Exploratoire hors horizon teste")
            }).fillna(shown["validation_scope"])

            shown.columns = [
                tr("الشهر", "Mois"),
                tr("الأفق (شهر)", "Horizon (mois)"),
                tr("أفق مصدر الأوزان", "Horizon source des poids"),
                tr("الصادرات MUSD", "Exportations MUSD"),
                tr("الواردات MUSD", "Importations MUSD"),
                tr("الميزان MUSD", "Solde MUSD"),
                tr("الحالة", "Statut"),
                tr("نطاق التحقق", "Portee de validation")
            ]

            st.subheader(tr("جدول التوقعات الشهرية", "Tableau des previsions mensuelles"))
            st.dataframe(
                shown.round(2),
                use_container_width=True,
                hide_index=True
            )

        st.divider()
        st.subheader(tr(
            "تقييم الأداء: Weighted Ensemble مقابل Persistence",
            "Evaluation : Weighted Ensemble face a Persistence"
        ))

        if os.path.exists(performance_path):
            perf = pd.read_csv(performance_path)
            perf_view = perf.copy()

            perf_view["method"] = perf_view["method"].map({
                "Weighted Ensemble": "Weighted Ensemble",
                "Persistence": "Persistence"
            })

            perf_view = perf_view.rename(columns={
                "horizon": tr("الأفق (شهر)", "Horizon (mois)"),
                "method": tr("المنهج", "Methode"),
                "n": tr("عدد المشاهدات", "Nombre d'observations"),
                "MAE": "MAE",
                "RMSE": "RMSE",
                "Bias": tr("الانحياز", "Biais"),
                "Direction_Accuracy": tr("دقة الاتجاه %", "Precision directionnelle %")
            })

            st.dataframe(
                perf_view.round(2),
                use_container_width=True,
                hide_index=True
            )

            st.caption(tr(
                "نتائج الاختبار الزمني المنفصل للفترة 2023–2024، بعد تعلم الأوزان من 2021–2022. الانحياز = التوقع − القيمة الفعلية. هذه نتائج تاريخية وليست ضماناً للأداء المستقبلي.",
                "Test chronologique separe sur 2023–2024, avec des poids appris sur 2021–2022. Le biais = prevision moins valeur reelle. Ces resultats historiques ne garantissent pas les performances futures."
            ))
        else:
            st.warning(tr(
                "ملف تقييم الأداء غير موجود.",
                "Fichier d'evaluation des performances introuvable."
            ))

        st.divider()
        st.subheader(tr("أوزان النماذج في المزيج الذكي", "Poids des modeles dans l'ensemble intelligent"))

        if os.path.exists(weights_path):
            weights_df = pd.read_csv(weights_path)

            available_horizons = sorted(
                weights_df["horizon"].unique().tolist()
            )

            selected_weight_horizon = st.selectbox(
                tr("أفق الأوزان", "Horizon des poids"),
                available_horizons,
                key="econova_weights_horizon"
            )

            selected_weights = weights_df[
                weights_df["horizon"] == selected_weight_horizon
            ].copy()

            for series_name, series_label in [
                ("exports_musd", tr("الصادرات", "Exportations")),
                ("imports_musd", tr("الواردات", "Importations"))
            ]:
                st.markdown(f"**{series_label}**")
                series_weights = selected_weights[
                    selected_weights["series"] == series_name
                ][["model", "calibration_MAE", "weight"]].copy()

                series_weights = series_weights.rename(columns={
                    "model": tr("النموذج", "Modele"),
                    "calibration_MAE": "Calibration MAE",
                    "weight": tr("الوزن", "Poids")
                })

                st.dataframe(
                    series_weights.round(4),
                    use_container_width=True,
                    hide_index=True
                )

            st.caption(tr(
                "الأوزان مستخلصة من أخطاء المعايرة خلال 2021–2022، وتُطبق على التوقعات. في الأشهر الوسيطة استُخدم أقرب أفق متاح من 1 و3 و6 و12 شهراً.",
                "Les poids sont calcules a partir des erreurs de calibration 2021–2022. Pour les horizons intermediaires, l'horizon disponible le plus proche parmi 1, 3, 6 et 12 mois est utilise."
            ))
        else:
            st.warning(tr(
                "ملف أوزان النماذج غير موجود.",
                "Fichier des poids des modeles introuvable."
            ))

        st.warning(tr(
            "الأشهر من سبتمبر إلى ديسمبر 2027 (الآفاق 13–16) تقع خارج نطاق الاختبار التاريخي، ولذلك تعرض بوصفها توقعات استكشافية فقط.",
            "Les mois de septembre a decembre 2027 (horizons 13–16) sont hors de la periode de validation historique et sont presentes a titre exploratoire."
        ))

    else:
        st.error(tr(
            "ملف التوقعات الشهرية غير موجود. شغّل econova_final_weighted_forecast.py أولاً.",
            "Fichier des previsions mensuelles introuvable. Executez d'abord econova_final_weighted_forecast.py."
        ))
st.divider()
st.caption("ECONOVA · Prototype de recherche · données, tests et limites explicités")
