import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


# =========================================================
# PAGE HEADER
# =========================================================

st.title("1. Renewable Analysis")

st.caption(
    "Upload and evaluate the renewable-generation profile "
    "used as the input to the green hydrogen system."
)

st.divider()


# =========================================================
# FILE UPLOAD
# =========================================================

uploaded_file = st.file_uploader(
    "Upload Renewable Generation Excel File",
    type=["xlsx"],
)


if uploaded_file is not None:

    try:
        df = pd.read_excel(uploaded_file)

    except Exception as error:

        st.error(
            f"The Excel file could not be read: {error}"
        )

        st.stop()


    # =====================================================
    # CLEAN COLUMN NAMES
    # =====================================================

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.replace(
            "\xa0",
            "",
            regex=False
        )
    )


    # =====================================================
    # RENAME ORIGINAL FYP COLUMNS
    # =====================================================

    df = df.rename(
        columns={
            "PV (2000 MW)": "Solar",
            "Wind MW (60MW)": "Wind",
            "Wind MW (60MW) ": "Wind",
            "Total MWh": "Total",
            "Total MWh ": "Total",
            "Total_MWh": "Total",
        }
    )


    required_columns = [
        "Solar",
        "Wind",
        "Total",
    ]


    missing_columns = [
        column
        for column in required_columns
        if column not in df.columns
    ]


    if missing_columns:

        st.error(
            "These required columns could not be found: "
            + ", ".join(missing_columns)
        )

        st.stop()


    # =====================================================
    # PREPARE GENERATION DATA
    # =====================================================

    for column in required_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        ).fillna(0)


    df["Hour Index"] = range(
        len(df)
    )


    # =====================================================
    # SAVE FOR OTHER PAGES
    # =====================================================

    st.session_state[
        "renewable_df"
    ] = df


    st.success(
        f"Generation profile loaded successfully · "
        f"{len(df):,} hourly records"
    )


# =========================================================
# RENEWABLE DASHBOARD
# =========================================================

