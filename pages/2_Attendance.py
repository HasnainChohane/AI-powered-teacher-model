
from datetime import date

import pandas as pd
import streamlit as st

import attendance_service
import config
from database import create_tables


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="Attendance Management",
    page_icon="A",
    layout="wide",
    initial_sidebar_state="expanded",
)

create_tables()

# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown("""
<style>
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2rem;
        max-width: 1500px;
    }

    .main-title {
        font-size: 30px;
        font-weight: 750;
        color: var(--text-color);
        margin-bottom: 4px;
    }

    .sub-title {
        color: var(--text-color);
        opacity: 0.65;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: var(--secondary-background-color);
        border: 1px solid rgba(128,128,128,0.18);
        border-radius: 12px;
        padding: 18px;
        min-height: 115px;
    }

    .metric-label {
        font-size: 13px;
        opacity: 0.7;
        margin-bottom: 10px;
    }

    .metric-value {
        font-size: 27px;
        font-weight: 750;
        color: var(--text-color);
    }

    .section-heading {
        font-size: 19px;
        font-weight: 700;
        margin-top: 12px;
        margin-bottom: 14px;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid rgba(128,128,128,0.2);
        border-radius: 10px;
        overflow: hidden;
    }

    div.stButton > button {
        border-radius: 8px;
        font-weight: 600;
        min-height: 40px;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def metric_card(label, value):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def normalize_summary(data):
    if data is None or data.empty:
        return pd.DataFrame()

    data = data.copy()

    if "attendance_%" not in data.columns:
        data["attendance_%"] = 0

    if "total_days" not in data.columns:
        data["total_days"] = 0

    data["attendance_%"] = pd.to_numeric(
        data["attendance_%"], errors="coerce"
    ).fillna(0)

    data["total_days"] = pd.to_numeric(
        data["total_days"], errors="coerce"
    ).fillna(0)

    return data


def download_csv(data, filename):
    csv = data.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="Download CSV",
        data=csv,
        file_name=filename,
        mime="text/csv",
        use_container_width=True,
    )


# =========================================================
# HEADER
# =========================================================

st.markdown(
    '<div class="main-title">Attendance Management</div>',
    unsafe_allow_html=True,
)

st.markdown(
    '<div class="sub-title">Manage daily attendance, monitor student participation, and review attendance performance.</div>',
    unsafe_allow_html=True,
)

# =========================================================
# NAVIGATION
# =========================================================

tab_dashboard, tab_mark, tab_reports = st.tabs(
    [
        "Dashboard",
        "Mark Attendance",
        "Attendance Reports",
    ]
)


# =========================================================
# 1. DASHBOARD
# =========================================================

