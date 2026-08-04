import streamlit as st
import plotly.express as px
import pandas as pd

import data_model
import calculations
import scenarios


st.set_page_config(
    page_title="ALM & Treasury Risk Platform",
    layout="wide"
)


balance_sheet = data_model.load_balance_sheet()


st.sidebar.title("Navigation")

page = st.sidebar.selectbox(
    "Choose a page",
    [
        "Overview",
        "Balance Sheet",
        "IRRBB",
        "Liquidity Risk",
        "Funding Structure",
        "Stress Testing Lab",
    ]
)


if page == "Overview":

    st.title("ALM & Treasury Risk Platform")

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Assets",
            calculations.total_assets(balance_sheet)
        )

    with col2:
        st.metric(
            "Total Liabilities",
            calculations.total_liabilities(balance_sheet)
        )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Equity",
            calculations.total_equity(balance_sheet)
        )

    with col2:
        st.metric(
            "Loan-to-Deposit Ratio",
            round(calculations.loan_to_deposit_ratio(balance_sheet), 2)
        )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Total Loans",
            calculations.total_loans(balance_sheet)
        )

    with col2:
        st.metric(
            "Total Deposits",
            calculations.total_deposits(balance_sheet)
        )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "Run-rate NII",
            round(calculations.net_interest_income(balance_sheet), 2)
        )

    with col2:
        st.metric(
            "LCR",
            f"{calculations.lcr(balance_sheet) * 100:.1f}%"
        )


elif page == "Balance Sheet":

    st.title("Balance Sheet")

    st.dataframe(
        balance_sheet,
        use_container_width=True,
        hide_index=True
    )


elif page == "IRRBB":

    st.title("IRRBB Analysis")

    gap_table = calculations.repricing_gap(balance_sheet)

    st.subheader("Repricing Gap Table")

    st.dataframe(
        gap_table,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Repricing Gap by Bucket")

    fig_gap = px.bar(
        gap_table,
        x="repricing_bucket",
        y="repricing_gap",
        title="Repricing Gap by Repricing Bucket"
    )

    st.plotly_chart(
        fig_gap,
        use_container_width=True
    )

    st.subheader("Cumulative Repricing Gap")

    fig_cumulative_gap = px.line(
        gap_table,
        x="repricing_bucket",
        y="cumulative_gap",
        markers=True,
        title="Cumulative Repricing Gap"
    )

    st.plotly_chart(
        fig_cumulative_gap,
        use_container_width=True
    )

    st.metric(
        "Run-rate NII",
        round(
            calculations.net_interest_income(balance_sheet),
            2
        )
    )


elif page == "Liquidity Risk":

    st.title("Liquidity Risk")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Total HQLA",
            round(calculations.total_hqla(balance_sheet), 2)
        )

    with col2:
        st.metric(
            "Cash Outflows 30d",
            round(calculations.total_cash_outflows_30d(balance_sheet), 2)
        )

    with col3:
        st.metric(
            "Cash Inflows 30d",
            round(calculations.total_cash_inflows_30d(balance_sheet), 2)
        )

    col4, col5, col6 = st.columns(3)

    with col4:
        st.metric(
            "Capped Inflows 30d",
            round(calculations.capped_cash_inflows_30d(balance_sheet), 2)
        )

    with col5:
        st.metric(
            "Net Cash Outflows 30d",
            round(calculations.net_cash_outflows_30d(balance_sheet), 2)
        )

    with col6:
        st.metric(
            "LCR",
            f"{calculations.lcr(balance_sheet) * 100:.1f}%"
        )

    hqla_table = calculations.hqla_by_level(balance_sheet)

    st.subheader("HQLA by Level")

    fig_hqla = px.bar(
        hqla_table,
        x="hqla_level",
        y="adjusted_amount",
        title="HQLA by Level"
    )

    st.plotly_chart(
        fig_hqla,
        use_container_width=True
    )

    outflows_table = calculations.cash_outflows_30d(balance_sheet)

    st.subheader("Cash Outflows 30 Days")

    st.dataframe(
        outflows_table,
        use_container_width=True,
        hide_index=True
    )

    total_outflows = calculations.total_cash_outflows_30d(balance_sheet)
    capped_inflows = calculations.capped_cash_inflows_30d(balance_sheet)
    net_outflows = calculations.net_cash_outflows_30d(balance_sheet)

    net_outflows_chart = {
        "component": [
            "Cash Outflows 30d",
            "Capped Cash Inflows 30d",
            "Net Cash Outflows 30d"
        ],
        "amount": [
            total_outflows,
            capped_inflows,
            net_outflows
        ]
    }

    st.subheader("Net Cash Outflows over 30 Days")

    fig_net_outflows = px.bar(
        net_outflows_chart,
        x="component",
        y="amount",
        color="component",
        title="Net Cash Outflows over 30 Days",
        color_discrete_map={
            "Cash Outflows 30d": "red",
            "Capped Cash Inflows 30d": "green",
            "Net Cash Outflows 30d": "blue",
        }
    )

    fig_net_outflows.update_layout(
        xaxis_title="Component",
        yaxis_title="Amount"
    )

    st.plotly_chart(
        fig_net_outflows,
        use_container_width=True
    )