if "renewable_df" in st.session_state:

    df = st.session_state[
        "renewable_df"
    ]


    st.subheader(
        "Renewable Resource Dashboard"
    )


    # =====================================================
    # MAIN DASHBOARD LAYOUT
    # =====================================================

    graph_area, resource_area = st.columns(
        [3, 1],
        gap="large"
    )


    # =====================================================
    # LEFT SIDE - ALL GENERATION GRAPHS
    # =====================================================

    with graph_area:

        # =================================================
        # COMBINED GENERATION
        # =================================================

        with st.container(
            border=True
        ):

            st.markdown(
                "### Combined Renewable Generation"
            )


            fig_combined, ax_combined = plt.subplots(
                figsize=(12, 4.5)
            )


            ax_combined.plot(
                df["Hour Index"],
                df["Total"],
                color="#167D5A",
                linewidth=1.2,
            )


            ax_combined.fill_between(
                df["Hour Index"],
                df["Total"],
                color="#B9DFD0",
                alpha=0.55,
            )


            ax_combined.set_xlabel(
                "Hour Index"
            )


            ax_combined.set_ylabel(
                "Power (MW)"
            )


            ax_combined.grid(
                True,
                axis="y",
                linestyle="--",
                alpha=0.25,
            )


            ax_combined.spines[
                "top"
            ].set_visible(False)

            ax_combined.spines[
                "right"
            ].set_visible(False)


            fig_combined.tight_layout()


            st.pyplot(
                fig_combined,
                width="stretch"
            )


            plt.close(
                fig_combined
            )


        # =================================================
        # SOLAR + WIND ROW
        # =================================================

        solar_area, wind_area = st.columns(
            2,
            gap="medium"
        )


        # =================================================
        # SOLAR GENERATION
        # =================================================

        with solar_area:

            with st.container(
                border=True
            ):

                st.markdown(
                    "### Solar Generation"
                )


                fig_solar, ax_solar = plt.subplots(
                    figsize=(6, 4)
                )


                ax_solar.plot(
                    df["Hour Index"],
                    df["Solar"],
                    color="#E8A33A",
                    linewidth=1,
                )


                ax_solar.fill_between(
                    df["Hour Index"],
                    df["Solar"],
                    color="#F6D79E",
                    alpha=0.55,
                )


                ax_solar.set_xlabel(
                    "Hour Index"
                )


                ax_solar.set_ylabel(
                    "Power (MW)"
                )


                ax_solar.grid(
                    True,
                    axis="y",
                    linestyle="--",
                    alpha=0.25,
                )


                ax_solar.spines[
                    "top"
                ].set_visible(False)

                ax_solar.spines[
                    "right"
                ].set_visible(False)


                fig_solar.tight_layout()


                st.pyplot(
                    fig_solar,
                    width="stretch"
                )


                plt.close(
                    fig_solar
                )


        # =================================================
        # WIND GENERATION
        # =================================================

        with wind_area:

            with st.container(
                border=True
            ):

                st.markdown(
                    "### Wind Generation"
                )


                fig_wind, ax_wind = plt.subplots(
                    figsize=(6, 4)
                )


                ax_wind.plot(
                    df["Hour Index"],
                    df["Wind"],
                    color="#6CA6BE",
                    linewidth=1,
                )


                ax_wind.fill_between(
                    df["Hour Index"],
                    df["Wind"],
                    color="#C8E0EA",
                    alpha=0.55,
                )


                ax_wind.set_xlabel(
                    "Hour Index"
                )


                ax_wind.set_ylabel(
                    "Power (MW)"
                )


                ax_wind.grid(
                    True,
                    axis="y",
                    linestyle="--",
                    alpha=0.25,
                )


                ax_wind.spines[
                    "top"
                ].set_visible(False)

                ax_wind.spines[
                    "right"
                ].set_visible(False)


                fig_wind.tight_layout()


                st.pyplot(
                    fig_wind,
                    width="stretch"
                )


                plt.close(
                    fig_wind
                )


    # =====================================================
    # RIGHT SIDE - RESOURCE OVERVIEW
    # =====================================================

    with resource_area:

        with st.container(
            border=True
        ):

            st.markdown(
                "### Resource Overview"
            )


            st.caption(
                "PEAK GENERATION"
            )

            st.metric(
                "Maximum",
                f"{df['Total'].max():,.0f} MW",
            )


            st.divider()


            st.caption(
                "AVERAGE GENERATION"
            )

            st.metric(
                "Average",
                f"{df['Total'].mean():,.0f} MW",
            )


            st.divider()


            st.caption(
                "MINIMUM GENERATION"
            )

            st.metric(
                "Minimum",
                f"{df['Total'].min():,.0f} MW",
            )


            st.divider()


            annual_energy_MWh = (
                df[
                    "Total"
                ].sum()
            )


            st.caption(
                "ANNUAL RENEWABLE ENERGY"
            )

            st.metric(
                "Energy",
                (
                    f"{annual_energy_MWh:,.0f} "
                    f"MWh"
                ),
            )


            st.divider()


            st.caption(
                "DATA COVERAGE"
            )

            st.metric(
                "Hourly Records",
                f"{len(df):,}",
            )


            st.divider()


            # =============================================
            # RESOURCE MIX
            # =============================================

            solar_energy = (
                df[
                    "Solar"
                ].sum()
            )

            wind_energy = (
                df[
                    "Wind"
                ].sum()
            )


            total_source_energy = (
                solar_energy
                + wind_energy
            )


            if total_source_energy > 0:

                solar_share = (
                    solar_energy
                    / total_source_energy
                    * 100
                )

                wind_share = (
                    wind_energy
                    / total_source_energy
                    * 100
                )

            else:

                solar_share = 0

                wind_share = 0


            st.caption(
                "ENERGY MIX"
            )


            st.write(
                f"**Solar:** "
                f"{solar_share:.1f}%"
            )


            st.progress(
                solar_share / 100
            )


            st.write(
                f"**Wind:** "
                f"{wind_share:.1f}%"
            )


            st.progress(
                wind_share / 100
            )


    # =====================================================
    # NEXT STEP
    # =====================================================

    st.divider()


    navigation_left, navigation_right = st.columns(
        [3, 1]
    )


    with navigation_left:

        st.write(
            "**Renewable analysis complete.** "
            "The generation profile is ready "
            "for electrolyzer optimization."
        )


    with navigation_right:

        if st.button(
            "Continue to Electrolyzer →",
            width="stretch",
        ):

            st.switch_page(
                "pages/electrolyzer.py"
            )


else:

    st.info(
        "Upload an Excel renewable-generation "
        "profile to begin the analysis."
    )