import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# PAGE HEADER
# =========================================================

st.title("2. Electrolyzer Optimization")

st.caption(
    "Evaluate candidate electrolyzer capacities and identify "
    "the maximum-profit configuration."
)

st.divider()


# =========================================================
# CHECK FOR RENEWABLE DATA
# =========================================================

if "renewable_df" not in st.session_state:

    st.warning(
        "No renewable-generation profile is available. "
        "Complete the Renewable Analysis first."
    )

    if st.button(
        "Go to Renewable Analysis →",
        width="stretch",
    ):
        st.switch_page(
            "pages/renewables.py"
        )

    st.stop()


df = st.session_state[
    "renewable_df"
]

E_h = df["Total"].to_numpy(
    dtype=float
)

h_h = np.ones_like(
    E_h,
    dtype=float
)


# =========================================================
# SELECTED DATASET SUMMARY
# =========================================================

with st.container(border=True):

    dataset_col1, dataset_col2, dataset_col3 = (
        st.columns(3)
    )

    with dataset_col1:

        st.caption("RENEWABLE DATA")

        st.metric(
            "Hourly Records",
            f"{len(df):,}",
        )

    with dataset_col2:

        st.caption("PEAK GENERATION")

        st.metric(
            "Maximum Power",
            f"{df['Total'].max():,.0f} MW",
        )

    with dataset_col3:

        st.caption("ANNUAL ENERGY")

        st.metric(
            "Renewable Energy",
            f"{df['Total'].sum():,.0f} MWh",
        )


# =========================================================
# DESIGN RANGE
# =========================================================

st.subheader("Optimization Settings")

range_col1, range_col2, range_col3 = (
    st.columns(3)
)

with range_col1:

    minimum_size = st.number_input(
        "Minimum Electrolyzer Size (MW)",
        min_value=1,
        value=500,
        step=50,
        key="minimum_electrolyzer_size",
    )

with range_col2:

    maximum_size = st.number_input(
        "Maximum Electrolyzer Size (MW)",
        min_value=1,
        value=1000,
        step=50,
        key="maximum_electrolyzer_size",
    )

with range_col3:

    size_step = st.number_input(
        "Capacity Increment (MW)",
        min_value=1,
        value=50,
        step=10,
        key="electrolyzer_size_step",
    )


# =========================================================
# ECONOMIC ASSUMPTIONS
# =========================================================

with st.expander(
    "Economic and Project Assumptions",
    expanded=False,
):

    economic_col1, economic_col2, economic_col3 = (
        st.columns(3)
    )

    with economic_col1:

        capex_per_MW = st.number_input(
            "Electrolyzer CAPEX (OMR/MW)",
            min_value=0.0,
            value=1026230.0,
            step=10000.0,
            key="electrolyzer_capex",
        )

        opex_per_MW = st.number_input(
            "Annual OPEX (OMR/MW/year)",
            min_value=0.0,
            value=20520.0,
            step=1000.0,
            key="electrolyzer_opex",
        )

    with economic_col2:

        electricity_price = st.number_input(
            "Electricity Price (OMR/MWh)",
            min_value=0.0,
            value=15.964,
            step=0.1,
            format="%.3f",
            key="electricity_price",
        )

        hydrogen_price = st.number_input(
            "Hydrogen Selling Price (OMR/kg)",
            min_value=0.0,
            value=2.5,
            step=0.1,
            key="hydrogen_price",
        )

    with economic_col3:

        wacc_percent = st.number_input(
            "WACC (%)",
            min_value=0.0,
            max_value=100.0,
            value=5.0,
            step=0.5,
            key="electrolyzer_wacc",
        )

        project_lifetime = st.number_input(
            "Project Lifetime (years)",
            min_value=1,
            value=25,
            step=1,
            key="electrolyzer_lifetime",
        )


wacc = wacc_percent / 100


# =========================================================
# CAPITAL RECOVERY FACTOR
# =========================================================

def calculate_crf(rate, years):

    if rate == 0:

        return 1 / years

    return (
        rate
        * (1 + rate) ** years
    ) / (
        (1 + rate) ** years
        - 1
    )


# =========================================================
# VARIABLE SEC MODEL
# =========================================================

def sec_kwh_per_kg(
    utilization_fraction
):

    return (
        50
        + 12
        * np.maximum(
            0,
            0.7 - utilization_fraction
        ) ** 2
        + 8
        * np.maximum(
            0,
            utilization_fraction - 0.9
        ) ** 2
    )


# =========================================================
# ELECTROLYZER EVALUATION
# =========================================================

