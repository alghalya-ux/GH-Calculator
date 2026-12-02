import streamlit as st
import pandas as pd


# =========================================================
# PAGE HEADER
# =========================================================

st.title("4. Final System Design")

st.caption(
    "Review the recommended renewable, electrolyzer, "
    "battery, hydrogen production, and economic configuration."
)

st.divider()


# =========================================================
# CHECK REQUIRED RESULTS
# =========================================================

if "renewable_df" not in st.session_state:

    st.warning(
        "Renewable-generation data is not available. "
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


if "optimal_electrolyzer" not in st.session_state:

    st.warning(
        "Electrolyzer optimization has not been completed."
    )

    if st.button(
        "Go to Electrolyzer Optimization →",
        width="stretch",
    ):
        st.switch_page(
            "pages/electrolyzer.py"
        )

    st.stop()


if "optimal_battery" not in st.session_state:

    st.warning(
        "Battery optimization has not been completed."
    )

    if st.button(
        "Go to Battery Integration →",
        width="stretch",
    ):
        st.switch_page(
            "pages/battery.py"
        )

    st.stop()


# =========================================================
# RETRIEVE SAVED RESULTS
# =========================================================

df = st.session_state[
    "renewable_df"
]

optimal_electrolyzer = st.session_state[
    "optimal_electrolyzer"
]

optimal_battery = st.session_state[
    "optimal_battery"
]


hydrogen_selling_price = (
    st.session_state.get(
        "battery_hydrogen_price_result",
        st.session_state.get(
            "hydrogen_selling_price",
            2.5,
        ),
    )
)


battery_soc_range = (
    st.session_state.get(
        "battery_soc_range",
        "Not recorded",
    )
)


# =========================================================
# SYSTEM DEFINITION
# =========================================================

with st.expander(
    "System Definition",
    expanded=False,
):

    renewable_generation_capacity = (
        st.number_input(
            "Installed Renewable Generation Capacity (MW)",
            min_value=0.0,
            value=2060.0,
            step=10.0,
            key="final_renewable_generation_capacity",
            help=(
                "Enter the total installed solar and wind "
                "capacity represented by the uploaded "
                "renewable-generation profile."
            ),
        )
    )


# =========================================================
# RECOMMENDED CONFIGURATION
# =========================================================

st.subheader(
    "Recommended Configuration"
)


renewable_card, electrolyzer_card, battery_card = (
    st.columns(3)
)


with renewable_card:

    with st.container(
        border=True
    ):

        st.caption(
            "RENEWABLE GENERATION"
        )

        st.metric(
            "Installed Capacity",
            (
                f"{renewable_generation_capacity:,.0f} MW"
            ),
        )

        st.write(
            "Solar + wind generation system"
        )


with electrolyzer_card:

    with st.container(
        border=True
    ):

        st.caption(
            "ELECTROLYZER"
        )

        st.metric(
            "Optimal Capacity",
            (
                f"{optimal_electrolyzer['Size_MW']:,.0f} MW"
            ),
        )

        st.write(
            "Maximum-profit electrolyzer configuration"
        )


with battery_card:

    with st.container(
        border=True
    ):

        st.caption(
            "BATTERY STORAGE"
        )

        st.metric(
            "Optimal Capacity",
            (
                f"{optimal_battery['BatterySize_MWh']:,.0f} MWh"
            ),
        )

        st.write(
            f"SOC operating range: {battery_soc_range}"
        )


# =========================================================
# SYSTEM PERFORMANCE
# =========================================================

st.subheader(
    "System Performance"
)


performance_col1, performance_col2 = (
    st.columns(
        [1.35, 1],
        gap="large",
    )
)


# =========================================================
# TECHNICAL PERFORMANCE
# =========================================================

with performance_col1:

    with st.container(
        border=True
    ):

        st.markdown(
            "### Technical Performance"
        )


        technical1, technical2 = (
            st.columns(2)
        )


        with technical1:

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


        with technical2:

            st.caption(
                "ELECTROLYZER UTILIZATION"
            )

            st.metric(
                "Utilization Factor",
                (
                    f"{optimal_electrolyzer['UF_year'] * 100:.2f}%"
                ),
            )


        st.divider()


        technical3, technical4 = (
            st.columns(2)
        )


        with technical3:

            st.caption(
                "BATTERY AVERAGE SOC"
            )

            st.metric(
                "Average SOC",
                (
                    f"{optimal_battery['Average_SOC_percent']:.2f}%"
                ),
            )


        with technical4:

            st.caption(
                "CURTAILED ENERGY"
            )

            st.metric(
                "Annual Curtailment",
                (
                    f"{optimal_battery['Curtailed_energy_MWh']:,.0f} "
                    f"MWh"
                ),
            )


        st.divider()


        technical5, technical6 = (
            st.columns(2)
        )


        with technical5:

            st.caption(
                "FULL-LOAD HOURS"
            )

            st.metric(
                "Operation",
                (
                    f"{optimal_battery['Full_load_hours']:,.0f} "
                    f"h/year"
                ),
            )


        with technical6:

            st.caption(
                "PARTIAL-LOAD HOURS"
            )

            st.metric(
                "Operation",
                (
                    f"{optimal_battery['Partial_load_hours']:,.0f} "
                    f"h/year"
                ),
            )


# =========================================================
# ECONOMIC PERFORMANCE
# =========================================================

with performance_col2:

    with st.container(
        border=True
    ):

        st.markdown(
            "### Economic Performance"
        )


        st.caption(
            "HYDROGEN SELLING PRICE"
        )

        st.metric(
            "Selling Price",
            (
                f"{hydrogen_selling_price:.2f} "
                f"OMR/kg H₂"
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
                f"OMR/kg H₂"
            ),
        )


        st.divider()


        st.caption(
            "ANNUAL REVENUE"
        )

        st.metric(
            "Revenue",
            (
                f"{optimal_battery['Revenue_OMR']:,.0f} "
                f"OMR/year"
            ),
        )


        st.divider()

        st.caption(
            "ANNUAL SYSTEM COST"
        )

        st.metric(
            "Annual Cost",
            (
                f"{optimal_battery['Annual_Cost_OMR']:,.0f} "
                f"OMR/year"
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


# =========================================================
# FINAL SUMMARY TABLE
# =========================================================

st.subheader(
    "System Summary"
)


final_summary = pd.DataFrame(
    {

        "Parameter": [

            "Renewable Generation Capacity",

            "Optimal Electrolyzer Capacity",

            "Optimal Battery Capacity",

            "Annual Hydrogen Production",

            "Hydrogen Selling Price",

            "LCOH",

            "Annual Revenue",

            "Annual System Cost",

            "Annual Profit",

            "Electrolyzer Utilization Factor",

            "Battery Average SOC",

            "Battery SOC Operating Range",

            "Full-Load Operating Hours",

            "Partial-Load Operating Hours",

            "Idle Hours",

            "Curtailed Renewable Energy",
        ],


        "Value": [

            f"{renewable_generation_capacity:,.0f}",

            (
                f"{optimal_electrolyzer['Size_MW']:,.0f}"
            ),

            (
                f"{optimal_battery['BatterySize_MWh']:,.0f}"
            ),

            (
                f"{optimal_battery['H2_output_tonnes']:,.1f}"
            ),

            (
                f"{hydrogen_selling_price:.2f}"
            ),

            (
                f"{optimal_battery['LCOH_OMR_per_kg']:.3f}"
            ),

            (
                f"{optimal_battery['Revenue_OMR']:,.0f}"
            ),

            (
                f"{optimal_battery['Annual_Cost_OMR']:,.0f}"
            ),

            (
                f"{optimal_battery['Profit_OMR']:,.0f}"
            ),

            (
                f"{optimal_electrolyzer['UF_year'] * 100:.2f}"
            ),

            (
                f"{optimal_battery['Average_SOC_percent']:.2f}"
            ),

            battery_soc_range,

            (
                f"{optimal_battery['Full_load_hours']:,.0f}"
            ),

            (
                f"{optimal_battery['Partial_load_hours']:,.0f}"
            ),

            (
                f"{optimal_battery['Idle_hours']:,.0f}"
            ),

            (
                f"{optimal_battery['Curtailed_energy_MWh']:,.0f}"
            ),
        ],


        "Unit": [

            "MW",

            "MW",

            "MWh",

            "tonnes/year",

            "OMR/kg H₂",

            "OMR/kg H₂",

            "OMR/year",

            "OMR/year",

            "OMR/year",

            "%",

            "%",

            "",

            "hours/year",

            "hours/year",

            "hours/year",

            "MWh/year",
        ],
    }
)


st.dataframe(
    final_summary,
    width="stretch",
    hide_index=True,
)


# =========================================================
# DESIGN RECOMMENDATION
# =========================================================

st.subheader(
    "Design Recommendation"
)


st.success(
    f"Recommended configuration: "
    f"{renewable_generation_capacity:,.0f} MW of installed "
    f"renewable generation capacity, a "
    f"{optimal_electrolyzer['Size_MW']:,.0f} MW electrolyzer, "
    f"and a "
    f"{optimal_battery['BatterySize_MWh']:,.0f} MWh battery. "
    f"The modeled configuration produces approximately "
    f"{optimal_battery['H2_output_tonnes']:,.1f} tonnes of "
    f"hydrogen per year at an LCOH of "
    f"{optimal_battery['LCOH_OMR_per_kg']:.3f} OMR/kg H₂, "
    f"with an estimated annual profit of "
    f"{optimal_battery['Profit_OMR']:,.0f} OMR/year."
)


# =========================================================
# MODEL NOTE
# =========================================================

with st.expander(
    "Economic model note"
):

    st.info(
        "The electrolyzer optimization and battery integration "
        "currently retain their existing economic methodologies. "
        "The final system page reports the battery-module economic "
        "results for the battery-integrated configuration."
    )