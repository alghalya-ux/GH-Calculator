import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


# =========================================================
# PAGE HEADER
# =========================================================

st.title("3. Battery Integration")

st.caption(
    "Optimize battery energy storage for the selected "
    "electrolyzer configuration."
)

st.divider()


# =========================================================
# CHECK REQUIRED PREVIOUS RESULTS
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


if "optimal_electrolyzer_size" not in st.session_state:

    st.warning(
        "No optimized electrolyzer has been selected. "
        "Complete the Electrolyzer Optimization first."
    )

    if st.button(
        "Go to Electrolyzer Optimization →",
        width="stretch",
    ):
        st.switch_page(
            "pages/electrolyzer.py"
        )

    st.stop()


# Retrieve previous results
df = st.session_state[
    "renewable_df"
]

P_EL_max = float(
    st.session_state[
        "optimal_electrolyzer_size"
    ]
)


# =========================================================
# SELECTED ELECTROLYZER CARD
# =========================================================

with st.container(border=True):

    selected_col1, selected_col2, selected_col3 = (
        st.columns(3)
    )

    with selected_col1:

        st.caption(
            "SELECTED ELECTROLYZER"
        )

        st.metric(
            "Maximum Capacity",
            f"{P_EL_max:,.0f} MW",
        )


    with selected_col2:

        st.caption(
            "RENEWABLE DATA"
        )

        st.metric(
            "Hourly Records",
            f"{len(df):,}",
        )


    with selected_col3:

        st.caption(
            "PEAK RENEWABLE GENERATION"
        )

        st.metric(
            "Maximum Power",
            f"{df['Total'].max():,.0f} MW",
        )


# =========================================================
# TECHNICAL PARAMETERS
# =========================================================

st.subheader(
    "Battery Technical Parameters"
)

technical_col1, technical_col2 = (
    st.columns(2)
)


with technical_col1:

    with st.container(border=True):

        st.markdown(
            "#### Electrolyzer Operation"
        )

        P_EL_min = st.number_input(
            "Minimum Electrolyzer Load (MW)",
            min_value=0.0,
            max_value=float(P_EL_max),
            value=min(
                60.0,
                P_EL_max
            ),
            step=10.0,
            key="battery_minimum_electrolyzer_load",
        )

        battery_SEC = st.number_input(
            "Electrolyzer SEC (kWh/kg H₂)",
            min_value=1.0,
            value=52.0,
            step=1.0,
            key="battery_sec",
        )


with technical_col2:

    with st.container(border=True):

        st.markdown(
            "#### Battery Efficiency"
        )

        charging_efficiency_percent = (
            st.number_input(
                "Charging Efficiency (%)",
                min_value=1.0,
                max_value=100.0,
                value=86.0,
                step=1.0,
                key="battery_charging_efficiency",
            )
        )

        discharging_efficiency_percent = (
            st.number_input(
                "Discharging Efficiency (%)",
                min_value=1.0,
                max_value=100.0,
                value=86.0,
                step=1.0,
                key="battery_discharging_efficiency",
            )
        )


charging_efficiency = (
    charging_efficiency_percent
    / 100
)

discharging_efficiency = (
    discharging_efficiency_percent
    / 100
)


# =========================================================
# SOC OPERATING RANGE
# =========================================================

st.markdown(
    "#### Battery SOC Operating Range"
)

soc_option = st.radio(
    "Select the allowable battery operating range",
    options=[
        "5% - 95%",
        "10% - 90%",
        "15% - 85%",
        "20% - 80%",
        "Custom",
    ],
    index=0,
    horizontal=True,
    key="battery_soc_range",
)


soc_presets = {

    "5% - 95%":
        (5.0, 95.0),

    "10% - 90%":
        (10.0, 90.0),

    "15% - 85%":
        (15.0, 85.0),

    "20% - 80%":
        (20.0, 80.0),
}


if soc_option in soc_presets:

    minimum_SOC_percent, maximum_SOC_percent = (
        soc_presets[
            soc_option
        ]
    )

