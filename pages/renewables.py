import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt


# =========================================================
# PAGE HEADER
# =========================================================

st.title("1. Renewable Analysis")

st.caption(
    "Hourly renewable resource assessment for "
    "green hydrogen system design."
)


# =========================================================
# UPLOAD SECTION
# =========================================================

with st.container(border=True):

    upload_left, upload_right = st.columns(
        [2.4, 1],
        vertical_alignment="center",
    )

    with upload_left:

        st.markdown(
            "#### Renewable Generation Profile"
        )

        uploaded_file = st.file_uploader(
            "Upload hourly generation data",
            type=["xlsx"],
            label_visibility="collapsed",
        )

    with upload_right:

        st.caption(
            "SUPPORTED FORMAT"
        )

        st.write(
            "**Excel · .xlsx**"
        )

        st.caption(
            "Solar, wind and combined hourly generation"
        )


# =========================================================
# PROCESS UPLOADED FILE
# =========================================================

if uploaded_file is not None:

    try:

        df = pd.read_excel(
            uploaded_file
        )

    except Exception as error:

        st.error(
            f"The Excel file could not be read: {error}"
        )

        st.stop()


    # -----------------------------------------------------
    # CLEAN COLUMN NAMES
    # -----------------------------------------------------

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.replace(
            "\xa0",
            "",
            regex=False,
        )
    )


    # -----------------------------------------------------
    # RENAME ORIGINAL FYP COLUMNS
    # -----------------------------------------------------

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
            "Required generation columns were not found: "
            + ", ".join(
                missing_columns
            )
        )

        st.stop()


    # -----------------------------------------------------
    # CONVERT TO NUMERIC
    # -----------------------------------------------------

    for column in required_columns:

        df[column] = pd.to_numeric(
            df[column],
            errors="coerce",
        ).fillna(0)


        df[column] = df[
            column
        ].clip(
            lower=0
        )


    df[
        "Hour Index"
    ] = range(
        len(df)
    )


    # -----------------------------------------------------
    # SAVE FOR OTHER PAGES
    # -----------------------------------------------------

    st.session_state[
        "renewable_df"
    ] = df


# =========================================================
# EMPTY STATE
# =========================================================

if "renewable_df" not in st.session_state:

    st.info(
        "Upload a renewable-generation profile "
        "to begin the assessment."
    )

    st.stop()


# =========================================================
# LOAD SAVED DATA
# =========================================================

df = st.session_state[
    "renewable_df"
]


# =========================================================
# SMALL STATUS ROW
# =========================================================

status_left, status_right = st.columns(
    [3, 1],
    vertical_alignment="center",
)


with status_left:

    st.success(
        f"Generation profile ready · "
        f"{len(df):,} hourly records"
    )


with status_right:

    if st.button(
        "Continue to Electrolyzer →",
        width="stretch",
        key="renewable_continue_top",
    ):

        st.switch_page(
            "pages/electrolyzer.py"
        )


st.write("")


# =========================================================
# HELPER FUNCTION FOR CHART STYLE
# =========================================================

def style_axis(
    ax,
    ylabel="Power (MW)",
):

    ax.set_xlabel(
        "Hour of Year",
        color="#68766F",
    )

    ax.set_ylabel(
        ylabel,
        color="#68766F",
    )

    ax.tick_params(
        axis="both",
        colors="#7A8781",
        labelsize=8,
    )

    ax.grid(
        True,
        axis="y",
        linestyle="--",
        linewidth=0.7,
        alpha=0.20,
    )

    ax.spines[
        "top"
    ].set_visible(False)

    ax.spines[
        "right"
    ].set_visible(False)

    ax.spines[
        "left"
    ].set_color(
        "#DDE5E0"
    )

    ax.spines[
        "bottom"
    ].set_color(
        "#DDE5E0"
    )

    ax.set_facecolor(
        "#FFFFFF"
    )


# =========================================================
# PRIMARY DASHBOARD LAYOUT
# =========================================================

graph_area, summary_area = st.columns(
    [3.15, 1],
    gap="medium",
)


# =========================================================
# LEFT SIDE
# =========================================================

