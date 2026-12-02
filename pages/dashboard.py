import streamlit as st


# =========================================================
# PAGE HEADER
# =========================================================

st.title("Dashboard")

st.caption(
    "Green hydrogen system design and techno-economic optimization"
)


# =========================================================
# CHECK COMPLETION STATUS
# =========================================================

renewables_complete = (
    "renewable_df"
    in st.session_state
)

electrolyzer_complete = (
    "optimal_electrolyzer"
    in st.session_state
)

battery_complete = (
    "optimal_battery"
    in st.session_state
)


# =========================================================
# RETRIEVE RESULTS SAFELY
# =========================================================

renewable_df = (
    st.session_state.get(
        "renewable_df"
    )
)

optimal_electrolyzer = (
    st.session_state.get(
        "optimal_electrolyzer"
    )
)

optimal_battery = (
    st.session_state.get(
        "optimal_battery"
    )
)


# =========================================================
# TOP KPI CARDS
# =========================================================

st.subheader(
    "System Overview"
)


kpi1, kpi2, kpi3 = (
    st.columns(3)
)


# ---------------------------------------------------------
# RENEWABLE CARD
# ---------------------------------------------------------

with kpi1:

    with st.container(
        border=True
    ):

        st.caption(
            "RENEWABLE PROFILE"
        )

        if renewables_complete:

            st.metric(
                "Peak Generation",
                (
                    f"{renewable_df['Total'].max():,.0f} "
                    f"MW"
                ),
            )

            st.caption(
                "✓ Generation profile loaded"
            )

        else:

            st.metric(
                "Peak Generation",
                "—",
            )

            st.caption(
                "○ Awaiting renewable data"
            )


# ---------------------------------------------------------
# ELECTROLYZER CARD
# ---------------------------------------------------------

with kpi2:

    with st.container(
        border=True
    ):

        st.caption(
            "ELECTROLYZER"
        )

        if electrolyzer_complete:

            st.metric(
                "Optimal Capacity",
                (
                    f"{optimal_electrolyzer['Size_MW']:,.0f} "
                    f"MW"
                ),
            )

            st.caption(
                "✓ Optimization complete"
            )

        else:

            st.metric(
                "Optimal Capacity",
                "—",
            )

            st.caption(
                "○ Awaiting optimization"
            )


# ---------------------------------------------------------
# BATTERY CARD
# ---------------------------------------------------------

with kpi3:

    with st.container(
        border=True
    ):

        st.caption(
            "BATTERY STORAGE"
        )

        if battery_complete:

            st.metric(
                "Optimal Capacity",
                (
                    f"{optimal_battery['BatterySize_MWh']:,.0f} "
                    f"MWh"
                ),
            )

            st.caption(
                "✓ Optimization complete"
            )

        else:

            st.metric(
                "Optimal Capacity",
                "—",
            )

            st.caption(
                "○ Awaiting optimization"
            )


# =========================================================
# LOWER DASHBOARD
# =========================================================

st.write("")

workflow_area, performance_area = (
    st.columns(
        [1.15, 1],
        gap="large"
    )
)


# =========================================================
# LEFT - WORKFLOW
# =========================================================

with workflow_area:

    with st.container(
        border=True
    ):

        st.markdown(
            "### Design Workflow"
        )

        st.caption(
            "Complete each stage to build the final system configuration."
        )


        # --------------------------------------------------
        # STEP 01
        # --------------------------------------------------

        if renewables_complete:

            st.success(
                "✓ 01 · Renewable Analysis"
            )

        else:

            st.info(
                "○ 01 · Renewable Analysis"
            )


        if st.button(
            "Open Renewable Analysis",
            width="stretch",
            key="dashboard_renewables",
        ):

            st.switch_page(
                "pages/renewables.py"
            )


        st.write("")


        # --------------------------------------------------
        # STEP 02
        # --------------------------------------------------

        if electrolyzer_complete:

            st.success(
                "✓ 02 · Electrolyzer Optimization"
            )

        else:

            st.info(
                "○ 02 · Electrolyzer Optimization"
            )


        if st.button(
            "Open Electrolyzer Optimization",
            width="stretch",
            key="dashboard_electrolyzer",
        ):

            st.switch_page(
                "pages/electrolyzer.py"
            )


        st.write("")


        # --------------------------------------------------
        # STEP 03
        # --------------------------------------------------

        if battery_complete:

            st.success(
                "✓ 03 · Battery Integration"
            )

        else:

            st.info(
                "○ 03 · Battery Integration"
            )


        if st.button(
            "Open Battery Integration",
            width="stretch",
            key="dashboard_battery",
        ):

            st.switch_page(
                "pages/battery.py"
            )


        st.write("")


        # --------------------------------------------------
        # STEP 04
        # --------------------------------------------------

        if (
            renewables_complete
            and electrolyzer_complete
            and battery_complete
        ):

              st.success(
                "✓ 04 · Final System Design"
            )

        else:

            st.info(
                "○ 04 · Final System Design"
            )


        if st.button(
            "Open Final System Design",
          width="stretch",
            key="dashboard_final",
        ):

            st.switch_page(
                "pages/final_design.py"
            )