with tab_dashboard:

    st.markdown(
        '<div class="section-heading">Attendance Overview</div>',
        unsafe_allow_html=True,
    )

    selected_date = st.date_input(
        "Select attendance date",
        value=date.today(),
        key="dashboard_date",
    ).isoformat()

    try:
        daily_sheet = attendance_service.get_attendance_by_date(
            selected_date
        )

        summary = attendance_service.get_attendance_summary()
        summary = normalize_summary(summary)

        if daily_sheet is None:
            daily_sheet = pd.DataFrame()

        daily_sheet = daily_sheet.copy()

    except Exception as error:
        st.error(f"Unable to load attendance data: {error}")
        daily_sheet = pd.DataFrame()
        summary = pd.DataFrame()

    if daily_sheet.empty:
        st.info(
            "No attendance records or students were found for this date. "
            "Add students first or mark attendance."
        )

        total_students = 0
        present_count = 0
        absent_count = 0
        late_count = 0
        leave_count = 0

    else:

        if "status" not in daily_sheet.columns:
            daily_sheet["status"] = "Not marked"

        daily_sheet["status"] = daily_sheet["status"].fillna(
            "Not marked"
        )

        status_counts = (
            daily_sheet["status"]
            .astype(str)
            .str.strip()
            .str.lower()
            .value_counts()
        )

        total_students = len(daily_sheet)
        present_count = int(status_counts.get("present", 0))
        absent_count = int(status_counts.get("absent", 0))
        late_count = int(status_counts.get("late", 0))
        leave_count = int(status_counts.get("leave", 0))

    # Metrics

    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        metric_card("Total Students", total_students)

    with col2:
        metric_card("Present", present_count)

    with col3:
        metric_card("Absent", absent_count)

    with col4:
        metric_card("Late", late_count)

    with col5:
        metric_card("On Leave", leave_count)

    st.divider()

    # Daily attendance chart

    st.markdown(
        '<div class="section-heading">Daily Attendance Statistics</div>',
        unsafe_allow_html=True,
    )

    chart_data = pd.DataFrame(
        {
            "Status": ["Present", "Absent", "Late", "Leave"],
            "Students": [
                present_count,
                absent_count,
                late_count,
                leave_count,
            ],
        }
    )

    if total_students > 0:
        chart_col, info_col = st.columns([1.5, 1])

        with chart_col:
            st.bar_chart(
                chart_data.set_index("Status"),
                y="Students",
                height=280,
            )

        with info_col:
            marked = (
                present_count
                + absent_count
                + late_count
                + leave_count
            )

            unmarked = max(total_students - marked, 0)

            st.markdown("#### Attendance Completion")

            completion = (
                (marked / total_students) * 100
                if total_students
                else 0
            )

            st.progress(completion / 100)

            st.metric(
                "Marked Attendance",
                f"{completion:.1f}%",
            )

            st.metric(
                "Not Marked",
                unmarked,
            )

    else:
        st.info("Daily statistics will appear after attendance is marked.")

    # Overall student performance

    st.divider()

    st.markdown(
        '<div class="section-heading">Overall Student Performance</div>',
        unsafe_allow_html=True,
    )

    if summary.empty:
        st.info("No attendance history available yet.")

    else:

        if "name" in summary.columns:

            average_attendance = summary["attendance_%"].mean()

            col1, col2 = st.columns(2)

            with col1:
                st.metric(
                    "Average Attendance",
                    f"{average_attendance:.1f}%",
                )

            with col2:
                st.metric(
                    "Students Tracked",
                    len(summary),
                )

            st.bar_chart(
                summary.set_index("name")["attendance_%"],
                height=300,
            )

        else:
            st.warning("Student names are missing from the summary data.")


# =========================================================
# 2. MARK ATTENDANCE
# =========================================================

with tab_mark:

    st.markdown(
        '<div class="section-heading">Daily Attendance Register</div>',
        unsafe_allow_html=True,
    )

    selected_date = st.date_input(
        "Attendance Date",
        value=date.today(),
        key="mark_date",
    ).isoformat()

    try:
        sheet = attendance_service.get_attendance_by_date(
            selected_date
        )

        if sheet is None:
            sheet = pd.DataFrame()

        sheet = sheet.copy()

    except Exception as error:
        st.error(f"Unable to load attendance register: {error}")
        sheet = pd.DataFrame()

    if sheet.empty:

        st.warning(
            "No students found. Please add students before marking attendance."
        )

    else:

        # Default unmarked students to Present

        if "status" not in sheet.columns:
            sheet["status"] = "Not marked"

        sheet["status"] = sheet["status"].fillna("Not marked")

        sheet["status"] = sheet["status"].replace(
            "Not marked",
            "Present",
        )

        st.caption(
            f"Date: {selected_date} | Total Students: {len(sheet)}"
        )

        # Editable attendance table

        edited = st.data_editor(
            sheet,
            hide_index=True,
            use_container_width=True,
            disabled=[
                column
                for column in ["roll_no", "name"]
                if column in sheet.columns
            ],
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "Attendance Status",
                    options=config.ATTENDANCE_STATUSES,
                    required=True,
                )
            },
            key=f"attendance_editor_{selected_date}",
            height=450,
        )

        # Attendance preview

        if "status" in edited.columns:

            preview = (
                edited["status"]
                .astype(str)
                .str.strip()
                .str.lower()
                .value_counts()
            )

            st.divider()

            st.markdown("#### Attendance Preview")

            c1, c2, c3, c4 = st.columns(4)

            with c1:
                metric_card(
                    "Present",
                    int(preview.get("present", 0)),
                )

            with c2:
                metric_card(
                    "Absent",
                    int(preview.get("absent", 0)),
                )

            with c3:
                metric_card(
                    "Late",
                    int(preview.get("late", 0)),
                )

            with c4:
                metric_card(
                    "Leave",
                    int(preview.get("leave", 0)),
                )

        st.divider()

        if st.button(
            "Save Attendance",
            type="primary",
            use_container_width=True,
        ):

            try:

                statuses = dict(
                    zip(
                        edited["roll_no"],
                        edited["status"],
                    )
                )

                attendance_service.mark_class_attendance(
                    statuses,
                    selected_date,
                )

                st.success(
                    f"Attendance successfully saved for {selected_date}."
                )

                st.rerun()

            except Exception as error:

                st.error(
                    f"Unable to save attendance: {error}"
                )


