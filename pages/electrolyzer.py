import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# PAGE HEADER
# =========================================================

st.title("2. Electrolyzer Optimization")

st.caption(
    "Maximum-profit electrolyzer sizing for the uploaded "
    "renewable-generation profile."
)


# =========================================================
# CHECK FOR RENEWABLE DATA
# =========================================================

if "renewable_df" not in st.session_state:

    st.warning(
        "A renewable-generation profile is required before "
        "the electrolyzer can be optimized."
    )

    if st.button(
        "Go to Renewable Analysis →",
        type="primary",
        width="stretch",
    ):
        st.switch_page("pages/renewables.py")

    st.stop()


# =========================================================
# LOAD RENEWABLE DATA
# =========================================================

df = st.session_state["renewable_df"]

renewable_energy = df["Total"].to_numpy(
    dtype=float
)

hour_duration = np.ones_like(
    renewable_energy,
    dtype=float,
)


# =========================================================
# RENEWABLE INPUT SUMMARY
# =========================================================

with st.container(border=True):

    input_header, input_status = st.columns(
        [3, 1],
        vertical_alignment="center",
    )

    with input_header:

        st.markdown("#### Renewable Input")

        st.caption(
            "Generation profile transferred from the "
            "Renewable Analysis page."
        )

    with input_status:

        st.success("✓ Data ready")


    input_1, input_2, input_3 = st.columns(3)

    with input_1:

        st.metric(
            "Hourly Records",
            f"{len(df):,}",
        )

    with input_2:

        st.metric(
            "Peak Generation",
            f"{df['Total'].max():,.0f} MW",
        )

    with input_3:

        st.metric(
            "Annual Renewable Energy",
            f"{df['Total'].sum() / 1_000_000:,.2f} TWh",
        )


st.write("")


# =========================================================
# OPTIMIZATION SETTINGS
# =========================================================

st.subheader("Design Settings")


settings_left, settings_right = st.columns(
    [1.35, 1],
    gap="medium",
)


# =========================================================
# CAPACITY RANGE
# =========================================================

with settings_left:

    with st.container(border=True):

        st.markdown("#### Electrolyzer Capacity Range")

        st.caption(
            "Select the capacities evaluated by the "
            "maximum-profit optimization."
        )


        range_1, range_2, range_3 = st.columns(3)


        with range_1:

            minimum_size = st.number_input(
                "Minimum",
                min_value=1,
                value=500,
                step=50,
                help="Minimum candidate electrolyzer capacity in MW.",
                key="minimum_electrolyzer_size",
            )

            st.caption("MW")


        with range_2:

            maximum_size = st.number_input(
                "Maximum",
                min_value=1,
                value=1000,
                step=50,
                help="Maximum candidate electrolyzer capacity in MW.",
                key="maximum_electrolyzer_size",
            )

            st.caption("MW")


        with range_3:

            size_step = st.number_input(
                "Increment",
                min_value=1,
                value=50,
                step=10,
                help="Capacity increment between candidate sizes.",
                key="electrolyzer_size_step",
            )

            st.caption("MW")


        candidate_count = 0

        if (
            maximum_size >= minimum_size
            and size_step > 0
        ):

            candidate_count = (
                int(
                    (
                        maximum_size
                        - minimum_size
                    )
                    / size_step
                )
                + 1
            )


        st.info(
            f"{candidate_count:,} candidate capacities "
            f"will be evaluated."
        )


# =========================================================
# KEY ECONOMIC ASSUMPTIONS
# =========================================================

with settings_right:

    with st.container(border=True):

        st.markdown("#### Key Assumptions")

        st.caption(
            "Primary values used in the economic model."
        )


        assumption_1, assumption_2 = st.columns(2)


        with assumption_1:

            hydrogen_price = st.number_input(
                "H₂ Selling Price",
                min_value=0.0,
                value=2.5,
                step=0.1,
                format="%.2f",
                key="hydrogen_price",
            )

            st.caption("OMR/kg H₂")


        with assumption_2:

            wacc_percent = st.number_input(
                "WACC",
                min_value=0.0,
                max_value=100.0,
                value=5.0,
                step=0.5,
                format="%.1f",
                key="electrolyzer_wacc",
            )

            st.caption("%")


        project_lifetime = st.number_input(
            "Project Lifetime",
            min_value=1,
            value=25,
            step=1,
            key="electrolyzer_lifetime",
        )

        st.caption("years")