def evaluate_electrolyzer_size(
    electrolyzer_size_MW
):

    maximum_hourly_input = (
        electrolyzer_size_MW
        * h_h
    )


    energy_used = np.minimum(
        E_h,
        maximum_hourly_input
    )


    excess_energy = np.maximum(
        0,
        E_h - maximum_hourly_input
    )


    hourly_utilization = (
        energy_used
        / (
            maximum_hourly_input
            + 1e-9
        )
    )


    hourly_SEC = sec_kwh_per_kg(
        hourly_utilization
    )


    hourly_hydrogen_kg = (
        energy_used
        * 1000
        / hourly_SEC
    )


    annual_hydrogen_kg = (
        hourly_hydrogen_kg.sum()
    )


    annual_hydrogen_tonnes = (
        annual_hydrogen_kg
        / 1000
    )


    capital_recovery_factor = (
        calculate_crf(
            wacc,
            project_lifetime
        )
    )


    annualized_capex = (
        capex_per_MW
        * electrolyzer_size_MW
        * capital_recovery_factor
    )


    annual_opex = (
        opex_per_MW
        * electrolyzer_size_MW
    )


    annual_electricity_cost = (
        electricity_price
        * energy_used.sum()
    )


    total_annual_cost = (
        annualized_capex
        + annual_opex
        + annual_electricity_cost
    )


    annual_revenue = (
        annual_hydrogen_kg
        * hydrogen_price
    )


    annual_profit = (
        annual_revenue
        - total_annual_cost
    )


    if annual_hydrogen_kg > 0:

        LCOH = (
            total_annual_cost
            / annual_hydrogen_kg
        )

    else:

        LCOH = np.nan


    annual_utilization = (
        energy_used.sum()
        / (
            electrolyzer_size_MW
            * h_h.sum()
            + 1e-9
        )
    )


    return {

        "Size_MW":
            electrolyzer_size_MW,

        "Hydrogen_tonnes":
            annual_hydrogen_tonnes,

        "Revenue_OMR":
            annual_revenue,

        "Annual_Cost_OMR":
            total_annual_cost,

        "Profit_OMR":
            annual_profit,

        "LCOH_OMR_per_kg":
            LCOH,

        "UF_year":
            annual_utilization,

        "Excess_MWh":
            excess_energy.sum()
    }


# =========================================================
# RUN OPTIMIZATION
# =========================================================

st.write("")

run_optimization = st.button(
    "Run Electrolyzer Optimization",
    type="primary",
    width="stretch",
    key="run_electrolyzer_optimization",
)


if run_optimization:

    if maximum_size < minimum_size:

        st.error(
            "Maximum electrolyzer size must be "
            "greater than or equal to the minimum size."
        )

    else:

        tested_sizes = range(
            int(minimum_size),
            int(maximum_size) + 1,
            int(size_step)
        )


        results = [

            evaluate_electrolyzer_size(
                size
            )

            for size in tested_sizes
        ]


        results_df = pd.DataFrame(
            results
        )


        optimal_index = (
            results_df[
                "Profit_OMR"
            ].idxmax()
        )


        optimal_electrolyzer = (
            results_df.loc[
                optimal_index
            ]
        )


        # Save results for other pages
        st.session_state[
            "electrolyzer_results"
        ] = results_df


        st.session_state[
            "optimal_electrolyzer"
        ] = optimal_electrolyzer.to_dict()


        st.session_state[
            "optimal_electrolyzer_size"
        ] = float(
            optimal_electrolyzer[
                "Size_MW"
            ]
        )


        st.session_state[
            "optimal_electrolyzer_result"
        ] = optimal_electrolyzer.to_dict()


        # Save selling price for final summary
        st.session_state[
            "hydrogen_selling_price"
        ] = float(
            hydrogen_price
        )


        # New electrolyzer results invalidate
        # previously calculated battery results
        st.session_state.pop(
            "battery_results",
            None
        )

        st.session_state.pop(
            "optimal_battery",
            None
        )


# =========================================================
# DISPLAY SAVED RESULTS
# =========================================================