else:

    soc_col1, soc_col2 = (
        st.columns(2)
    )

    with soc_col1:

        minimum_SOC_percent = (
            st.number_input(
                "Custom Minimum SOC (%)",
                min_value=0.0,
                max_value=99.0,
                value=5.0,
                step=1.0,
                key="custom_minimum_SOC",
            )
        )

    with soc_col2:

        maximum_SOC_percent = (
            st.number_input(
                "Custom Maximum SOC (%)",
                min_value=1.0,
                max_value=100.0,
                value=95.0,
                step=1.0,
                key="custom_maximum_SOC",
            )
        )


minimum_SOC = (
    minimum_SOC_percent
    / 100
)

maximum_SOC = (
    maximum_SOC_percent
    / 100
)


st.caption(
    f"Selected operating range: "
    f"{minimum_SOC_percent:.0f}% to "
    f"{maximum_SOC_percent:.0f}% SOC"
)


# =========================================================
# CANDIDATE BATTERY CAPACITIES
# =========================================================

st.markdown(
    "#### Candidate Battery Capacities"
)

candidate_battery_text = st.text_input(
    "Battery capacities separated by commas (MWh)",
    value=(
        "0, 500, 1000, 2000, 3000, "
        "4000, 5000, 6000, 8000"
    ),
    key="candidate_battery_sizes",
)

st.caption(
    "Example: 0, 500, 1000, 2000, 3000"
)


# =========================================================
# ECONOMIC ASSUMPTIONS
# =========================================================

with st.expander(
    "Battery and System Economic Assumptions",
    expanded=False,
):

    economic_col1, economic_col2, economic_col3 = (
        st.columns(3)
    )


    with economic_col1:

        battery_hydrogen_price = st.number_input(
            "Hydrogen Selling Price (OMR/kg)",
            min_value=0.0,
            value=2.5,
            step=0.1,
            key="battery_hydrogen_price",
        )

        usd_to_omr = st.number_input(
            "USD to OMR Conversion",
            min_value=0.0,
            value=0.38,
            step=0.01,
            format="%.3f",
            key="battery_currency_conversion",
        )


    with economic_col2:

        battery_capex_usd_per_kWh = (
            st.number_input(
                "Battery CAPEX (USD/kWh)",
                min_value=0.0,
                value=127.0,
                step=1.0,
                key="battery_capex",
            )
        )

        battery_opex_percent = (
            st.number_input(
                "Battery Annual OPEX "
                "(% of CAPEX)",
                min_value=0.0,
                max_value=100.0,
                value=2.0,
                step=0.5,
                key="battery_opex",
            )
        )


    with economic_col3:

        battery_lifetime = st.number_input(
            "Battery Lifetime (years)",
            min_value=1,
            value=15,
            step=1,
            key="battery_lifetime",
        )

        battery_wacc_percent = (
            st.number_input(
                "WACC (%)",
                min_value=0.0,
                max_value=100.0,
                value=5.0,
                step=0.5,
                key="battery_wacc",
            )
        )


    st.markdown(
        "#### Electrolyzer Costs Used in Battery Analysis"
    )


    system_col1, system_col2, system_col3 = (
        st.columns(3)
    )


    with system_col1:

        system_capex_per_MW = (
            st.number_input(
                "Electrolyzer CAPEX (OMR/MW)",
                min_value=0.0,
                value=1025640.0,
                step=10000.0,
                key=(
                    "battery_module_"
                    "electrolyzer_capex"
                ),
            )
        )


    with system_col2:

        system_opex_per_MW = (
            st.number_input(
                "Electrolyzer OPEX "
                "(OMR/MW/year)",
                min_value=0.0,
                value=20520.0,
                step=1000.0,
                key=(
                    "battery_module_"
                    "electrolyzer_opex"
                ),
            )
        )


    with system_col3:

        system_lifetime = (
            st.number_input(
                "Electrolyzer Lifetime (years)",
                min_value=1,
                value=25,
                step=1,
                key=(
                    "battery_module_"
                    "system_lifetime"
                ),
            )
        )