elif page == "Funding Structure":

    st.title("Funding Structure")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Loan-to-Deposit Ratio",
            round(calculations.loan_to_deposit_ratio(balance_sheet), 2)
        )

    with col2:
        st.metric(
            "Market Funding Dependency",
            f"{calculations.market_funding_dependency(balance_sheet) * 100:.1f}%"
        )

    with col3:
        st.metric(
            "NSFR",
            f"{calculations.nsfr(balance_sheet) * 100:.1f}%"
        )

    col1, col2 = st.columns(2)

    with col1:
        st.metric(
            "ASF",
            round(calculations.total_asf(balance_sheet), 2)
        )

    with col2:
        st.metric(
            "RSF",
            round(calculations.total_rsf(balance_sheet), 2)
        )

    funding_table = calculations.funding_mix(balance_sheet)

    st.subheader("Funding Mix")

    st.dataframe(
        funding_table,
        use_container_width=True,
        hide_index=True
    )

    fig_funding = px.pie(
        funding_table,
        names="instrument",
        values="amount",
        title="Funding Mix"
    )

    st.plotly_chart(
        fig_funding,
        use_container_width=True
    )

    st.subheader("ASF Breakdown")

    asf_table = calculations.asf_breakdown(balance_sheet)

    st.dataframe(
        asf_table,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("RSF Breakdown")

    rsf_table = calculations.rsf_breakdown(balance_sheet)

    st.dataframe(
        rsf_table,
        use_container_width=True,
        hide_index=True
    )


elif page == "Stress Testing Lab":

    st.title("Stress Testing Lab")

    scenario_name = st.selectbox(
        "Choose a stress scenario",
        [
            "Parallel Rate Up",
            "Parallel Rate Down",
            "Deposit Runoff",
            "Funding Cost Shock",
            "Combined Stress",
        ]
    )

    scenario_descriptions = {
        "Parallel Rate Up": {
            "description": "This scenario applies a +200 bps shock to rate-sensitive instruments.",
            "stressed_items": "Rate-sensitive assets and liabilities.",
            "shock": "+200 bps on instruments repricing over short-term buckets.",
            "expected_impact": "Main impact expected on Net Interest Income. LCR and NSFR may remain broadly unchanged because balance sheet amounts are not directly stressed."
        },
        "Parallel Rate Down": {
            "description": "This scenario applies a -100 bps shock to rate-sensitive instruments, with rates floored at 0%.",
            "stressed_items": "Rate-sensitive assets and liabilities.",
            "shock": "-100 bps on instruments repricing over short-term buckets.",
            "expected_impact": "Main impact expected on Net Interest Income through lower asset and liability yields."
        },
        "Deposit Runoff": {
            "description": "This scenario applies a 10% reduction to selected customer deposits.",
            "stressed_items": "Retail current accounts, savings deposits and corporate deposits.",
            "shock": "-10% on selected customer deposit balances.",
            "expected_impact": "Main impact expected on liquidity and funding metrics, especially LCR and NSFR if the balance sheet reduction is reflected in liquid assets."
        },
        "Funding Cost Shock": {
            "description": "This scenario applies a +150 bps increase to market-based funding costs.",
            "stressed_items": "Senior unsecured funding, interbank funding and secured funding.",
            "shock": "+150 bps on market-based funding instruments.",
            "expected_impact": "Main impact expected on Net Interest Income through higher interest expense."
        },
        "Combined Stress": {
            "description": "This scenario combines an interest rate shock, a deposit runoff and a funding cost shock.",
            "stressed_items": "Rate-sensitive instruments, selected customer deposits and market-based funding instruments.",
            "shock": "+200 bps on rate-sensitive instruments, -10% on selected deposits and +150 bps on market funding costs.",
            "expected_impact": "Combined impact expected on earnings, liquidity and structural funding metrics."
        },
    }

    scenario_info = scenario_descriptions[scenario_name]

    st.subheader("Scenario Description")

    st.markdown(
        f"""
        **{scenario_name}**

        {scenario_info["description"]}

        **Stressed items:** {scenario_info["stressed_items"]}

        **Shock applied:** {scenario_info["shock"]}

        **Expected impact:** {scenario_info["expected_impact"]}
        """
    )

    stressed_balance_sheet = scenarios.apply_stress_scenario(
        balance_sheet,
        scenario_name
    )

    stress_results = scenarios.stress_summary(
        balance_sheet,
        stressed_balance_sheet
    )

    stress_results_df = pd.DataFrame(stress_results)

    st.subheader("Stress Results")

    display_stress_results_df = stress_results_df.copy()

    display_stress_results_df.loc[
        display_stress_results_df["metric"].isin(["LCR", "NSFR"]),
        ["base", "stressed", "delta"]
    ] = (
        display_stress_results_df.loc[
            display_stress_results_df["metric"].isin(["LCR", "NSFR"]),
            ["base", "stressed", "delta"]
        ] * 100
    )

    st.dataframe(
        display_stress_results_df,
        use_container_width=True,
        hide_index=True
    )

    nii_df = stress_results_df.loc[
        stress_results_df["metric"] == "Net Interest Income"
    ].copy()

    ratio_df = stress_results_df.loc[
        stress_results_df["metric"].isin(["LCR", "NSFR"])
    ].copy()

    ratio_df["base"] = ratio_df["base"] * 100
    ratio_df["stressed"] = ratio_df["stressed"] * 100
    ratio_df["delta"] = ratio_df["delta"] * 100

    st.subheader("Base vs Stressed NII")

    fig_nii = px.bar(
        nii_df,
        x="metric",
        y=["base", "stressed"],
        barmode="group",
        title="Base vs Stressed Net Interest Income"
    )

    fig_nii.update_layout(
        xaxis_title="Metric",
        yaxis_title="Amount"
    )

    st.plotly_chart(
        fig_nii,
        use_container_width=True
    )

    st.subheader("Base vs Stressed Ratios")

    fig_ratios = px.bar(
        ratio_df,
        x="metric",
        y=["base", "stressed"],
        barmode="group",
        title="Base vs Stressed LCR and NSFR"
    )

    fig_ratios.update_layout(
        xaxis_title="Metric",
        yaxis_title="Ratio (%)"
    )

    st.plotly_chart(
        fig_ratios,
        use_container_width=True
    )

    st.subheader("Stressed Balance Sheet")

    st.dataframe(
        stressed_balance_sheet,
        use_container_width=True,
        hide_index=True
    )