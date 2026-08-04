def total_assets(df):
    return df.loc[df["side"] == "Asset", "amount"].sum()


def total_liabilities(df):
    return df.loc[df["side"] == "Liability", "amount"].sum()


def total_equity(df):
    return df.loc[df["side"] == "Equity", "amount"].sum()


def total_loans(df):
    return df.loc[
        (df["side"] == "Asset")
        & (df["alm_category"] == "Loans"),
        "amount"
    ].sum()


def total_deposits(df):
    return df.loc[
        (df["side"] == "Liability")
        & (df["alm_category"] == "Deposits"),
        "amount"
    ].sum()


def loan_to_deposit_ratio(df):
    loans = total_loans(df)
    deposits = total_deposits(df)

    if deposits == 0:
        return 0

    return loans / deposits


def repricing_gap(df):
    gap_table = (
        df.groupby(["repricing_bucket", "side"])["amount"]
        .sum()
        .unstack(fill_value=0)
        .reset_index()
    )

    if "Asset" not in gap_table.columns:
        gap_table["Asset"] = 0

    if "Liability" not in gap_table.columns:
        gap_table["Liability"] = 0

    gap_table["repricing_gap"] = (
        gap_table["Asset"] - gap_table["Liability"]
    )

    bucket_order = {
        "Overnight": 1,
        "1M": 2,
        "3M": 3,
        "6M": 4,
        "1Y": 5,
        "Behavioural": 6,
        "Fixed": 7,
        "Non-rate sensitive": 8,
    }

    gap_table["bucket_order"] = (
        gap_table["repricing_bucket"].map(bucket_order)
    )

    gap_table = gap_table.sort_values("bucket_order")
    gap_table = gap_table.reset_index(drop=True)

    gap_table["cumulative_gap"] = (
        gap_table["repricing_gap"].cumsum()
    )

    return gap_table[
        [
            "repricing_bucket",
            "Asset",
            "Liability",
            "repricing_gap",
            "cumulative_gap",
        ]
    ]


def net_interest_income(df):
    interest_income = (
        df.loc[df["side"] == "Asset", "amount"]
        * df.loc[df["side"] == "Asset", "rate"]
    ).sum()

    interest_expense = (
        df.loc[df["side"] == "Liability", "amount"]
        * df.loc[df["side"] == "Liability", "rate"]
    ).sum()

    return interest_income - interest_expense


def hqla_by_level(df):
    hqla = df.loc[
        (df["side"] == "Asset")
        & (df["hqla_level"].isin(["Level 1", "Level 2A", "Level 2B"]))
    ].copy()

    hqla["liquidity_haircut"] = hqla["liquidity_haircut"].fillna(1.00)

    hqla["adjusted_amount"] = (
        hqla["amount"] * (1 - hqla["liquidity_haircut"])
    )

    return (
        hqla.groupby("hqla_level")["adjusted_amount"]
        .sum()
        .reset_index()
    )


def total_hqla(df):
    hqla_table = hqla_by_level(df)

    return hqla_table["adjusted_amount"].sum()


def cash_outflows_30d(df):
    runoff_rates = {
        "Retail Current Accounts": 0.05,
        "Savings Deposits": 0.10,
        "Corporate Deposits": 0.20,
        "Term Deposits": 0.10,
        "Senior Unsecured Funding": 1.00,
        "Covered Bond Issuance": 0.00,
        "Interbank Funding": 1.00,
    }

    liabilities = df.loc[df["side"] == "Liability"].copy()

    liabilities["runoff_rate"] = (
        liabilities["instrument"].map(runoff_rates).fillna(0.00)
    )

    liabilities["cash_outflow_30d"] = (
        liabilities["amount"] * liabilities["runoff_rate"]
    )

    return liabilities[
        [
            "instrument",
            "amount",
            "runoff_rate",
            "cash_outflow_30d",
        ]
    ]


def total_cash_outflows_30d(df):
    outflows = cash_outflows_30d(df)

    return outflows["cash_outflow_30d"].sum()


def lcr_simplified(df):
    outflows = total_cash_outflows_30d(df)

    if outflows == 0:
        return 0

    return total_hqla(df) / outflows


