import streamlit as st
from report import DATES, TIMES, PLACES, MODES, labels, view

st.set_page_config(page_title="Хлібний кошик · Bread Basket", page_icon="🍞")
language = st.radio("Мова / Language", ["UK", "EN"], horizontal=True)
text = labels(language)
st.caption(text["hint"])
st.title(text["title"])
left, middle, right = st.columns(3)
day = left.selectbox(text["date"], DATES, key="date")
cutoff = middle.selectbox(text["time"], TIMES, index=2, key="time")
place = right.selectbox(text["place"], PLACES, format_func=text.get, key="place")
mode = st.radio(text["mode"], MODES, format_func=text.get, horizontal=True, key="mode")

title, metrics, message = view(language, day, cutoff, place, mode)
st.subheader(title)
if metrics is None:
    st.warning(message)
else:
    for col, (label, value) in zip(st.columns([1, 2, 1.2]), metrics):
        col.metric(label, value, border=True)
    st.info(message)