# =========================================================
# DETAILED ECONOMIC ASSUMPTIONS
# =========================================================

with st.expander(
    "Edit detailed economic assumptions",
    expanded=False,
):

    st.caption(
        "These values affect annualized costs, LCOH, "
        "and the maximum-profit capacity."
    )


    economic_1, economic_2, economic_3 = st.columns(3)


    with economic_1:

        capex_per_MW = st.number_input(
            "Electrolyzer CAPEX",
            min_value=0.0,
            value=1026230.0,
            step=10000.0,
            format="%.0f",
            key="electrolyzer_capex",
        )

        st.caption("OMR/MW")


    with economic_2:

        opex_per_MW = st.number_input(
            "Annual OPEX",
            min_value=0.0,
            value=20520.0,
            step=1000.0,
            format="%.0f",
            key="electrolyzer_opex",
        )

        st.caption("OMR/MW/year")


    with economic_3:

        electricity_price = st.number_input(
            "Electricity Price",
            min_value=0.0,
            value=15.964,
            step=0.1,
            format="%.3f",
            key="electricity_price",
        )

        st.caption("OMR/MWh")


# =========================================================
# ECONOMIC CALCULATION HELPERS
# =========================================================

wacc = wacc_percent / 100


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


def sec_kwh_per_kg(utilization_fraction):

    return (
        50
        + 12
        * np.maximum(
            0,
            0.7 - utilization_fraction,
        ) ** 2
        + 8
        * np.maximum(
            0,
            utilization_fraction - 0.9,
        ) ** 2
    )


# =========================================================
# ELECTROLYZER EVALUATION
# =========================================================

def evaluate_electrolyzer_size(
    electrolyzer_size_MW,
):

    maximum_hourly_input = (
        electrolyzer_size_MW
        * hour_duration
    )


    energy_used = np.minimum(
        renewable_energy,
        maximum_hourly_input,
    )


    excess_energy = np.maximum(
        0,
        renewable_energy
        - maximum_hourly_input,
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
            project_lifetime,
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
            * hour_duration.sum()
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
            excess_energy.sum(),
    }


# =========================================================
# RUN OPTIMIZATION
# =========================================================

st.write("")