with graph_area:

    # =====================================================
    # COMBINED GENERATION
    # =====================================================

    with st.container(
        border=True
    ):

        header_left, header_right = st.columns(
            [3, 1],
            vertical_alignment="center",
        )


        with header_left:

            st.markdown(
                "### Combined Renewable Generation"
            )

            st.caption(
                "Hourly solar + wind generation supplied "
                "to the hydrogen-production system"
            )


        with header_right:

            st.metric(
                "Annual Energy",
                (
                    f"{df['Total'].sum() / 1_000_000:,.2f} "
                    f"TWh"
                ),
            )


        fig_combined, ax_combined = plt.subplots(
            figsize=(12, 4.1)
        )


        ax_combined.plot(
            df["Hour Index"],
            df["Total"],
            color="#31966F",
            linewidth=1.15,
        )


        ax_combined.fill_between(
            df["Hour Index"],
            df["Total"],
            color="#CFE7DB",
            alpha=0.70,
        )


        style_axis(
            ax_combined
        )


        fig_combined.tight_layout()


        st.pyplot(
            fig_combined,
            width="stretch",
        )


        plt.close(
            fig_combined
        )


    # =====================================================
    # SOLAR + WIND
    # =====================================================

    solar_area, wind_area = st.columns(
        2,
        gap="medium",
    )


    # =====================================================
    # SOLAR
    # =====================================================

    with solar_area:

        with st.container(
            border=True
        ):

            st.markdown(
                "#### Solar Generation"
            )

            st.caption(
                "Hourly solar output"
            )


            fig_solar, ax_solar = plt.subplots(
                figsize=(6, 3.5)
            )


            ax_solar.plot(
                df["Hour Index"],
                df["Solar"],
                color="#D89B3C",
                linewidth=0.95,
            )


            ax_solar.fill_between(
                df["Hour Index"],
                df["Solar"],
                color="#F5DDB2",
                alpha=0.65,
            )


            style_axis(
                ax_solar
            )


            fig_solar.tight_layout()


            st.pyplot(
                fig_solar,
                width="stretch",
            )


            plt.close(
                fig_solar
            )


    # =====================================================
    # WIND
    # =====================================================

    with wind_area:

        with st.container(
            border=True
        ):

            st.markdown(
                "#### Wind Generation"
            )

            st.caption(
                "Hourly wind output"
            )


            fig_wind, ax_wind = plt.subplots(
                figsize=(6, 3.5)
            )


            ax_wind.plot(
                df["Hour Index"],
                df["Wind"],
                color="#6B9EB3",
                linewidth=0.95,
            )


            ax_wind.fill_between(
                df["Hour Index"],
                df["Wind"],
                color="#CDE0E8",
                alpha=0.70,
            )


            style_axis(
                ax_wind
            )


            fig_wind.tight_layout()


            st.pyplot(
                fig_wind,
                width="stretch",
            )


            plt.close(
                fig_wind
            )


# =========================================================
# RIGHT SIDE - RESOURCE OVERVIEW
# =========================================================

with summary_area:

    with st.container(
        border=True
    ):

        st.markdown(
            "### Resource Overview"
        )

        st.caption(
            "Key characteristics of the uploaded profile"
        )


        st.write("")


        # --------------------------------------------------
        # PEAK
        # --------------------------------------------------

        st.caption(
            "PEAK GENERATION"
        )

        st.metric(
            "Maximum",
            f"{df['Total'].max():,.0f} MW",
        )


        st.divider()


        # --------------------------------------------------
        # AVERAGE
        # --------------------------------------------------

        st.caption(
            "AVERAGE GENERATION"
        )

        st.metric(
            "Average",
            f"{df['Total'].mean():,.0f} MW",
        )


        st.divider()


        # --------------------------------------------------
        # MINIMUM
        # --------------------------------------------------

        st.caption(
            "MINIMUM GENERATION"
        )

        st.metric(
            "Minimum",
            f"{df['Total'].min():,.0f} MW",
        )


        st.divider()


        # --------------------------------------------------
        # ANNUAL ENERGY
        # --------------------------------------------------

        annual_energy_MWh = (
            df[
                "Total"
            ].sum()
        )


        st.caption(
            "ANNUAL ENERGY"
        )

        st.metric(
            "Renewable Output",
            (
                f"{annual_energy_MWh / 1_000_000:,.2f} "
                f"TWh"
            ),
        )


        st.divider()


        # --------------------------------------------------
        # DATA COVERAGE
        # --------------------------------------------------

        st.caption(
            "DATA COVERAGE"
        )

        st.metric(
            "Hourly Records",
            f"{len(df):,}",
        )


        st.caption(
            "Hourly time-series dataset"
        )


# =========================================================
# BOTTOM NAVIGATION
# =========================================================

st.write("")

with st.container(
    border=True
):

    nav_text, nav_button = st.columns(
        [3, 1],
        vertical_alignment="center",
    )


    with nav_text:

        st.markdown(
            "**Renewable resource assessment complete**"
        )

        st.caption(
            "The generation profile is available to "
            "the electrolyzer optimization model."
        )


    with nav_button:

        if st.button(
            "Continue →",
            type="primary",
            width="stretch",
            key="renewable_continue_bottom",
        ):

            st.switch_page(
                "pages/electrolyzer.py"
            )