# =========================================================
# ECONOMIC CONVERSIONS
# =========================================================

battery_cost_per_MWh = (
    battery_capex_usd_per_kWh
    * usd_to_omr
    * 1000
)

battery_opex_fraction = (
    battery_opex_percent
    / 100
)

battery_wacc = (
    battery_wacc_percent
    / 100
)

interval_h = 1.0


# =========================================================
# PREPARE RENEWABLE DATA
# =========================================================

battery_df = df.copy()

battery_df[
    "P_ren"
] = (
    battery_df[
        "Total"
    ]
    / interval_h
)


# =========================================================
# CAPITAL RECOVERY FACTOR
# =========================================================

def calculate_crf(
    rate,
    years
):

    if rate == 0:

        return (
            1 / years
        )

    return (
        rate
        * (1 + rate) ** years
    ) / (
        (1 + rate) ** years
        - 1
    )


battery_CRF = calculate_crf(
    battery_wacc,
    battery_lifetime
)

system_CRF = calculate_crf(
    battery_wacc,
    system_lifetime
)


# =========================================================
# BATTERY DISPATCH MODEL
# =========================================================

def simulate_battery_with_bounds(
    data,
    battery_capacity_MWh
):

    Q_b = (
        battery_capacity_MWh
    )


    # Battery begins at maximum permitted SOC
    SOC = (
        maximum_SOC
        * Q_b
    )


    hydrogen_energy_MWh = 0.0

    full_load_hours = 0

    partial_load_hours = 0

    idle_hours = 0

    SOC_history = []

    curtailed_energy_MWh = 0.0

    battery_charge_input_MWh = 0.0

    battery_discharge_MWh = 0.0


    for P_renewable in (
        data[
            "P_ren"
        ].to_numpy()
    ):

        # Direct renewable power
        # supplied to electrolyzer
        P_input = min(
            P_renewable,
            P_EL_max
        )


        # =================================================
        # DISCHARGE TO MINIMUM ELECTROLYZER LOAD
        # =================================================

        if (
            Q_b > 0
            and
            P_input < P_EL_min
            and
            SOC
            > minimum_SOC * Q_b
        ):

            required_output = (
                P_EL_min
                - P_input
            )


            required_discharge = (
                required_output
                / discharging_efficiency
            )


            available_energy = max(
                0,
                SOC
                - minimum_SOC * Q_b
            )


            actual_discharge = min(
                required_discharge,
                available_energy
            )


            SOC -= (
                actual_discharge
            )


            P_input += (
                actual_discharge
                * discharging_efficiency
            )


            battery_discharge_MWh += (
                actual_discharge
            )


        # =================================================
        # DISCHARGE TOWARD MAXIMUM ELECTROLYZER LOAD
        # =================================================

        if (
            Q_b > 0
            and
            P_input < P_EL_max
            and
            SOC
            > minimum_SOC * Q_b
        ):

            required_output = (
                P_EL_max
                - P_input
            )


            required_discharge = (
                required_output
                / discharging_efficiency
            )


            available_energy = max(
                0,
                SOC
                - minimum_SOC * Q_b
            )


            actual_discharge = min(
                required_discharge,
                available_energy
            )


            SOC -= (
                actual_discharge
            )


            P_input += (
                actual_discharge
                * discharging_efficiency
            )


            battery_discharge_MWh += (
                actual_discharge
            )


        # Prevent electrolyzer input
        # exceeding selected capacity
        P_input = min(
            P_input,
            P_EL_max
        )


        # =================================================
        # CHARGE FROM RENEWABLE SURPLUS
        # =================================================

        renewable_surplus = max(
            0,
            P_renewable
            - P_input
        )


        if Q_b > 0:

            available_storage_space = max(
                0,
                maximum_SOC * Q_b
                - SOC
            )


            possible_stored_energy = (
                renewable_surplus
                * charging_efficiency
            )


            actual_stored_energy = min(
                possible_stored_energy,
                available_storage_space
            )


            SOC += (
                actual_stored_energy
            )


            renewable_charge_input = (
                actual_stored_energy
                / charging_efficiency
            )


            battery_charge_input_MWh += (
                renewable_charge_input
            )


            curtailed_energy_MWh += max(
                0,
                renewable_surplus
                - renewable_charge_input
            )


        else:

            curtailed_energy_MWh += (
                renewable_surplus
            )


        # =================================================
        # TRACK ELECTROLYZER OPERATION
        # =================================================

        if (
            P_input
            >= P_EL_max - 1e-9
        ):

            full_load_hours += 1


        elif P_input > 0:

            partial_load_hours += 1


        else:

            idle_hours += 1


        hydrogen_energy_MWh += (
            P_input
            * interval_h
        )


        if Q_b > 0:

            SOC_history.append(
                SOC / Q_b
            )

        else:

            SOC_history.append(
                0.0
            )


    hydrogen_output_kg = (
        hydrogen_energy_MWh
        * 1000
        / battery_SEC
    )


    return {

        "H2_output_kg":
            hydrogen_output_kg,

        "Full_load_hours":
            full_load_hours,

        "Partial_load_hours":
            partial_load_hours,

        "Idle_hours":
            idle_hours,

        "Average_SOC":
            (
                np.mean(
                    SOC_history
                )
                if SOC_history
                else 0.0
            ),

        "Curtailed_energy_MWh":
            curtailed_energy_MWh,

        "Battery_charge_input_MWh":
            battery_charge_input_MWh,

        "Battery_discharge_MWh":
            battery_discharge_MWh,
    }