if (
    "electrolyzer_results"
    in st.session_state
    and
    "optimal_electrolyzer"
    in st.session_state
):

    results_df = st.session_state[
        "electrolyzer_results"
    ]


    optimal = st.session_state[
        "optimal_electrolyzer"
    ]


    st.divider()

    st.subheader(
        "Optimization Results"
    )


    # =====================================================
    # RESULT DASHBOARD
    # =====================================================

    chart_column, result_column = (
        st.columns(
            [2.2, 1],
            gap="large"
        )
    )


    # =====================================================
    # LEFT - PROFIT CURVE
    # =====================================================

    with chart_column:

        with st.container(
            border=True
        ):

            st.markdown(
                "### Profit vs Electrolyzer Capacity"
            )


            fig_profit, ax_profit = (
                plt.subplots(
                    figsize=(10, 5.5)
                )
            )


            ax_profit.plot(
                results_df[
                    "Size_MW"
                ],
                results_df[
                    "Profit_OMR"
                ],
                marker="o",
                markersize=6,
                linewidth=2.5,
                color="#167D5A",
                label="Annual Profit",
            )


            ax_profit.scatter(
                optimal[
                    "Size_MW"
                ],
                optimal[
                    "Profit_OMR"
                ],
                color="#41B883",
                edgecolor="#0D5C42",
                linewidth=1.5,
                s=130,
                zorder=5,
                label="Maximum Profit",
            )


            ax_profit.axvline(
                x=optimal[
                    "Size_MW"
                ],
                color="#78C8A7",
                linestyle="--",
                linewidth=1.5,
                alpha=0.9,
            )


            ax_profit.annotate(
                (
                    f"Optimal: "
                    f"{optimal['Size_MW']:,.0f} MW\n"
                    f"Profit: "
                    f"{optimal['Profit_OMR']:,.0f} OMR"
                ),

                xy=(
                    optimal[
                        "Size_MW"
                    ],
                    optimal[
                        "Profit_OMR"
                    ]
                ),

                xytext=(15, 20),

                textcoords="offset points",

                fontsize=10,

                fontweight="bold",

                color="#123D2F",

                arrowprops={
                    "arrowstyle": "->",
                    "color": "#167D5A",
                }
            )


            ax_profit.set_xlabel(
                "Electrolyzer Capacity (MW)"
            )


            ax_profit.set_ylabel(
                "Annual Profit (OMR)"
            )


            ax_profit.grid(
                True,
                linestyle="--",
                alpha=0.25,
            )


            ax_profit.legend()


            fig_profit.tight_layout()


            st.pyplot(
                fig_profit,
                width="stretch"
            )


            plt.close(
                fig_profit
            )


    # =====================================================
    # RIGHT - RECOMMENDED CONFIGURATION
    # =====================================================

    with result_column:

        with st.container(
            border=True
        ):

            st.caption(
                "RECOMMENDED ELECTROLYZER"
            )


            st.metric(
                "Optimal Capacity",
                f"{optimal['Size_MW']:,.0f} MW",
            )


            st.success(
                "Maximum-profit configuration"
            )


            st.divider()


            st.caption(
                "HYDROGEN PRODUCTION"
            )

            st.metric(
                "Annual Production",
                (
                    f"{optimal['Hydrogen_tonnes']:,.1f} "
                    f"tonnes/year"
                ),
            )


            st.divider()


            st.caption(
                "UTILIZATION FACTOR"
            )

            st.metric(
                "Annual Utilization",
                (
                    f"{optimal['UF_year'] * 100:.2f}%"
                ),
            )


            st.divider()


            st.caption(
                "LCOH"
            )

            st.metric(
                "Levelized Cost",
                (
                    f"{optimal['LCOH_OMR_per_kg']:.3f} "
                    f"OMR/kg"
                ),
            )


            st.divider()


            st.caption(
                "ANNUAL PROFIT"
            )

            st.metric(
                "Estimated Profit",
                (
                    f"{optimal['Profit_OMR']:,.0f} "
                    f"OMR/year"
                ),
            )


    # =====================================================
    # COMPARISON TABLE
    # =====================================================

    with st.expander(
        "View electrolyzer capacity comparison"
    ):

        comparison_table = (
            results_df.copy()
        )


        comparison_table[
            "UF_year"
        ] = (
            comparison_table[
                "UF_year"
            ]
            * 100
        )


        comparison_table = (
            comparison_table.rename(
                columns={

                    "Size_MW":
                        "Capacity (MW)",

                    "Hydrogen_tonnes":
                        "H₂ Production (tonnes/year)",

                    "Revenue_OMR":
                        "Revenue (OMR/year)",

                    "Annual_Cost_OMR":
                        "Annual Cost (OMR/year)",

                    "Profit_OMR":
                        "Profit (OMR/year)",

                    "LCOH_OMR_per_kg":
                        "LCOH (OMR/kg)",

                    "UF_year":
                        "Utilization (%)",

                    "Excess_MWh":
                        "Excess Energy (MWh)",
                }
            )
        )


        st.dataframe(
            comparison_table.round(3),
            width="stretch",
            hide_index=True,
        )


    # =====================================================
    # NEXT STEP
    # =====================================================

    st.divider()


    navigation_left, navigation_right = (
        st.columns(
            [3, 1]
        )
    )


    with navigation_left:

        st.write(
            "**Electrolyzer optimization complete.** "
            "The selected capacity is ready for "
            "battery integration."
        )


    with navigation_right:

        if st.button(
            "Continue to Battery →",
            width="stretch",
        ):

            st.switch_page(
                "pages/battery.py"
            )


else:

    st.info(
        "Review the design range and economic "
        "assumptions, then run the optimization."
    )