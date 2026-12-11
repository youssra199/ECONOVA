from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "usa" / "ECONOVA_USA_Monthly_Trade_1999_2026_Oct.csv"


def render_usa_mode(tr):
    st.info(tr(
        "تعتمد هذه الوحدة على إجمالي الصادرات والواردات السلعية الأمريكية مع العالم فقط. لا تُدمج بيانات الجزائر أو بيانات الشركاء والمنتجات أو المتغيرات الخارجية.",
        "This module uses only total U.S. goods exports and imports with the world. Algerian data, partner/product data and external predictors are not mixed in."
    ))

    if not DATA.exists():
        st.error(tr("ملف بيانات الولايات المتحدة غير موجود.", "The U.S. dataset file was not found."))
        st.code(
            'python prepare_usa_data.py --exports "$env:USERPROFILE\\Downloads\\IDS0182-Hist\\IDS0182_Exports_Historical.XLSX" --imports "$env:USERPROFILE\\Downloads\\IDS0182-Hist\\IDS0182_Imports_Historical.XLSX"',
            language="powershell"
        )
        st.stop()

    d = pd.read_csv(DATA, parse_dates=["period"]).sort_values("period")
    required = {"period", "exports_musd", "imports_musd", "trade_balance_musd"}
    missing = required - set(d.columns)
    if missing:
        st.error(tr("أعمدة أساسية مفقودة: ", "Missing required columns: ") + ", ".join(sorted(missing)))
        st.stop()

    d["trade_balance_musd"] = d["exports_musd"] - d["imports_musd"]
    d["year"] = d["period"].dt.year
    d["month"] = d["period"].dt.month
    latest = d.iloc[-1]

    tabs = st.tabs([
        tr("لوحة المؤشرات", "Tableau de bord"),
        tr("التدفقات التجارية", "Flux commerciaux"),
        tr("مختبر النماذج", "Laboratoire des modèles"),
        tr("تدقيق 2025–2026", "Audit 2025–2026"),
        tr("المنهجية والجاهزية", "Méthodologie et préparation"),
        tr("\u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0645\u0633\u062a\u0642\u0628\u0644\u064a\u0629", "Future forecasts"),
    ])

    with tabs[0]:
        st.subheader(tr("ملخص التجارة السلعية الأمريكية", "Synthèse du commerce américain de marchandises"))
        a, b, c, e = st.columns(4)
        a.metric(tr("الصادرات", "Exportations"), f"{latest.exports_musd:,.1f} MUSD")
        b.metric(tr("الواردات", "Importations"), f"{latest.imports_musd:,.1f} MUSD")
        c.metric(
            tr("الميزان التجاري", "Solde commercial"),
            f"{latest.trade_balance_musd:,.1f} MUSD",
            tr("فائض" if latest.trade_balance_musd >= 0 else "عجز",
               "Excédent" if latest.trade_balance_musd >= 0 else "Déficit")
        )
        e.metric(tr("المشاهدات الشهرية", "Observations mensuelles"), f"{len(d):,}",
                 f"{d.period.min():%Y-%m} – {d.period.max():%Y-%m}")
        st.subheader(tr("تطور الصادرات والواردات", "Évolution des exportations et importations"))
        st.plotly_chart(
            px.line(d, x="period", y=["exports_musd", "imports_musd"],
                    labels={"period": tr("الشهر", "Mois"), "value": "MUSD", "variable": ""},
                    title=tr("التجارة السلعية الشهرية الأمريكية", "Commerce mensuel américain de marchandises")),
            use_container_width=True
        , theme=None)
        st.subheader(tr("الميزان التجاري الأمريكي", "Solde commercial américain"))
        fig = px.line(d, x="period", y="trade_balance_musd",
                      labels={"period": tr("الشهر", "Mois"), "trade_balance_musd": "MUSD"})
        fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True, theme=None)
        st.caption(tr(
            "المصدر: BEA IDS-0182؛ سلع فقط، أساس Census، غير معدلة موسمياً (NSA)، والقيم بمليون دولار. الميزان = الصادرات − الواردات.",
            "Source : BEA IDS-0182 ; marchandises uniquement, base Census, non désaisonnalisé (NSA), en millions USD. Solde = exportations − importations."
        ))

    with tabs[1]:
        st.subheader(tr("تحليل التدفقات التجارية", "Analyse des flux commerciaux"))
        years = (int(d.year.min()), int(d.year.max()))
        selected_years = st.slider(tr("الفترة الزمنية", "Période"), years[0], years[1], years)
        v = d[d.year.between(*selected_years)]
        indicator = st.selectbox(
            tr("المؤشر", "Indicateur"),
            ["exports_musd", "imports_musd", "trade_balance_musd"],
            format_func=lambda x: {
                "exports_musd": tr("الصادرات", "Exportations"),
                "imports_musd": tr("الواردات", "Importations"),
                "trade_balance_musd": tr("الميزان التجاري", "Solde commercial")
            }[x]
        )
        fig = px.line(v, x="period", y=indicator,
                      labels={"period": tr("الشهر", "Mois"), indicator: "MUSD"})
        if indicator == "trade_balance_musd":
            fig.add_hline(y=0, line_dash="dash")
        st.plotly_chart(fig, use_container_width=True, theme=None)

        annual = d.groupby("year", as_index=False)[
            ["exports_musd", "imports_musd", "trade_balance_musd"]
        ].sum()
        st.subheader(tr("الإجماليات السنوية", "Totaux annuels"))
        st.plotly_chart(
            px.bar(annual, x="year", y=["exports_musd", "imports_musd"],
                   barmode="group", labels={"year": tr("السنة", "Année"), "value": "MUSD", "variable": ""}),
            use_container_width=True
        , theme=None)
        annual_display = annual.tail(15).copy()
        months_by_year = d.groupby("year")["month"].nunique().to_dict()
        annual_display["year"] = annual_display["year"].apply(
            lambda y: f"{int(y)} (Jan?Oct)" if int(y) == 2026 and months_by_year.get(int(y), 0) == 10 else str(int(y))
        )
        st.dataframe(annual_display, use_container_width=True, hide_index=True)
        st.download_button(
            tr("تنزيل قاعدة الولايات المتحدة CSV", "Télécharger la base USA CSV"),
            d.drop(columns=["year", "month"]).to_csv(index=False).encode("utf-8-sig"),
            "ECONOVA_USA_Monthly_Trade_1999_2026_Oct.csv",
            "text/csv"
        )

    with tabs[2]:
        st.subheader(tr(
            "مختبر التنبؤ بالنماذج الأمريكية",
            "Laboratoire de prévision américain"
        ))


        metrics_path = ROOT / "results" / "usa" / "usa_model_metrics.csv"
        seasonal_path = ROOT / "results" / "usa" / "usa_seasonal_comparison.csv"

        if not metrics_path.exists():
            st.error(tr("ملف نتائج النماذج غير موجود.", "Model metrics file not found."))
            st.stop()

        metrics = pd.read_csv(metrics_path)

        required_metrics = {
            "horizon", "model", "target", "origins",
            "MAE", "RMSE", "Bias"
        }
        if not required_metrics.issubset(metrics.columns):
            st.error(tr("بنية ملف النتائج غير مكتملة.", "Metrics file has an incomplete schema."))
            st.stop()

        horizons = sorted(metrics["horizon"].dropna().astype(int).unique())
        selected_horizon = st.selectbox(
            tr("أفق التنبؤ", "Forecast horizon"),
            horizons,
            format_func=lambda x: f"{x} " + tr("شهر", "month(s)")
        )

        current = metrics[metrics["horizon"] == selected_horizon].copy()

        st.markdown("### " + tr("مقارنة النماذج للميزان التجاري", "Trade balance model comparison"))

        # Use one authoritative source for TB comparison.
        # The seasonal file already contains Ridge and Persistence;
        # concatenating it with model_metrics would duplicate them.
        if seasonal_path.exists():
            seasonal = pd.read_csv(seasonal_path)
            tb = seasonal[
                (seasonal["horizon"].astype(int) == int(selected_horizon)) &
                (seasonal["variable"].astype(str).str.upper() == "TB")
            ].copy()

            tb = tb.rename(columns={"n": "origins"})
            tb["model"] = tb["model"].replace({
                "ridge": "Ridge",
                "persistence": "Persistence",
                "seasonal": "Seasonal"
            })
            tb = tb[["model", "origins", "MAE", "RMSE", "Bias"]]
        else:
            tb = current[current["target"] == "tb"].copy()
            tb["model"] = tb["model"].replace({
                "ridge": "Ridge",
                "persistence": "Persistence"
            })
            tb = tb[["model", "origins", "MAE", "RMSE", "Bias"]]

        if not tb.empty:
            tb = tb.drop_duplicates(subset=["model"], keep="first")

            st.dataframe(
                tb[["model", "origins", "MAE", "RMSE", "Bias"]].round(2),
                use_container_width=True,
                hide_index=True
            )

            st.plotly_chart(
                px.bar(
                    tb,
                    x="model",
                    y="MAE",
                    title=tr("Trade balance MAE comparison", "Trade balance MAE comparison"),
                    labels={
                        "model": tr("النموذج", "Modèle"),
                        "MAE": "MAE (MUSD)"
                    },
                    text_auto=".0f"
                ),
                use_container_width=True,
                theme=None
            )
        else:
            st.warning(tr(
                "No trade balance results are available for this horizon.",
                "No trade balance results for this horizon."
            ))

        st.markdown("### " + tr("أداء الصادرات والواردات والميزان", "Exports, imports and balance performance"))

        target_labels = {
            "tb": tr("الميزان التجاري", "Trade balance"),
            "exports_musd": tr("الصادرات", "Exports"),
            "imports_musd": tr("الواردات", "Imports")
        }

        current["target_label"] = current["target"].map(target_labels).fillna(current["target"])

        st.dataframe(
            current[
                ["target_label", "model", "origins", "MAE", "RMSE", "Bias"]
            ].rename(columns={
                "target_label": tr("المتغير", "Target"),
                "model": tr("النموذج", "Model"),
                "origins": tr("عدد الاختبارات", "Test origins"),
                "MAE": "MAE",
                "RMSE": "RMSE",
                "Bias": tr("الانحياز", "Bias")
            }).round(2),
            use_container_width=True,
            hide_index=True
        )

        st.warning(tr(
            "تنبيه تصنيفي: جميع أرصدة التجارة الفعلية في العينة الأمريكية سالبة. لذلك لا يمكن تقييم قدرة النموذج على اكتشاف الفائض أو الانتقال بين العجز والفائض بهذه العينة. دقة اتجاهية مرتفعة هنا لا تعني نجاحًا في التمييز بين الفئتين.",
            "Classification note: all actual trade balances in this U.S. sample are negative. This sample cannot evaluate surplus detection or deficit-surplus transitions. High directional accuracy does not demonstrate discrimination between both classes."
        ))

        st.info(tr(
            "النتائج المعروضة هي نتائج الاختبار التاريخي المتحرك المحفوظة. تفوق Ridge في بعض الآفاق لا يعني تفوقه في جميع الآفاق، ولا يعتمد النموذج تلقائيًا دون تقييم إضافي.",
            "Displayed results come from the saved rolling historical evaluation. Ridge performs better at some horizons, not all; no model is automatically approved without further evaluation."
        ))

    with tabs[5]:
        st.subheader(tr(
            "\u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u062e\u0627\u0635\u0629 \u0628\u0627\u0644\u0648\u0644\u0627\u064a\u0627\u062a \u0627\u0644\u0645\u062a\u062d\u062f\u0629: \u0646\u0648\u0641\u0645\u0628\u0631 2026 \u2013 \u062f\u064a\u0633\u0645\u0628\u0631 2027",
            "\u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u062e\u0627\u0635\u0629 \u0628\u0627\u0644\u0648\u0644\u0627\u064a\u0627\u062a \u0627\u0644\u0645\u062a\u062d\u062f\u0629: \u0646\u0648\u0641\u0645\u0628\u0631 2026 \u2013 \u062f\u064a\u0633\u0645\u0628\u0631 2027"
        ))

        forecast_path = ROOT / "results" / "usa" / "usa_monthly_forecast_bias_corrected_v3.csv"

        if not forecast_path.exists():
                st.error(tr("\u0645\u0644\u0641 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0645\u0635\u062d\u062d\u0629 \u063a\u064a\u0631 \u0645\u0648\u062c\u0648\u062f.", "\u0645\u0644\u0641 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0645\u0635\u062d\u062d\u0629 \u063a\u064a\u0631 \u0645\u0648\u062c\u0648\u062f."))
        else:
            future = pd.read_csv(forecast_path)
            future["target_period"] = pd.to_datetime(future["target_period"])

            future = future[
                (future["target_period"] >= "2026-11-01") &
                (future["target_period"] <= "2027-12-01")
            ].copy()

            required_future = [
                "target_period",
                "exports_musd_ridge_bias_corrected",
                "imports_musd_ridge_bias_corrected",
                "tb_ridge_bias_corrected"
            ]

            if not set(required_future).issubset(future.columns):
                st.error(tr("\u0623\u0639\u0645\u062f\u0629 \u0628\u064a\u0627\u0646\u0627\u062a \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u063a\u064a\u0631 \u0645\u0643\u062a\u0645\u0644\u0629.", "\u0623\u0639\u0645\u062f\u0629 \u0628\u064a\u0627\u0646\u0627\u062a \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u063a\u064a\u0631 \u0645\u0643\u062a\u0645\u0644\u0629."))
            elif future.empty:
                st.warning(tr("\u0644\u0627 \u062a\u0648\u062c\u062f \u062a\u0646\u0628\u0624\u0627\u062a \u0644\u0644\u0641\u062a\u0631\u0629 \u0627\u0644\u0645\u0637\u0644\u0648\u0628\u0629.", "\u0644\u0627 \u062a\u0648\u062c\u062f \u062a\u0646\u0628\u0624\u0627\u062a \u0644\u0644\u0641\u062a\u0631\u0629 \u0627\u0644\u0645\u0637\u0644\u0648\u0628\u0629."))
            else:
                future = future.sort_values("target_period").reset_index(drop=True)

                future = future.rename(columns={
                    "exports_musd_ridge_bias_corrected": "exports_forecast_musd",
                    "imports_musd_ridge_bias_corrected": "imports_forecast_musd",
                    "tb_ridge_bias_corrected": "trade_balance_forecast_musd"
                })

                first = future.iloc[0]
                last = future.iloc[-1]

                st.caption(tr(
                    "\u0622\u062e\u0631 \u0645\u0634\u0627\u0647\u062f\u0629 \u0641\u0639\u0644\u064a\u0629: \u0623\u0643\u062a\u0648\u0628\u0631 2026. \u062a\u0639\u062a\u0645\u062f \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0639\u0644\u0649 \u0646\u0645\u0648\u0630\u062c Ridge \u0645\u0639 \u062a\u0635\u062d\u064a\u062d \u0645\u062a\u062d\u0631\u0643 \u0644\u0644\u0627\u0646\u062d\u064a\u0627\u0632. \u0627\u0644\u0642\u064a\u0645 \u062a\u0642\u062f\u064a\u0631\u064a\u0629 \u0648\u0644\u064a\u0633\u062a \u0628\u064a\u0627\u0646\u0627\u062a \u0631\u0633\u0645\u064a\u0629.",
                    "Derni?re observation r?elle : octobre 2026. Les pr?visions utilisent Ridge avec une correction glissante du biais. Les valeurs sont estimatives, en millions USD, et ne sont pas des donn?es officielles."
                ))

                c1, c2, c3 = st.columns(3)
                c1.metric(
                    tr("\u0635\u0627\u062f\u0631\u0627\u062a \u062f\u064a\u0633\u0645\u0628\u0631 2027", "Exportations de d?cembre 2027"),
                    f"{last['exports_forecast_musd']:,.0f} MUSD"
                )
                c2.metric(
                    tr("\u0648\u0627\u0631\u062f\u0627\u062a \u062f\u064a\u0633\u0645\u0628\u0631 2027", "Importations de d\u00e9cembre 2027"),
                    f"{last['imports_forecast_musd']:,.0f} MUSD"
                )
                c3.metric(
                    tr("\u0627\u0644\u0645\u064a\u0632\u0627\u0646 \u0627\u0644\u062a\u062c\u0627\u0631\u064a \u0641\u064a \u062f\u064a\u0633\u0645\u0628\u0631 2027", "Balance commerciale en d?cembre 2027"),
                    f"{last['trade_balance_forecast_musd']:,.0f} MUSD",
                    tr("\u0627\u0644\u0639\u062c\u0632 \u0627\u0644\u0645\u062a\u0648\u0642\u0639" if last["trade_balance_forecast_musd"] < 0 else "\u0627\u0644\u0641\u0627\u0626\u0636 \u0627\u0644\u0645\u062a\u0648\u0642\u0639",
                       "D?ficit pr?vu" if last['trade_balance_forecast_musd'] < 0 else "Exc?dent pr?vu")
                )

                st.markdown("---")
                st.subheader(tr("\u0645\u0633\u0627\u0631 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0634\u0647\u0631\u064a\u0629", "Trajectoire des pr?visions mensuelles"))

                flow_chart = px.line(
                    future,
                    x="target_period",
                    y=["exports_forecast_musd", "imports_forecast_musd"],
                    markers=True,
                    labels={
                        "target_period": tr("\u0627\u0644\u0634\u0647\u0631", "Mois"),
                        "value": "MUSD",
                        "variable": tr("\u0627\u0644\u062a\u062f\u0641\u0642 \u0627\u0644\u062a\u062c\u0627\u0631\u064a", "\u0627\u0644\u062a\u062f\u0641\u0642 \u0627\u0644\u062a\u062c\u0627\u0631\u064a")
                    },
                    title=tr("\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0635\u0627\u062f\u0631\u0627\u062a \u0648\u0627\u0644\u0648\u0627\u0631\u062f\u0627\u062a", "\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0635\u0627\u062f\u0631\u0627\u062a \u0648\u0627\u0644\u0648\u0627\u0631\u062f\u0627\u062a")
                )
                st.plotly_chart(flow_chart, use_container_width=True, theme=None)

                balance_chart = px.line(
                    future,
                    x="target_period",
                    y="trade_balance_forecast_musd",
                    markers=True,
                    labels={
                        "target_period": tr("\u0627\u0644\u0634\u0647\u0631", "Mois"),
                        "trade_balance_forecast_musd": "MUSD"
                    },
                    title=tr("\u0627\u0644\u0645\u064a\u0632\u0627\u0646 \u0627\u0644\u062a\u062c\u0627\u0631\u064a \u0627\u0644\u0645\u062a\u0648\u0642\u0639", "Balance commerciale pr?vue")
                )
                balance_chart.add_hline(y=0, line_dash="dash")
                st.plotly_chart(balance_chart, use_container_width=True, theme=None)

                st.subheader(tr("\u0645\u0633\u0627\u0631 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0634\u0647\u0631\u064a\u0629", "Tableau des pr?visions mensuelles"))

                display = future[[
                    "target_period",
                    "exports_forecast_musd",
                    "imports_forecast_musd",
                    "trade_balance_forecast_musd"
                ]].copy()

                display["target_period"] = display["target_period"].dt.strftime("%Y-%m")
                display = display.rename(columns={
                    "target_period": tr("\u0627\u0644\u0634\u0647\u0631", "Mois"),
                    "exports_forecast_musd": tr("\u0627\u0644\u0635\u0627\u062f\u0631\u0627\u062a \u0627\u0644\u0645\u062a\u0648\u0642\u0639\u0629 (\u0645\u0644\u064a\u0648\u0646 \u062f\u0648\u0644\u0627\u0631)", "Exportations pr?vues (millions USD)"),
                    "imports_forecast_musd": tr("\u0627\u0644\u0648\u0627\u0631\u062f\u0627\u062a \u0627\u0644\u0645\u062a\u0648\u0642\u0639\u0629 (\u0645\u0644\u064a\u0648\u0646 \u062f\u0648\u0644\u0627\u0631)", "Importations pr\u00e9vues (millions USD)"),
                    "trade_balance_forecast_musd": tr("\u0627\u0644\u0645\u064a\u0632\u0627\u0646 \u0627\u0644\u062a\u062c\u0627\u0631\u064a (\u0645\u0644\u064a\u0648\u0646 \u062f\u0648\u0644\u0627\u0631)", "Balance commerciale (millions USD)")
                })

                st.dataframe(
                    display.round(2),
                    use_container_width=True,
                    hide_index=True
                )

                st.download_button(
                    tr("\u062a\u062d\u0645\u064a\u0644 \u0645\u0644\u0641 \u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0648\u0644\u0627\u064a\u0627\u062a \u0627\u0644\u0645\u062a\u062d\u062f\u0629 CSV", "\u062a\u062d\u0645\u064a\u0644 \u0645\u0644\u0641 \u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0648\u0644\u0627\u064a\u0627\u062a \u0627\u0644\u0645\u062a\u062d\u062f\u0629 CSV"),
                    display.to_csv(index=False).encode("utf-8-sig"),
                    "ECONOVA_USA_Forecasts_Nov2026_Dec2027.csv",
                    "text/csv"
                )

                st.markdown("---")
                st.subheader(tr("\u062a\u0642\u064a\u064a\u0645 \u062a\u0635\u062d\u064a\u062d \u0627\u0644\u0627\u0646\u062d\u064a\u0627\u0632", "?valuation de la correction du biais"))

                correction = pd.DataFrame([
                    [1, 3.24],
                    [3, 4.33],
                    [6, 7.73],
                    [12, 17.95],
                    [24, 31.72]
                ], columns=["horizon", "improvement_pct"])

                correction["horizon"] = correction["horizon"].astype(str) + " " + tr("\u0623\u0634\u0647\u0631", "mois")
                correction = correction.rename(columns={
                    "horizon": tr("\u0623\u0641\u0642 \u0627\u0644\u062a\u0646\u0628\u0624", "\u0623\u0641\u0642 \u0627\u0644\u062a\u0646\u0628\u0624"),
                    "improvement_pct": tr("\u0646\u0633\u0628\u0629 \u062a\u062d\u0633\u0646 MAE (%)", "Am?lioration du MAE (%)")
                })

                st.dataframe(correction, use_container_width=True, hide_index=True)

                st.info(tr(
                    "\u0623\u0638\u0647\u0631 \u0627\u0644\u062a\u0642\u064a\u064a\u0645 \u0627\u0644\u062a\u0627\u0631\u064a\u062e\u064a \u062e\u0627\u0631\u062c \u0627\u0644\u0639\u064a\u0646\u0629 \u0627\u0646\u062e\u0641\u0627\u0636 \u0645\u062a\u0648\u0633\u0637 \u0627\u0644\u062e\u0637\u0623 \u0627\u0644\u0645\u0637\u0644\u0642 (MAE) \u0644\u0644\u0645\u064a\u0632\u0627\u0646 \u0627\u0644\u062a\u062c\u0627\u0631\u064a \u0645\u0639 Ridge \u0628\u0639\u062f \u062a\u0635\u062d\u064a\u062d \u0627\u0644\u0627\u0646\u062d\u064a\u0627\u0632 \u0627\u0644\u0645\u062a\u062d\u0631\u0643 \u0641\u064a \u062c\u0645\u064a\u0639 \u0627\u0644\u0622\u0641\u0627\u0642 \u0627\u0644\u0645\u062e\u062a\u0628\u0631\u0629. \u062a\u0631\u0627\u0648\u062d \u0627\u0644\u062a\u062d\u0633\u0646 \u0628\u064a\u0646 3.24% \u064831.72%. \u0648\u0644\u0627 \u062a\u0636\u0645\u0646 \u0647\u0630\u0647 \u0627\u0644\u0646\u062a\u064a\u062c\u0629 \u0627\u0644\u062a\u0627\u0631\u064a\u062e\u064a\u0629 \u062f\u0642\u0629 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0627\u0644\u0645\u0633\u062a\u0642\u0628\u0644\u064a\u0629.",
                    "L??valuation historique hors ?chantillon montre une baisse de l?erreur absolue moyenne (MAE) de la balance commerciale avec Ridge apr?s correction du biais, pour tous les horizons test?s. L?am?lioration varie de 3,24 % ? 31,72 %. Ce r?sultat historique ne garantit pas la pr?cision des pr?visions futures."
                ))

                st.warning(tr(
                    "\u062a\u0634\u064a\u0631 \u0627\u0644\u062a\u0646\u0628\u0624\u0627\u062a \u0625\u0644\u0649 \u0627\u0633\u062a\u0645\u0631\u0627\u0631 \u0627\u0644\u0639\u062c\u0632 \u0627\u0644\u062a\u062c\u0627\u0631\u064a \u062e\u0644\u0627\u0644 \u0627\u0644\u0641\u062a\u0631\u0629 \u0627\u0644\u0645\u0639\u0631\u0648\u0636\u0629. \u0647\u0630\u0647 \u062a\u0642\u062f\u064a\u0631\u0627\u062a \u0648\u0644\u064a\u0633\u062a \u062a\u0648\u0642\u0639\u0627\u062a \u0631\u0633\u0645\u064a\u0629 \u0635\u0627\u062f\u0631\u0629 \u0639\u0646 \u0627\u0644\u062d\u0643\u0648\u0645\u0629 \u0627\u0644\u0623\u0645\u0631\u064a\u0643\u064a\u0629.",
                    "Les pr?visions indiquent un d?ficit commercial continu sur la p?riode pr?sent?e. Il s?agit d?estimations et non de pr?visions officielles du gouvernement am?ricain."
                ))


    with tabs[3]:
        st.subheader(tr("تدقيق البيانات وتغطيتها الزمنية", "Audit et couverture temporelle"))
        checks = pd.DataFrame([
            [tr("عدد المشاهدات", "Nombre d'observations"), len(d)],
            [tr("أول شهر", "Premier mois"), f"{d.period.min():%Y-%m}"],
            [tr("آخر شهر", "Dernier mois"), f"{d.period.max():%Y-%m}"],
            [tr("القيم المفقودة", "Valeurs manquantes"), int(d[["exports_musd", "imports_musd"]].isna().sum().sum())],
            [tr("الأشهر المكررة", "Mois dupliqués"), int(d.period.duplicated().sum())],
            [tr("أقصى خطأ في هوية الميزان", "Erreur maximale de l'identité du solde"),
             f"{(d.trade_balance_musd - (d.exports_musd - d.imports_musd)).abs().max():.8f}"],
        ], columns=[tr("الفحص", "Contrôle"), tr("النتيجة", "Résultat")])
        st.dataframe(checks, use_container_width=True, hide_index=True)
        st.info(tr(
            "The series covers January 1999 to October 2026 (334 monthly observations). 2026 data are partial and cover January to October only.",
            "The series covers January 1999 to October 2026 (334 monthly observations). 2026 data are partial and cover January to October only."
        ))
        st.dataframe(d.tail(12), use_container_width=True, hide_index=True)

    with tabs[4]:
        st.subheader(tr("المنهجية والجاهزية", "Méthodologie et préparation"))
        st.markdown(tr(
            """
**نطاق البيانات**
- الدولة: الولايات المتحدة الأمريكية.
- المصدر: BEA، جدول IDS-0182 التاريخي.
- التغطية: جانفي 1999 – ديسمبر 2025، بيانات شهرية.
- المتغيرات: الصادرات السلعية الإجمالية، الواردات السلعية الإجمالية، والميزان التجاري المحسوب.
- الوحدة: مليون دولار أمريكي (MUSD).
- التغطية: تجارة السلع فقط، أساس Census، غير معدلة موسمياً (NSA).

**قواعد بناء النموذج**
- إبقاء نموذج الولايات المتحدة مستقلاً تماماً عن نموذج الجزائر.
- مراعاة الموسمية لأن البيانات غير معدلة موسمياً.
- تقسيم زمني واختبار متحرك دون تسرب معلومات المستقبل.
- مقارنة جميع النماذج بمرجع Persistence.
- عدم عرض تنبؤ تشغيلي قبل اجتياز الاختبارات.
            """,
            """
**Périmètre des données**
- Pays : États-Unis.
 - Source : BEA IDS-0182 pour 1999?2025 et U.S. Census FT900, Exhibit 12 pour janvier?octobre 2026.
- Période : janvier 1999 – décembre 2025, fréquence mensuelle.
- Variables : exportations totales de marchandises, importations totales et solde calculé.
- Unité : millions de dollars (MUSD).
- Couverture : marchandises uniquement, base Census, non désaisonnalisée (NSA).

**Règles de modélisation**
- Garder le modèle américain totalement indépendant du modèle algérien.
- Tenir compte de la saisonnalité des données NSA.
- Utiliser une validation chronologique glissante sans fuite d'information future.
- Comparer tous les modèles à Persistence.
- Ne publier aucune prévision opérationnelle avant validation.
            """
        ))
        st.success(tr("قاعدة البيانات جاهزة للتحليل الوصفي والمرحلة الأولى من الاختبارات prédictifs.", "La base est prête pour l'analyse descriptive et la première phase des tests prédictifs."))