if st.button(
    "Run Electrolyzer Optimization",
    type="primary",
    width="stretch",
    key="run_electrolyzer_optimization",
):

    if maximum_size < minimum_size:

        st.error(
            "Maximum electrolyzer capacity must be greater "
            "than or equal to the minimum capacity."
        )

    elif size_step <= 0:

        st.error(
            "The capacity increment must be greater than zero."
        )

    else:

        with st.spinner(
            "Evaluating candidate electrolyzer capacities..."
        ):

            tested_sizes = range(
                int(minimum_size),
                int(maximum_size) + 1,
                int(size_step),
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


            st.session_state[
                "electrolyzer_results"
            ] = results_df


            st.session_state[
                "optimal_electrolyzer"
            ] = (
                optimal_electrolyzer.to_dict()
            )


            st.session_state[
                "optimal_electrolyzer_size"
            ] = float(
                optimal_electrolyzer[
                    "Size_MW"
                ]
            )


            st.session_state[
                "optimal_electrolyzer_result"
            ] = (
                optimal_electrolyzer.to_dict()
            )


            st.session_state[
                "hydrogen_selling_price"
            ] = float(
                hydrogen_price
            )


            # A new electrolyzer result invalidates
            # any previous battery result.

            st.session_state.pop(
                "battery_results",
                None,
            )

            st.session_state.pop(
                "optimal_battery",
                None,
            )


        st.success(
            "Electrolyzer optimization completed successfully."
        )


# =========================================================
# DISPLAY RESULTS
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


    st.write("")

    st.subheader("Optimization Results")


    chart_area, result_area = st.columns(
        [2.4, 1],
        gap="medium",
    )


    # =====================================================
    # PROFIT CURVE
    # =====================================================

    with chart_area:

        with st.container(border=True):

            chart_header, chart_value = st.columns(
                [3, 1],
                vertical_alignment="center",
            )


            with chart_header:

                st.markdown(
                    "### Profit vs Electrolyzer Capacity"
                )

                st.caption(
                    "Annual profit across the evaluated "
                    "electrolyzer capacities."
                )


            with chart_value:

                st.metric(
                    "Best Capacity",
                    f"{optimal['Size_MW']:,.0f} MW",
                )


            fig_profit, ax_profit = plt.subplots(
                figsize=(10.5, 5.2)
            )


            ax_profit.plot(
                results_df["Size_MW"],
                results_df["Profit_OMR"],
                marker="o",
                markersize=6,
                linewidth=2.4,
                color="#31966F",
                markerfacecolor="#DCEBE2",
                markeredgecolor="#31966F",
                label="Annual Profit",
            )


            ax_profit.fill_between(
                results_df["Size_MW"],
                results_df["Profit_OMR"],
                color="#DCEBE2",
                alpha=0.28,
            )


            ax_profit.scatter(
                optimal["Size_MW"],
                optimal["Profit_OMR"],
                color="#1F7657",
                edgecolor="#FFFFFF",
                linewidth=2,
                s=160,
                zorder=5,
                label="Maximum Profit",
            )


            ax_profit.axvline(
                x=optimal["Size_MW"],
                color="#8FCBB2",
                linestyle="--",
                linewidth=1.5,
                alpha=0.95,
            )


            ax_profit.annotate(
                (
                    f"{optimal['Size_MW']:,.0f} MW\n"
                    f"{optimal['Profit_OMR']:,.0f} OMR/year"
                ),
                xy=(
                    optimal["Size_MW"],
                    optimal["Profit_OMR"],
                ),
                xytext=(15, 20),
                textcoords="offset points",
                fontsize=9,
                fontweight="bold",
                color="#226D55",
                arrowprops={
                    "arrowstyle": "->",
                    "color": "#31966F",
                },
            )


            ax_profit.set_xlabel(
                "Electrolyzer Capacity (MW)",
                color="#68766F",
            )


            ax_profit.set_ylabel(
                "Annual Profit (OMR/year)",
                color="#68766F",
            )


            ax_profit.tick_params(
                axis="both",
                colors="#77847E",
                labelsize=8,
            )


            ax_profit.grid(
                True,
                axis="y",
                linestyle="--",
                linewidth=0.7,
                alpha=0.20,
            )


            ax_profit.spines[
                "top"
            ].set_visible(False)


            ax_profit.spines[
                "right"
            ].set_visible(False)


            ax_profit.spines[
                "left"
            ].set_color("#DEE5E1")


            ax_profit.spines[
                "bottom"
            ].set_color("#DEE5E1")


            ax_profit.legend(
                frameon=False,
                loc="best",
            )


            fig_profit.tight_layout()


            st.pyplot(
                fig_profit,
                width="stretch",
            )


            plt.close(
                fig_profit
            )


    # =====================================================
    # RECOMMENDATION PANEL
    # =====================================================

    with result_area:

        with st.container(border=True):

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
                    f"OMR/kg H₂"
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
    # SECONDARY RESULTS
    # =====================================================

    st.write("")


    result_1, result_2, result_3 = st.columns(3)


    with result_1:

        st.metric(
            "Annual Revenue",
            (
                f"{optimal['Revenue_OMR']:,.0f} "
                f"OMR/year"
            ),
            border=True,
        )


    with result_2:

        st.metric(
            "Annual System Cost",
            (
                f"{optimal['Annual_Cost_OMR']:,.0f} "
                f"OMR/year"
            ),
            border=True,
        )


    with result_3:

        st.metric(
            "Excess Renewable Energy",
            (
                f"{optimal['Excess_MWh']:,.0f} "
                f"MWh/year"
            ),
            border=True,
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

    st.write("")


    with st.container(border=True):

        nav_text, nav_button = st.columns(
            [3, 1],
            vertical_alignment="center",
        )


        with nav_text:

            st.markdown(
                "**Electrolyzer optimization complete**"
            )

            st.caption(
                "The selected electrolyzer capacity is ready "
                "for battery-integration analysis."
            )


        with nav_button:

            if st.button(
                "Continue to Battery →",
                type="primary",
                width="stretch",
                key="continue_to_battery",
            ):

                st.switch_page(
                    "pages/battery.py"
                )


else:

    st.info(
        "Review the capacity range and economic assumptions, "
        "then run the electrolyzer optimization."
    )