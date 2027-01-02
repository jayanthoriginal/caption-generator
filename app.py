"""ContentForge web app. Run with: streamlit run app.py"""

import json

import pandas as pd
import streamlit as st

import content_calendar as cal
import prompts
from guardrail import check_item, find_banned
from llm import generate


def make_ask(voice):
    system = prompts.with_voice(prompts.JSON_SYSTEM_PROMPT, voice)
    return lambda prompt: generate(system, prompt)


def show(items):
    """Put new items in the table and reset any old cell edits."""
    st.session_state["items"] = items
    st.session_state["version"] = st.session_state.get("version", 0) + 1


st.set_page_config(page_title="ContentForge", layout="wide")
st.title("ContentForge")
st.caption("Plan a week of social media posts. Review everything before publishing.")

voice = st.sidebar.text_area(
    "Brand voice (optional)", placeholder="Friendly, witty, talks to college students"
)
with st.form("plan"):
    topics_text = st.text_input("Topics (separate with commas)")
    day_count = st.number_input("Number of days", min_value=1, max_value=7, value=7)
    submitted = st.form_submit_button("Generate calendar", type="primary")

if submitted:
    topics = [topic.strip() for topic in topics_text.split(",") if topic.strip()]
    blocked = find_banned(f"{topics_text} {voice}")
    if not topics:
        st.warning("Enter at least one topic.")
    elif blocked:  # guardrail BEFORE generation: the model is never called
        st.error(f"Blocked by the guardrail: {', '.join(blocked)}")
    else:
        try:
            with st.spinner("Generating..."):
                days = cal.DAYS[:int(day_count)]
                show(cal.generate_calendar(make_ask(voice), topics, days))
        except Exception as error:
            st.error(f"Could not generate: {error}")

if "items" in st.session_state:
    edited = st.data_editor(
        pd.DataFrame(cal.to_rows(st.session_state["items"])),
        key=f"editor_{st.session_state['version']}",
        hide_index=True,
        disabled=["day"],
        column_config={
            "type": st.column_config.SelectboxColumn(options=list(cal.TYPES), required=True),
            "text": st.column_config.TextColumn(width="large"),
        },
    )
    items = cal.from_rows(edited.to_dict("records"))

    st.write("Regenerate one day:")
    for column, item in zip(st.columns(len(items)), items):
        if column.button(item["day"][:3], key=f"redo_{item['day']}"):
            try:
                if find_banned(voice):
                    raise ValueError("the brand voice is blocked by the guardrail")
                with st.spinner(f"Redoing {item['day']}..."):
                    show(cal.regenerate_day(make_ask(voice), items, item["day"]))
                st.rerun()
            except Exception as error:
                st.error(f"Could not regenerate: {error}")

    # Guardrail AFTER generation, and after manual edits
    problems = [f"{item['day']}: {', '.join(words)}"
                for item in items if (words := check_item(item))]
    try:
        cal.parse_and_validate(json.dumps(items))
    except cal.CalendarError as error:
        problems.append(str(error))

    if problems:
        st.error("Fix these before saving or exporting: " + "; ".join(problems))
    else:
        left, middle, right = st.columns(3)
        if left.button("Save to calendar.json"):
            cal.save_calendar(items)
            st.success("Saved.")
        middle.download_button(
            "Download CSV",
            pd.DataFrame(cal.to_rows(items)).to_csv(index=False).encode("utf-8-sig"),
            "calendar.csv", "text/csv",
        )
        right.download_button(
            "Download JSON",
            json.dumps(items, indent=2, ensure_ascii=False),
            "calendar.json", "application/json",
        )
elif cal.CALENDAR_FILE.exists():
    if st.button("Load saved calendar"):
        try:
            show(cal.load_calendar())
            st.rerun()
        except cal.CalendarError as error:
            st.error(f"Could not load: {error}")

with st.expander("Compare with and without brand voice"):
    sample = st.text_input("Sample topic", "staying focused while studying")
    if st.button("Compare"):
        if not voice.strip():
            st.warning("Enter a brand voice in the sidebar first.")
        elif find_banned(f"{sample} {voice}"):
            st.error("Blocked by the guardrail.")
        else:
            for column, (label, use) in zip(
                st.columns(2), [("Without voice", ""), ("With voice", voice)]
            ):
                try:
                    text = generate(
                        prompts.with_voice(prompts.SYSTEM_PROMPT, use),
                        prompts.caption(sample, "friendly"),
                    )
                    column.subheader(label)
                    column.write(text)
                    if find_banned(text):
                        column.error("Flagged by the guardrail.")
                except Exception as error:
                    column.error(str(error))