# =========================================================
# BATTERY ECONOMIC EVALUATION
# =========================================================

def evaluate_battery_economics(
    battery_capacity_MWh,
    hydrogen_output_kg
):

    annual_revenue = (
        hydrogen_output_kg
        * battery_hydrogen_price
    )


    battery_capex = (
        battery_capacity_MWh
        * battery_cost_per_MWh
    )


    annualized_battery_capex = (
        battery_capex
        * battery_CRF
    )


    annual_battery_opex = (
        battery_opex_fraction
        * battery_capex
    )


    electrolyzer_capex = (
        system_capex_per_MW
        * P_EL_max
    )


    annualized_electrolyzer_capex = (
        electrolyzer_capex
        * system_CRF
    )


    annual_electrolyzer_opex = (
        system_opex_per_MW
        * P_EL_max
    )


    total_annual_cost = (
        annualized_electrolyzer_capex
        + annual_electrolyzer_opex
        + annualized_battery_capex
        + annual_battery_opex
    )


    annual_profit = (
        annual_revenue
        - total_annual_cost
    )


    if hydrogen_output_kg > 0:

        LCOH = (
            total_annual_cost
            / hydrogen_output_kg
        )

    else:

        LCOH = np.nan


    return {

        "Revenue_OMR":
            annual_revenue,

        "Annual_Cost_OMR":
            total_annual_cost,

        "Profit_OMR":
            annual_profit,

        "LCOH_OMR_per_kg":
            LCOH,

        "Battery_CAPEX_OMR":
            battery_capex,
    }


# =========================================================
# RUN BATTERY OPTIMIZATION
# =========================================================

st.write("")

run_battery = st.button(
    "Run Battery Optimization",
    type="primary",
    width="stretch",
    key="run_battery_optimization",
)