# =========================================================
# 3. ATTENDANCE REPORTS
# =========================================================

with tab_reports:

    st.markdown(
        '<div class="section-heading">Student Attendance Reports</div>',
        unsafe_allow_html=True,
    )

    try:
        report = attendance_service.get_attendance_summary()
        report = normalize_summary(report)

    except Exception as error:
        st.error(f"Unable to load reports: {error}")
        report = pd.DataFrame()

    if report.empty:

        st.info("No attendance records available for reporting.")

    else:

        # Search

        search = st.text_input(
            "Search student",
            placeholder="Enter student name or roll number...",
        )

        filtered = report.copy()

        if search:

            search_columns = [
                column
                for column in ["name", "roll_no"]
                if column in filtered.columns
            ]

            if search_columns:

                mask = pd.Series(
                    False,
                    index=filtered.index,
                )

                for column in search_columns:

                    mask |= (
                        filtered[column]
                        .astype(str)
                        .str.contains(
                            search,
                            case=False,
                            na=False,
                        )
                    )

                filtered = filtered[mask]

        # Attendance threshold

        threshold = st.slider(
            "Minimum attendance percentage",
            min_value=0,
            max_value=100,
            value=int(config.LOW_ATTENDANCE_LIMIT),
            step=5,
        )

        # Filter

        col1, col2 = st.columns(2)

        with col1:
            report_type = st.selectbox(
                "Report Type",
                [
                    "All Students",
                    "Good Attendance",
                    "Low Attendance",
                ],
            )

        with col2:
            sort_by = st.selectbox(
                "Sort By",
                [
                    "Attendance Percentage",
                    "Student Name",
                    "Total Attendance Days",
                ],
            )

        if report_type == "Good Attendance":
            filtered = filtered[
                filtered["attendance_%"] >= threshold
            ]

        elif report_type == "Low Attendance":
            filtered = filtered[
                (filtered["total_days"] > 0)
                & (filtered["attendance_%"] < threshold)
            ]

        if sort_by == "Attendance Percentage":
            filtered = filtered.sort_values(
                "attendance_%",
                ascending=False,
            )

        elif sort_by == "Student Name" and "name" in filtered.columns:
            filtered = filtered.sort_values(
                "name",
                ascending=True,
            )

        elif sort_by == "Total Attendance Days":
            filtered = filtered.sort_values(
                "total_days",
                ascending=False,
            )

        st.divider()

        st.markdown("#### Attendance Report")

        st.dataframe(
            filtered,
            hide_index=True,
            use_container_width=True,
            height=400,
            column_config={
                "attendance_%": st.column_config.ProgressColumn(
                    "Attendance %",
                    min_value=0,
                    max_value=100,
                    format="%.1f%%",
                ),
            },
        )

        st.caption(
            f"Showing {len(filtered)} of {len(report)} students."
        )

        # Export

        download_csv(
            filtered,
            "attendance_report.csv",
        )

        # Low attendance alert

        st.divider()

        st.markdown("#### Low Attendance Alert")

        low_attendance = report[
            (report["total_days"] > 0)
            & (report["attendance_%"] < config.LOW_ATTENDANCE_LIMIT)
        ]

        if low_attendance.empty:

            st.success(
                "All students with recorded attendance are meeting the attendance threshold."
            )

        else:

            st.warning(
                f"{len(low_attendance)} student(s) have attendance below "
                f"{config.LOW_ATTENDANCE_LIMIT}%."
            )

            display_columns = [
                column
                for column in [
                    "roll_no",
                    "name",
                    "total_days",
                    "attendance_%",
                ]
                if column in low_attendance.columns
            ]

            st.dataframe(
                low_attendance[display_columns],
                hide_index=True,
                use_container_width=True,
            )

            download_csv(
                low_attendance,
                "low_attendance_students.csv",
            )