def cash_inflows_30d(df):
    inflow_rates = {
        "Central Bank Reserves": 0.00,
        "Sovereign Bonds": 0.00,
        "Covered Bonds": 0.00,
        "Corporate Bonds": 0.00,
        "Fixed-Rate Residential Mortgages": 0.02,
        "Variable-Rate Residential Mortgages": 0.03,
        "Corporate Loans": 0.05,
        "Consumer Loans": 0.08,
    }

    assets = df.loc[df["side"] == "Asset"].copy()

    assets["inflow_rate"] = (
        assets["instrument"].map(inflow_rates).fillna(0.00)
    )

    assets["cash_inflow_30d"] = (
        assets["amount"] * assets["inflow_rate"]
    )

    return assets[
        [
            "instrument",
            "amount",
            "inflow_rate",
            "cash_inflow_30d",
        ]
    ]


def total_cash_inflows_30d(df):
    inflows = cash_inflows_30d(df)

    return inflows["cash_inflow_30d"].sum()


def capped_cash_inflows_30d(df):
    outflows = total_cash_outflows_30d(df)
    inflows = total_cash_inflows_30d(df)

    return min(
        inflows,
        0.75 * outflows
    )


def net_cash_outflows_30d(df):
    outflows = total_cash_outflows_30d(df)
    capped_inflows = capped_cash_inflows_30d(df)

    return outflows - capped_inflows


def lcr(df):
    net_outflows = net_cash_outflows_30d(df)

    if net_outflows == 0:
        return 0

    return total_hqla(df) / net_outflows


def funding_mix(df):
    funding = df.loc[
        df["side"].isin(["Liability", "Equity"])
    ].copy()

    total_funding = funding["amount"].sum()

    if total_funding == 0:
        funding["funding_share"] = 0
    else:
        funding["funding_share"] = (
            funding["amount"] / total_funding
        )

    return funding[
        [
            "instrument",
            "side",
            "alm_category",
            "amount",
            "funding_share",
        ]
    ]


def market_funding_dependency(df):
    funding = df.loc[
        df["side"].isin(["Liability", "Equity"])
    ].copy()

    market_funding_categories = [
        "Unsecured Wholesale Funding",
        "Interbank Funding",
        "Secured Funding",
    ]

    market_funding = funding.loc[
        funding["alm_category"].isin(market_funding_categories),
        "amount"
    ].sum()

    total_funding = funding["amount"].sum()

    if total_funding == 0:
        return 0

    return market_funding / total_funding


def asf_breakdown(df):
    asf_factors = {
        "Retail Current Accounts": 0.95,
        "Savings Deposits": 0.90,
        "Corporate Deposits": 0.50,
        "Term Deposits": 0.90,
        "Senior Unsecured Funding": 0.50,
        "Covered Bond Issuance": 1.00,
        "Interbank Funding": 0.00,
        "CET1 Capital": 1.00,
    }

    funding = df.loc[
        df["side"].isin(["Liability", "Equity"])
    ].copy()

    funding["asf_factor"] = (
        funding["instrument"].map(asf_factors).fillna(0.00)
    )

    funding["asf_amount"] = (
        funding["amount"] * funding["asf_factor"]
    )

    return funding[
        [
            "instrument",
            "amount",
            "asf_factor",
            "asf_amount",
        ]
    ]


def total_asf(df):
    asf = asf_breakdown(df)

    return asf["asf_amount"].sum()


def rsf_breakdown(df):
    rsf_factors = {
        "Central Bank Reserves": 0.00,
        "Sovereign Bonds": 0.05,
        "Covered Bonds": 0.15,
        "Corporate Bonds": 0.50,
        "Fixed-Rate Residential Mortgages": 0.65,
        "Variable-Rate Residential Mortgages": 0.65,
        "Corporate Loans": 0.85,
        "Consumer Loans": 0.85,
    }

    assets = df.loc[df["side"] == "Asset"].copy()

    assets["rsf_factor"] = (
        assets["instrument"].map(rsf_factors).fillna(0.00)
    )

    assets["rsf_amount"] = (
        assets["amount"] * assets["rsf_factor"]
    )

    return assets[
        [
            "instrument",
            "amount",
            "rsf_factor",
            "rsf_amount",
        ]
    ]


def total_rsf(df):
    rsf = rsf_breakdown(df)

    return rsf["rsf_amount"].sum()


def nsfr(df):
    rsf = total_rsf(df)

    if rsf == 0:
        return 0

    return total_asf(df) / rsf