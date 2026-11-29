from datetime import date

import streamlit as st

import attendance_service
import config
from database import create_tables

st.set_page_config(page_title="Attendance", page_icon="✅")
create_tables()
st.title("✅ Attendance")

tab_mark, tab_report = st.tabs(["✏️ Mark attendance", "📊 Report"])

# ---------- 1. Mark attendance ---------------------------------------------
with tab_mark:
    selected_date = st.date_input("Date", value=date.today()).isoformat()
    sheet = attendance_service.get_attendance_by_date(selected_date)

    if sheet.empty:
        st.info("No students yet. Add students first.")
    else:
        # Students not marked yet start as "Present" to save the teacher time
        sheet["status"] = sheet["status"].replace("Not marked", "Present")

        # data_editor = a table the teacher can edit, like Excel
        edited = st.data_editor(
            sheet,
            hide_index=True,
            disabled=["roll_no", "name"],  # only the status column can change
            column_config={
                "status": st.column_config.SelectboxColumn(
                    "Status", options=config.ATTENDANCE_STATUSES, required=True
                )
            },
            key=f"sheet_{selected_date}",
        )

        if st.button("Save attendance", type="primary"):
            statuses = dict(zip(edited["roll_no"], edited["status"]))
            attendance_service.mark_class_attendance(statuses, selected_date)
            st.success(f"Attendance saved for {selected_date}.")

# ---------- 2. Report -------------------------------------------------------
with tab_report:
    summary = attendance_service.get_attendance_summary()
    if summary.empty:
        st.info("No students yet.")
    else:
        st.dataframe(summary, hide_index=True)
        st.bar_chart(summary.set_index("name")["attendance_%"])

        low = summary[(summary["total_days"] > 0) & (summary["attendance_%"] < config.LOW_ATTENDANCE_LIMIT)]
        if not low.empty:
            st.warning(
                f"Below {config.LOW_ATTENDANCE_LIMIT}% attendance: " + ", ".join(low["name"])
            )
