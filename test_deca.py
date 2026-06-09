import pandas as pd
import streamlit as st
import json
import os
import plotly.graph_objects as go
import re

# 1. СПИСОК 11 ДИСЦИПЛИН И ИХ ТИПЫ (True — командная, False — одиночная)
DISCIPLINES = {
    "Футбол": True, "Волейбол": True, "Баскетбол": True, "Настольный теннис": False,
    "Плавание на время": False, "Задержка дыхания": False, "Dota 2": True, "CS 2": True,
    "Карты (Козел/Дурак/Покер)": False, "Канат": True, "Любая другая дисциплина": False
}

# 2. ИЗНАЧАЛЬНЫЙ СПИСОК ИГРОКОВ
INITIAL_PLAYERS = [
    "Сеня", "Смел", "Джаз", "Давид", "Миша", "Коля", "Заря",
    "Змей", "Михалев", "Батрок", "Тел", "Костян Сел", "Никита К",
    "Серега Хныч", "Юра Собина"
]

DB_FILE = "database.json"


# Функции сохранения и загрузки данных на жесткий диск
def load_data():
    if os.path.exists(DB_FILE):
        with open(DB_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "player_ratings" in data:
                return data["player_ratings"], data.get("history", [])

    default_ratings = {player: {d: 5000.0 for d in DISCIPLINES.keys()} for player in INITIAL_PLAYERS}
    return default_ratings, []


def save_data(ratings, history):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump({"player_ratings": ratings, "history": history}, f, ensure_ascii=False, indent=4)


# 3. ЭКСПОНЕНЦИАЛЬНАЯ ФОРМУЛА
def calculate_custom_rating(rating_a, rating_b, outcome):
    if outcome == "Ничья": return rating_a, rating_b
    r_winner, r_loser = (rating_a, rating_b) if outcome == "Команда А" else (rating_b, rating_a)
    delta_r = r_winner - r_loser
    points = round(250 * (4 ** (-delta_r / 6000)))
    return (rating_a + points, rating_b - points) if outcome == "Команда А" else (rating_a - points, rating_b + points)


# Загружаем актуальные данные
ratings, history = load_data()

st.set_page_config(page_title="Десятиборье MMR", layout="wide")
st.title("🏆 Система учета и рейтинга Десятиборья")

# Инициализация состояния отображения таблицы лидеров (по умолчанию топ-5 короткая)
if "view_state" not in st.session_state:
    st.session_state.view_state = "top_5"
# Проверяем, пришел ли клик по имени из ссылки в таблице
url_params = st.query_params
if "profile_click" in url_params:
    clicked_hero = url_params["profile_click"]
    # Сбрасываем параметр из URL, чтобы страница не зацикливалась
    st.query_params.clear()
    # Записываем игрока в сессию и переключаем вкладку
    st.session_state.selected_player_profile = clicked_hero
    st.session_state.current_tab = "👤 Профили и Админка"
    st.rerun()

# Создаем три верхние вкладки
tab_leaderboard, tab_matches, tab_profiles = st.tabs(["📊 Общая таблица", "📝 Внести матч", "👤 Профили и Админка"])

# --- ПОДГОТОВКА ДАННЫХ И СРЕДНЕГО РЕЙТИНГА ---
df_ratings = pd.DataFrame(ratings).T

discipline_cols = list(DISCIPLINES.keys())
count_disciplines = len(discipline_cols)

# Считаем строго по формуле: (Сумма рейтинга по всем дисциплинам) / (Количество дисциплин)
df_ratings["Средний MMR"] = df_ratings[discipline_cols].sum(axis=1) / count_disciplines
df_display = df_ratings.round().astype(int)

# Возвращаем имена игроков из индекса в колонку "Игрок"
df_display = df_display.reset_index().rename(columns={"index": "Игрок"})

# --- ВКЛАДКА 1: ОБЩАЯ ТАБЛИЦА ЛИДЕРОВ И СТАТИСТИКА МАТЧЕЙ ---
with tab_leaderboard:
    # Стили для таблицы: фиксированная ширина колонок, обрамление и левое выравнивание для 1 и 2 столбцов
    table_css = """
    <style>
    .custom-table {
        border-collapse: collapse;
        margin: 10px 0;
        font-family: sans-serif;
    }
    .custom-table th, .custom-table td {
        border: 1px solid #999999;
        padding: 8px 12px;
        word-wrap: break-word;
    }
    /* 1 КОЛОНКА (Позиция): ширина 120px, выравнивание по левому краю */
    .custom-table th:nth-child(1), .custom-table td:nth-child(1) {
        width: 120px;
        max-width: 120px;
        text-align: left;
        padding-left: 15px;
    }
    /* 2 КОЛОНКА (Игрок): ширина 250px, выравнивание по левому краю с таким же отступом */
    .custom-table th:nth-child(2), .custom-table td:nth-child(2) {
        width: 250px;
        max-width: 250px;
        text-align: left;
        padding-left: 15px;
    }
    /* 3 КОЛОНКА (Средний ММР): ширина 120px, строго по центру */
    .custom-table th:nth-child(3), .custom-table td:nth-child(3) {
        width: 120px;
        max-width: 120px;
        text-align: center;
    }
    .custom-table th {
        background-color: rgba(150, 150, 150, 0.1);
        font-weight: bold;
    }
    .custom-table a {
        text-decoration: none;
        font-weight: bold;
        color: #1E90FF;
    }
    </style>
    """
    st.markdown(table_css, unsafe_allow_html=True)

    # СОСТОЯНИЕ 1: ОТОБРАЖЕНИЕ ТОП-5 ИГРОКОВ
    if st.session_state.view_state == "top_5":
        st.subheader("⭐ ТОП-5 игроков")

        top_5_df = df_display.sort_values(by="Средний MMR", ascending=False).head(5)
        top_5_df = top_5_df[["Игрок", "Средний MMR"]]

        # Собираем HTML таблицу для ТОП-5
        html_code = "<table class='custom-table'>"
        html_code += "<tr><th>Позиция в рейтинге</th><th>Игрок</th><th>Средний ММР</th></tr>"

        for idx, row in enumerate(top_5_df.itertuples(), 1):
            if idx == 1:
                medal = "🥇"
            elif idx == 2:
                medal = "🥈"
            elif idx == 3:
                medal = "🥉"
            else:
                medal = ""

            html_code += f"<tr>"
            html_code += f"<td>{idx} место {medal}</td>"
            html_code += f"<td><a href='/?profile_click={row.Игрок}' target='_self'>{row.Игрок}</a></td>"
            html_code += f"<td>{row._2} MMR</td>"
            html_code += f"</tr>"

        html_code += "</table>"
        st.markdown(html_code, unsafe_allow_html=True)

        st.write("")
        st.button("Показать еще ➡️", on_click=lambda: st.session_state.update({"view_state": "full"}))

    # СОСТОЯНИЕ 2: ОТОБРАЖЕНИЕ РЕЙТИНГА ВСЕХ УЧАСТНИКОВ
    elif st.session_state.view_state == "full":
        st.subheader("📊 Рейтинг всех участников (по среднему рейтингу)")
        st.caption("💡 Нажмите на имя игрока, чтобы перейти в его профиль")

        full_sorted_df = df_display.sort_values(by="Средний MMR", ascending=False)
        full_sorted_df = full_sorted_df[["Игрок", "Средний MMR"]]

        # Собираем HTML таблицу для всех участников
        html_code = "<table class='custom-table'>"
        html_code += "<tr><th>Позиция в рейтинге</th><th>Игрок</th><th>Средний ММР</th></tr>"

        for idx, row in enumerate(full_sorted_df.itertuples(), 1):
            if idx == 1:
                medal = "🥇"
            elif idx == 2:
                medal = "🥈"
            elif idx == 3:
                medal = "🥉"
            else:
                medal = ""

            html_code += f"<tr>"
            html_code += f"<td>{idx} место {medal}</td>"
            html_code += f"<td><a href='/?profile_click={row.Игрок}' target='_self'>{row.Игрок}</a></td>"
            html_code += f"<td>{row._2} MMR</td>"
            html_code += f"</tr>"

        html_code += "</table>"
        st.markdown(html_code, unsafe_allow_html=True)

        st.write("")
        st.button("⬅️ Свернуть в ТОП-5", on_click=lambda: st.session_state.update({"view_state": "top_5"}))

        # --- БЛОК ИСТОРИИ И ФИЛЬТРОВ (Остается без изменений под таблицей) ---
        if history:
            st.divider()
            st.subheader("📜 Последние события")
            for log in reversed(history[-10:]):
                st.write(log)

            st.divider()
            st.subheader("🔍 Детальная статистика по дисциплинам")

            stat_discipline = st.selectbox(
                "Выберите дисциплину для просмотра сыгранных матчей и составов:",
                list(DISCIPLINES.keys()),
                key="stat_disp_select"
            )

            # Находим строки, где упоминается нужная дисциплина
            discipline_logs = [log for log in history if isinstance(log, str) and f"**{stat_discipline}**" in log]

            if discipline_logs:
                st.metric(label="Всего игр сыграно", value=len(discipline_logs))

                for i, log in enumerate(reversed(discipline_logs), 1):
                    outcome_match = re.search(r"->\s*(.*)$", log)
                    title_outcome = outcome_match.group(1) if outcome_match else "Матч завершен"

                    with st.expander(f"Матч №{i} — {title_outcome}"):
                        if DISCIPLINES[stat_discipline]:
                            teams = re.findall(r"\[([^\]]+)\]", log)
                            # ТОЧНОЕ ИСПРАВЛЕНИЕ: берем первый [0] и второй [1] элементы из списка найденных совпадений
                            if len(teams) >= 2:
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.success("🟢 Состав Команды А:")
                                    for player in teams[0].split(","):
                                        st.write(f"• {player.replace('\'', '').strip()}")
                                with col2:
                                    st.error("🔵 Состав Команды Б:")
                                    for player in teams[1].split(","):
                                        st.write(f"• {player.replace('\'', '').strip()}")
                            else:
                                st.info(log)
                        else:
                            players_match = re.search(r":\s*([^(\n]+)\s*\([^)]+\)\s*vs\s*([^(\n]+)", log)
                            if players_match:
                                col1, col2 = st.columns(2)
                                with col1:
                                    st.success("👤 Игрок А:")
                                    st.write(f"• {players_match.group(1).strip()}")
                                with col2:
                                    st.error("👤 Игрок Б:")
                                    st.write(f"• {players_match.group(2).strip()}")
                            else:
                                st.info(log)
            else:
                st.info(f"По дисциплине '{stat_discipline}' матчей пока не зарегистрировано.")


# --- ПУСТЫЕ ЗАГЛУШКИ ДЛЯ ОСТАЛЬНЫХ ВКЛАДОК (ЧТОБЫ ВАШ КОД РАБОТАЛ БЕЗ ОШИБОК) ---
with tab_matches:
    st.info("Здесь будет логика внесения матчей (используйте вашу прошлую реализацию формы).")

with tab_profiles:
    st.info("Здесь будет логика управления профилями игроков.")

# --- ВКЛАДКА 2: ВНЕСЕНИЕ МАТЧЕЙ ---
with tab_matches:
    st.subheader("Результаты свежих игр")
    discipline_selected = st.selectbox("Выберите дисциплину:", list(DISCIPLINES.keys()))
    is_team_sport = DISCIPLINES[discipline_selected]

    if is_team_sport:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🔴 Команда А")
            team_a_players = st.multiselect("Игроки Команды А:", list(ratings.keys()), key="m_team_a")
            if team_a_players:
                avg_mmr_a = sum(ratings[p][discipline_selected] for p in team_a_players) / len(team_a_players)
                st.write(f"Средний MMR Команды А: **{round(avg_mmr_a)}**")
        with col2:
            available_for_b = [p for p in ratings.keys() if p not in team_a_players]
            st.markdown("### 🔵 Команда Б")
            team_b_players = st.multiselect("Игроки Команды Б:", available_for_b, key="m_team_b")
            if team_b_players:
                avg_mmr_b = sum(ratings[p][discipline_selected] for p in team_b_players) / len(team_b_players)
                st.write(f"Средний MMR Команды Б: **{round(avg_mmr_b)}**")

        if team_a_players and team_b_players:
            outcome_selected = st.radio("Результат встречи:", ["Победила Команда А", "Победила Команда Б", "Ничья"],
                                        horizontal=True, key="res_t")
            if st.button("Обновить рейтинг команд", type="primary"):
                formula_outcome = "Команда А" if "Команда А" in outcome_selected else (
                    "Команда Б" if "Команда Б" in outcome_selected else "Ничья")
                new_avg_a, new_avg_b = calculate_custom_rating(avg_mmr_a, avg_mmr_b, formula_outcome)
                diff_a, diff_b = new_avg_a - avg_mmr_a, new_avg_b - avg_mmr_b

                for p in team_a_players: ratings[p][discipline_selected] += diff_a
                for p in team_b_players: ratings[p][discipline_selected] += diff_b


                history.append(
                    f"⚽️ **{discipline_selected}**: Команда А {team_a_players} ({diff_a:+.0f}) vs Команда Б {team_b_players} ({diff_b:+.0f}) -> {outcome_selected}")
                save_data(ratings, history)
                st.success("Рейтинги сохранены в базу!")
                st.rerun()
    else:
        col1, col2 = st.columns(2)
        with col1:
            player_a = st.selectbox("Игрок А:", list(ratings.keys()), key="p_a")
        with col2:
            player_b = st.selectbox("Игрок Б:", [p for p in ratings.keys() if p != player_a], key="p_b")

        mmr_a, mmr_b = ratings[player_a][discipline_selected], ratings[player_b][discipline_selected]
        outcome_selected = st.radio("Результат встречи:", [f"Побелдил {player_a}", f"Победил {player_b}", "Ничья"],
                                    horizontal=True, key="res_s")

        if st.button("Обновить рейтинг игроков", type="primary"):
            formula_outcome = "Команда А" if player_a in outcome_selected else (
                "Команда Б" if player_b in outcome_selected else "Ничья")
            new_mmr_a, new_mmr_b = calculate_custom_rating(mmr_a, mmr_b, formula_outcome)
            diff_a, diff_b = new_mmr_a - mmr_a, new_mmr_b - mmr_b

            ratings[player_a][discipline_selected], ratings[player_b][discipline_selected] = new_mmr_a, new_mmr_b
            history.append(
                f"♟ **{discipline_selected}**: {player_a} ({diff_a:+.0f}) vs {player_b} ({diff_b:+.0f}) -> {outcome_selected}")
            save_data(ratings, history)
            st.success("Рейтинги сохранены в базу!")
            st.rerun()

# ... (ваш предыдущий код до строки с multiselet)

# --- ВКЛАДКА 3: ПРОФИЛИ И АДМИНКА ---
with tab_profiles:
    st.subheader("👤 Карточка игрока и ручное управление")
    selected_user = st.selectbox("Выберите профиль игрока:", list(ratings.keys()))

    st.markdown(f"### Текущий профиль: **{selected_user}**")
    user_data = ratings[selected_user]

    col_profile_left, col_profile_right = st.columns([2, 3])

    with col_profile_left:
        st.markdown("#### 🎯 Все показатели MMR:")
        for disp, val in user_data.items():
            st.write(f"• **{disp}**: `{round(val)}` очков")

    with col_profile_right:
        st.markdown("#### 🎡 Круг силы игрока")

        default_selected_disp = ["Dota 2", "CS 2", "Футбол", "Баскетбол"]
        # Фильтруем, чтобы не было ошибок, если дисциплины нет в словаре
        default_selected_disp = [d for d in default_selected_disp if d in DISCIPLINES]

        selected_radar_disp = st.multiselect(
            "Выберите дисциплины для отображения на круге силы:",
            options=list(DISCIPLINES.keys()),
            default=default_selected_disp
        )

        if selected_radar_disp:
            # СНАЧАЛА создаем списки на основе выбора пользователя:
            categories = list(selected_radar_disp)
            values = [user_data[disp] for disp in categories]

            categories_closed = categories + [categories[0]]
            values_closed = values + [values[0]]

            fig = go.Figure()

            fig.add_trace(go.Scatterpolar(
                r=values_closed,
                theta=categories_closed,
                fill='toself',
                fillcolor='rgba(255, 40, 40, 0.4)',
                line=dict(color='rgba(255, 40, 40, 0.8)', width=2),
                hoverinfo='skip'
            ))

            # --- ТРЮК БЕЗ УСТАНОВКИ БИБЛИОТЕК ---
            # Мы внедряем JS-скрипт, который на лету меняет цвет текста в SVG-графике Plotly.
            # На темной теме он красит текст в белый, на светлой — в черный.
            st.components.v1.html(
                """
                <script>
                const updateLabels = () => {
                    const isDark = window.parent.document.body.getAttribute('data-theme') === 'dark' 
                                || window.parent.matchMedia('(prefers-color-scheme: dark)').matches;

                    window.parent.document.querySelectorAll('.js-plotly-plot .xtick text').forEach(el => {
                        el.style.fill = isDark ? '#ffffff' : '#000000';
                    });
                };
                // Запускаем проверку сразу и следим за изменениями на странице
                setTimeout(updateLabels, 300);
                new MutationObserver(updateLabels).observe(window.parent.document.body, {attributes: true});
                </script>
                """,
                height=0,  # Скрипт не занимает места на экране
            )

            fig.update_layout(
                polar=dict(
                    radialaxis=dict(
                        visible=True,
                        range=[0, 7500],
                        showticklabels=False,
                        ticks="",
                        gridcolor='rgba(150, 150, 150, 0.4)',
                        showline=False,
                    ),
                    angularaxis=dict(
                        gridcolor='rgba(150, 150, 150, 0.4)',
                        showline=False,
                        tickfont=dict(
                            size=14,
                            # Ставим начальный цвет, скрипт выше его мгновенно скорректирует
                            color='rgba(150,150,150,1)'
                        )
                    ),
                    bgcolor='rgba(0,0,0,0)'
                ),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=60, r=60, t=40, b=40),
                showlegend=False
            )

            st.plotly_chart(fig, use_container_width=True)