if run_battery:

    if (
        minimum_SOC
        >= maximum_SOC
    ):

        st.error(
            "Maximum SOC must be greater "
            "than minimum SOC."
        )


    elif (
        P_EL_min
        > P_EL_max
    ):

        st.error(
            "Minimum electrolyzer load cannot "
            "exceed maximum electrolyzer capacity."
        )


    else:

        try:

            candidate_battery_sizes = sorted(
                set(
                    float(
                        value.strip()
                    )

                    for value
                    in candidate_battery_text.split(
                        ","
                    )

                    if value.strip()
                    != ""
                )
            )


            if not candidate_battery_sizes:

                st.error(
                    "Enter at least one "
                    "battery capacity."
                )


            elif (
                min(
                    candidate_battery_sizes
                )
                < 0
            ):

                st.error(
                    "Battery capacities "
                    "cannot be negative."
                )


            else:

                battery_results = []


                for Q_b in (
                    candidate_battery_sizes
                ):

                    simulation = (
                        simulate_battery_with_bounds(
                            battery_df,
                            Q_b
                        )
                    )


                    economics = (
                        evaluate_battery_economics(
                            Q_b,
                            simulation[
                                "H2_output_kg"
                            ]
                        )
                    )


                    battery_results.append(
                        {

                            "BatterySize_MWh":
                                Q_b,

                            "H2_output_tonnes":
                                (
                                    simulation[
                                        "H2_output_kg"
                                    ]
                                    / 1000
                                ),

                            "Revenue_OMR":
                                economics[
                                    "Revenue_OMR"
                                ],

                            "Annual_Cost_OMR":
                                economics[
                                    "Annual_Cost_OMR"
                                ],

                            "Profit_OMR":
                                economics[
                                    "Profit_OMR"
                                ],

                            "LCOH_OMR_per_kg":
                                economics[
                                    "LCOH_OMR_per_kg"
                                ],

                            "Full_load_hours":
                                simulation[
                                    "Full_load_hours"
                                ],

                            "Partial_load_hours":
                                simulation[
                                    "Partial_load_hours"
                                ],

                            "Idle_hours":
                                simulation[
                                    "Idle_hours"
                                ],

                            "Average_SOC_percent":
                                (
                                    simulation[
                                        "Average_SOC"
                                    ]
                                    * 100
                                ),

                            "Curtailed_energy_MWh":
                                simulation[
                                    "Curtailed_energy_MWh"
                                ],

                            "Battery_charge_MWh":
                                simulation[
                                    "Battery_charge_input_MWh"
                                ],

                            "Battery_discharge_MWh":
                                simulation[
                                    "Battery_discharge_MWh"
                                ],
                        }
                    )


                battery_results_df = (
                    pd.DataFrame(
                        battery_results
                    )
                )


                optimal_index = (
                    battery_results_df[
                        "Profit_OMR"
                    ].idxmax()
                )


                optimal_battery = (
                    battery_results_df.loc[
                        optimal_index
                    ]
                )


                # Save results for final page
                st.session_state[
                    "battery_results"
                ] = battery_results_df


                st.session_state[
                    "optimal_battery"
                ] = (
                    optimal_battery.to_dict()
                )


                st.session_state[
                    "battery_hydrogen_price_result"
                ] = float(
                    battery_hydrogen_price
                )


                st.session_state[
                    "battery_soc_range"
                ] = (
                    f"{minimum_SOC_percent:.0f}% - "
                    f"{maximum_SOC_percent:.0f}%"
                )


        except ValueError:

            st.error(
                "Enter battery capacities as numbers "
                "separated by commas. Example: "
                "0, 500, 1000, 2000"
            )


# =========================================================
# DISPLAY BATTERY RESULTS
# =========================================================

