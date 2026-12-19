# streamlit_app.py — фінальний застосунок: фільтри для всіх сторінок + навігація
import streamlit as st

from app_data import init_filters, load_prices, reset_filters
from bread_data import COMMODITY_UA

st.set_page_config(page_title="Хліб по областях", page_icon=":material/bakery_dining:",
                   layout="wide")

init_filters()
prices = load_prices()

with st.sidebar:
    st.header("Фільтри")
    st.selectbox("Товар", list(COMMODITY_UA), format_func=COMMODITY_UA.get, key="commodity")
    st.multiselect("Області", sorted(prices["oblast"].unique()), placeholder="усі області",
                   key="oblasts")
    st.slider("Період", 2019, 2026, key="years")
    st.button("Скинути фільтри", icon=":material/restart_alt:", on_click=reset_filters,
              width="stretch")
    st.caption("Дані: WFP, регіональні ринки, 01.2019–08.2026. Рік 2026 — неповний.")

page = st.navigation(
    [
        st.Page("app_pages/regions.py", title="Куди везти", icon=":material/location_on:",
                help="Зміна ціни за областями за період: де товар подорожчав найбільше."),
        st.Page("app_pages/trend.py", title="Динаміка", icon=":material/show_chart:",
                help="Ціна по місяцях: сірі лінії — області, помаранчева — середня."),
        st.Page("app_pages/table.py", title="Таблиця", icon=":material/table_view:",
                help="Ціни за перший і останній рік періоду, зміна у % і CSV для звіту."),
    ],
    position="top",
)

st.title("Хліб по областях")
st.caption(f"{COMMODITY_UA[st.session_state['commodity']]}, "
           f"{st.session_state['years'][0]} → {st.session_state['years'][1]}")
page.run()