# =========================================================
# RIGHT - PERFORMANCE SUMMARY
# =========================================================

with performance_area:

    with st.container(
        border=True
    ):

        st.markdown(
            "### Performance Overview"
        )

        st.caption(
            "Key technical and economic outputs"
        )


        # --------------------------------------------------
        # HYDROGEN PRODUCTION
        # --------------------------------------------------

        st.caption(
            "HYDROGEN PRODUCTION"
        )

        if battery_complete:

            st.metric(
                "Annual Production",
                (
                    f"{optimal_battery['H2_output_tonnes']:,.1f} "
                    f"tonnes/year"
                ),
            )

        elif electrolyzer_complete:

            st.metric(
                "Annual Production",
                (
                    f"{optimal_electrolyzer['Hydrogen_tonnes']:,.1f} "
                    f"tonnes/year"
                ),
            )

        else:

            st.metric(
                "Annual Production",
                "—",
            )


        st.divider()


        # --------------------------------------------------
        # LCOH
        # --------------------------------------------------

        st.caption(
            "LCOH"
        )

        if battery_complete:

            st.metric(
                "Levelized Cost",
                (
                    f"{optimal_battery['LCOH_OMR_per_kg']:.3f} "
                    f"OMR/kg H₂"
                ),
            )

        elif electrolyzer_complete:

            st.metric(
                "Levelized Cost",
                (
                    f"{optimal_electrolyzer['LCOH_OMR_per_kg']:.3f} "
                    f"OMR/kg H₂"
                ),
            )

        else:

            st.metric(
                "Levelized Cost",
                "—",
            )


        st.divider()


        # --------------------------------------------------
        # ANNUAL PROFIT
        # --------------------------------------------------

        st.caption(
            "ANNUAL PROFIT"
        )

        if battery_complete:

            st.metric(
                "Estimated Profit",
                (
                    f"{optimal_battery['Profit_OMR']:,.0f} "
                    f"OMR/year"
                ),
            )

        elif electrolyzer_complete:

            st.metric(
                "Estimated Profit",
                (
                    f"{optimal_electrolyzer['Profit_OMR']:,.0f} "
                    f"OMR/year"
                ),
            )

        else:

            st.metric(
                "Estimated Profit",
                "—",
            )


# =========================================================
# FINAL SYSTEM SNAPSHOT
# =========================================================

if (
    renewables_complete
    and electrolyzer_complete
    and battery_complete
):

    st.write("")

    st.subheader(
        "Final System Snapshot"
    )


    final1, final2, final3, final4 = (
        st.columns(4)
    )


    with final1:

        st.metric(
            "Peak Renewable",
            (
                f"{renewable_df['Total'].max():,.0f} "
                f"MW"
            ),
            border=True,
        )


    with final2:

        st.metric(
            "Electrolyzer",
            (
                f"{optimal_electrolyzer['Size_MW']:,.0f} "
                f"MW"
            ),
            border=True,
        )


    with final3:

        st.metric(
            "Battery",
            (
                f"{optimal_battery['BatterySize_MWh']:,.0f} "
                f"MWh"
            ),
            border=True,
        )


    with final4:

        st.metric(
            "H₂ Production",
            (
                f"{optimal_battery['H2_output_tonnes']:,.1f} "
                f"t/year"
            ),
            border=True,
        )


# =========================================================
# MODEL INFORMATION
# =========================================================

st.write("")

with st.expander(
    "About the design model"
):

    st.write(
        """
        **Renewable Analysis**  
        Evaluates the uploaded hourly solar, wind and combined
        renewable-generation profile.

        **Electrolyzer Optimization**  
        Evaluates candidate electrolyzer capacities and selects
        the maximum-profit configuration.

        **Battery Integration**  
        Simulates hourly battery charging and discharging within
        the selected SOC operating range.

        **Final System Design**  
        Summarizes the optimized technical and economic system
        configuration.
        """
    )