if (
    "battery_results"
    in st.session_state
    and
    "optimal_battery"
    in st.session_state
):

    battery_results_df = (
        st.session_state[
            "battery_results"
        ]
    )


    optimal_battery = (
        st.session_state[
            "optimal_battery"
        ]
    )


    st.divider()

    st.subheader(
        "Optimization Results"
    )


    chart_column, result_column = (
        st.columns(
            [2.2, 1],
            gap="large"
        )
    )


    # =====================================================
    # LEFT - BATTERY PROFIT CURVE
    # =====================================================

    with chart_column:

        with st.container(
            border=True
        ):

            st.markdown(
                "### Profit vs Battery Capacity"
            )


            fig_battery, ax_battery = (
                plt.subplots(
                    figsize=(10, 5.5)
                )
            )


            ax_battery.plot(
                battery_results_df[
                    "BatterySize_MWh"
                ],
                battery_results_df[
                    "Profit_OMR"
                ],
                marker="o",
                markersize=6,
                linewidth=2.5,
                color="#167D5A",
                label="Annual Profit",
            )


            ax_battery.scatter(
                optimal_battery[
                    "BatterySize_MWh"
                ],
                optimal_battery[
                    "Profit_OMR"
                ],
                color="#41B883",
                edgecolor="#0D5C42",
                linewidth=1.5,
                s=130,
                zorder=5,
                label="Maximum Profit",
            )


            ax_battery.axvline(
                x=optimal_battery[
                    "BatterySize_MWh"
                ],
                color="#78C8A7",
                linestyle="--",
                linewidth=1.5,
            )


            ax_battery.annotate(
                (
                    f"Optimal: "
                    f"{optimal_battery['BatterySize_MWh']:,.0f} MWh\n"
                    f"Profit: "
                    f"{optimal_battery['Profit_OMR']:,.0f} OMR"
                ),

                xy=(
                    optimal_battery[
                        "BatterySize_MWh"
                    ],
                    optimal_battery[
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


            ax_battery.set_xlabel(
                "Battery Capacity (MWh)"
            )


            ax_battery.set_ylabel(
                "Annual Profit (OMR)"
            )


            ax_battery.grid(
                True,
                linestyle="--",
                alpha=0.25,
            )


            ax_battery.legend()


            fig_battery.tight_layout()


            st.pyplot(
                fig_battery,
                width="stretch"
            )


            plt.close(
                fig_battery
            )


    # =====================================================
    # RIGHT - BATTERY RESULT CARD
    # =====================================================

    with result_column:

        with st.container(
            border=True
        ):

            st.caption(
                "RECOMMENDED BATTERY"
            )


            st.metric(
                "Optimal Capacity",
                (
                    f"{optimal_battery['BatterySize_MWh']:,.0f} "
                    f"MWh"
                ),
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
                    f"{optimal_battery['H2_output_tonnes']:,.1f} "
                    f"tonnes/year"
                ),
            )


            st.divider()


            st.caption(
                "AVERAGE BATTERY SOC"
            )


            st.metric(
                "Average SOC",
                (
                    f"{optimal_battery['Average_SOC_percent']:.2f}%"
                ),
            )


            st.divider()


            st.caption(
                "LCOH"
            )


            st.metric(
                "Levelized Cost",
                (
                    f"{optimal_battery['LCOH_OMR_per_kg']:.3f} "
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
                    f"{optimal_battery['Profit_OMR']:,.0f} "
                    f"OMR/year"
                ),
            )


    # =====================================================
    # BATTERY COMPARISON TABLE
    # =====================================================

    with st.expander(
        "View battery capacity comparison"
    ):

        battery_table = (
            battery_results_df.copy()
        )


        battery_table = (
            battery_table.rename(
                columns={

                    "BatterySize_MWh":
                        "Battery Capacity (MWh)",

                    "H2_output_tonnes":
                        "H₂ Production (tonnes/year)",

                    "Revenue_OMR":
                        "Revenue (OMR/year)",

                    "Annual_Cost_OMR":
                        "Annual Cost (OMR/year)",

                    "Profit_OMR":
                        "Profit (OMR/year)",

                    "LCOH_OMR_per_kg":
                        "LCOH (OMR/kg)",

                    "Full_load_hours":
                        "Full-Load Hours",

                    "Partial_load_hours":
                        "Partial-Load Hours",

                    "Idle_hours":
                        "Idle Hours",

                    "Average_SOC_percent":
                        "Average SOC (%)",

                    "Curtailed_energy_MWh":
                        "Curtailed Energy (MWh)",

                    "Battery_charge_MWh":
                        "Battery Charge Input (MWh)",

                    "Battery_discharge_MWh":
                        "Battery Discharge (MWh)",
                }
            )
        )


        st.dataframe(
            battery_table.round(3),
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
            "**Battery optimization complete.** "
            "Continue to the final system design."
        )


    with navigation_right:

        if st.button(
            "View Final Design →",
            width="stretch",
        ):

            st.switch_page(
                "pages/final_design.py"
            )


else:

    st.info(
        "Review the battery assumptions and "
        "candidate capacities, then run the optimization."
    )