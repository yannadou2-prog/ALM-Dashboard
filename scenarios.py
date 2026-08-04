import calculations


def apply_stress_scenario(df, scenario_name):
    stressed_df = df.copy()

    if scenario_name == "Parallel Rate Up":
        stressed_df.loc[
            stressed_df["repricing_bucket"].isin(["Overnight", "1M", "3M", "6M", "1Y"]),
            "rate"
        ] += 0.02

    elif scenario_name == "Parallel Rate Down":
        stressed_df.loc[
            stressed_df["repricing_bucket"].isin(["Overnight", "1M", "3M", "6M", "1Y"]),
            "rate"
        ] -= 0.01

        stressed_df["rate"] = stressed_df["rate"].clip(lower=0)

    elif scenario_name == "Deposit Runoff":
        stressed_df.loc[
            stressed_df["instrument"].isin(
                [
                    "Retail Current Accounts",
                    "Savings Deposits",
                    "Corporate Deposits",
                ]
            ),
            "amount"
        ] *= 0.90

    elif scenario_name == "Funding Cost Shock":
        stressed_df.loc[
            stressed_df["alm_category"].isin(
                [
                    "Unsecured Wholesale Funding",
                    "Interbank Funding",
                    "Secured Funding",
                ]
            ),
            "rate"
        ] += 0.015

    elif scenario_name == "Combined Stress":
        stressed_df.loc[
            stressed_df["repricing_bucket"].isin(["Overnight", "1M", "3M", "6M", "1Y"]),
            "rate"
        ] += 0.02

        stressed_df.loc[
            stressed_df["instrument"].isin(
                [
                    "Retail Current Accounts",
                    "Savings Deposits",
                    "Corporate Deposits",
                ]
            ),
            "amount"
        ] *= 0.90

        stressed_df.loc[
            stressed_df["alm_category"].isin(
                [
                    "Unsecured Wholesale Funding",
                    "Interbank Funding",
                    "Secured Funding",
                ]
            ),
            "rate"
        ] += 0.015

    return stressed_df


def stress_summary(base_df, stressed_df):
    base_nii = calculations.net_interest_income(base_df)
    stressed_nii = calculations.net_interest_income(stressed_df)

    base_lcr = calculations.lcr(base_df)
    stressed_lcr = calculations.lcr(stressed_df)

    base_nsfr = calculations.nsfr(base_df)
    stressed_nsfr = calculations.nsfr(stressed_df)

    return {
        "metric": [
            "Net Interest Income",
            "LCR",
            "NSFR",
        ],
        "base": [
            base_nii,
            base_lcr,
            base_nsfr,
        ],
        "stressed": [
            stressed_nii,
            stressed_lcr,
            stressed_nsfr,
        ],
        "delta": [
            stressed_nii - base_nii,
            stressed_lcr - base_lcr,
            stressed_nsfr - base_nsfr,
        ],
    }

def scenario_description(scenario_name):
    descriptions = {
        "Parallel Rate Up": {
            "title": "Parallel Rate Up",
            "description": "This scenario applies a +200 bps shock to rate-sensitive instruments.",
            "stressed_items": "Rate-sensitive assets and liabilities",
            "expected_impact": "Main impact on Net Interest Income. LCR and NSFR may remain broadly unchanged because balance sheet amounts are not directly stressed.",
        },
        "Parallel Rate Down": {
            "title": "Parallel Rate Down",
            "description": "This scenario applies a -100 bps shock to rate-sensitive instruments, with rates floored at 0%.",
            "stressed_items": "Rate-sensitive assets and liabilities",
            "expected_impact": "Main impact on Net Interest Income. The scenario tests the sensitivity of earnings to lower rates.",
        },
        "Deposit Runoff": {
            "title": "Deposit Runoff",
            "description": "This scenario applies a 10% reduction to selected customer deposits.",
            "stressed_items": "Retail current accounts, savings deposits and corporate deposits",
            "expected_impact": "Main impact on liquidity and funding metrics. LCR and NSFR should be affected because customer funding decreases.",
        },
        "Funding Cost Shock": {
            "title": "Funding Cost Shock",
            "description": "This scenario applies a +150 bps increase to market-based funding costs.",
            "stressed_items": "Senior unsecured funding, interbank funding and secured funding",
            "expected_impact": "Main impact on Net Interest Income through higher interest expense.",
        },
        "Combined Stress": {
            "title": "Combined Stress",
            "description": "This scenario combines a +200 bps rate shock, a 10% deposit runoff and a +150 bps increase in market funding costs.",
            "stressed_items": "Rate-sensitive instruments, customer deposits and market-based funding",
            "expected_impact": "Combined impact on earnings, liquidity and structural funding metrics.",
        },
    }

    return descriptions[scenario_name]