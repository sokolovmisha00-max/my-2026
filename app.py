"""🎄 Мой 2026 год — новогодние итоги года в одном Streamlit-приложении.

Все данные вписаны прямо в код (словари и списки ниже).
Внешние изображения не используются — только CSS, эмодзи и Plotly.
"""
from __future__ import annotations

import copy
import html
import json
import random
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

APP_TITLE = "🎄 Мой 2026 год"
PLOTLY_CONFIG = {"displayModeBar": False, "responsive": True}

GOLD = "#f6c453"
GOLD_LIGHT = "#ffe08a"
RED = "#e5484d"
PIE_BG = "#151233"

# ---------------------------------------------------------------------------
# ДАННЫЕ ГОДА
# ---------------------------------------------------------------------------

HERO_SUBTITLE = (
    "Дорога и экзамены, статья и аудиокнига, настолки и ремонт, дни рождения и подарки — "
    "год получился насыщенным. Собрали главное, что в нём было. 🥂"
)
HERO_CHIPS = ["🚗 Вождение", "🎓 Аспирантура", "🎲 Настолки", "❤️ Личное", "🚀 Цели-2027"]

# 1. Вождение
DRIVING = {
    "total": 15,  # приблизительно
    "months": ["Июл", "Авг", "Сен", "Окт", "Ноя", "Дек"],
    "lessons": [2, 3, 3, 3, 2, 2],  # в сумме 15 занятий
    "exam_date": "29.12",
    "retake": "2027",
}

# 2. Учёба / аспирантура
STUDY_EVENTS = [
    {
        "date": "12.09",
        "icon": "🎤",
        "title": "Конференция · день 1",
        "text": "Первый день конференции.",
        "status": "Участие",
        "tone": "event",
        "tag_tone": "event",
    },
    {
        "date": "13.09",
        "icon": "🎤",
        "title": "Конференция · день 2",
        "text": "Второй день конференции.",
        "status": "Участие",
        "tone": "event",
        "tag_tone": "event",
    },
    {
        "date": "23.09",
        "icon": "🧑‍🏫",
        "title": "Встреча с научным руководителем",
        "text": "Обсудили планы и следующие шаги в работе.",
        "status": "Встреча",
        "tone": "event",
        "tag_tone": "event",
    },
    {
        "date": "02.12",
        "icon": "📄",
        "title": "Статья РИНЦ",
        "text": "Сдана — главный научный результат года.",
        "status": "Сдана",
        "tone": "gold",
        "tag_tone": "gold",
    },
    {
        "date": "праздники",
        "icon": "🎧",
        "title": "Аудиокнига",
        "text": "В работе: запись перенесена на новогодние праздники.",
        "status": "В работе",
        "tone": "red",
        "tag_tone": "red",
    },
]

# 3. Настолки
BOARDGAMES = {
    "spent": 38884,      # потрачено
    "value": 93754,      # текущая стоимость
    "saved": 54870,      # экономия
}
TOP_NEW_GAMES = [
    ("🥇", "Золотой век", "1 место"),
    ("🥈", "Кинфайр", "2 место"),
    ("🥉", "Unmatched: Тирекс", "3 место"),
]
# Количество игр по категориям коллекции (всего 41)
COLLECTION_CATEGORIES = [
    {"name": "Unmatched", "games": 9, "color": "#f6c453"},
    {"name": "Дуэльки", "games": 5, "color": "#e5484d"},
    {"name": "Пати", "games": 4, "color": "#ff9f43"},
    {"name": "Кооп", "games": 6, "color": "#a855f7"},
    {"name": "Абстракты", "games": 4, "color": "#ffe08a"},
    {"name": "Евро", "games": 2, "color": "#d946ef"},
    {"name": "Соло", "games": 3, "color": "#ff6b6b"},
    {"name": "Побиться", "games": 5, "color": "#7c5cfc"},
    {"name": "Допы", "games": 3, "color": "#f59e0b"},
]

# 4. Личное: (иконка, заголовок, готовое HTML-содержимое плитки)
PERSONAL_TILES = [
    (
        "🎂",
        "День рождения",
        '<div class="ny-row"><b>23.12</b><span>с друзьями 🥳</span></div>'
        '<div class="ny-row"><b>27.12</b><span>с родителями ❤️</span></div>',
    ),
    (
        "🎁",
        "Подарки",
        '<div class="ny-mini-chips">'
        + "".join(
            f'<span class="ny-mini-chip">{html.escape(name)}</span>'
            for name in ["Алёна", "Настя", "Вера", "Рамиль", "Тайный Санта", "родители"]
        )
        + "</div>",
    ),
    (
        "🛠️",
        "Ремонт",
        '<div class="ny-row"><span>Обои и полы</span><span class="ny-tag ny-tag--red">в процессе</span></div>'
        '<div class="ny-row"><span>Ванна</span><span class="ny-tag ny-tag--green">готова ✓</span></div>',
    ),
    (
        "🩺",
        "Здоровье",
        '<div class="ny-mini-chips">'
        '<span class="ny-mini-chip ny-mini-chip--gold">Анализы сданы ✓</span>'
        '<span class="ny-mini-chip">Витамин D</span>'
        '<span class="ny-mini-chip">Плечо</span>'
        "</div>",
    ),
]

# 5. Цели на 2027
GOALS = [
    {
        "icon": "🚗",
        "title": "Ездить с правами",
        "text": "Сдать пересдачу и уверенно сесть за руль — без лишнего волнения.",
    },
    {
        "icon": "😁",
        "title": "Брекеты",
        "text": "Поставить брекеты и идти к ровной улыбке шаг за шагом.",
    },
    {
        "icon": "🎧",
        "title": "Аудиокнига и статьи",
        "text": "Дописать аудиокнигу и продолжить научные статьи — не терять темп.",
    },
]

# 6. Достижения года: (эмодзи, заголовок, подпись)
ACHIEVEMENTS = [
    ("📝", "Статья РИНЦ", "отправил 02.12"),
    ("🎲", "Коллекция настолок", "38 884 ₽ → 93 754 ₽"),
    ("🎤", "Конференции", "12.09 и 13.09"),
    ("🤝", "Встреча с научным", "23.09 · научный руководитель"),
    ("🎉", "Организовал праздники", "15.11 · 23.12 · 24.12 · 25.12 · 27.12"),
    ("🎁", "Подарки важным людям", "все получили своё"),
    ("🎧", "Начал аудиокнигу", "запись уже в работе"),
    ("🎲", "Приложение для игр", "сделал к Новому году"),

    ("🎲", "Первый раз в D&D", "23.12 — ДнД-клуб, первое погружение"),
    ("💻", "Начал изучать OpenCode", "12.09 — создание сайтов и автоматизация"),
    ("👓", "Купил новые очки", "02.09 — обновление зрения"),
    ("🦌", "Кормил оленей", "21.09 — Городец, контакт с природой"),
    ("🎬", "Первый год без КВН", "2026 — год без КВН, но с новыми увлечениями"),
]

# 7. Случайные моменты года (note — необязательная пометка к моменту)
RANDOM_MOMENTS = [
    {"text": "Первый шаг в ежедневнике: «Бро, сможешь работать как ежедневник?»"},
    {"text": "Угадал карту из 54 — просто наугад"},
    {"text": "Пожал 90 кг (цель была 100)"},
    {"text": "Научился готовить гречку по вечерам"},
    {"text": "Сделал новогоднее приложение за вечер"},
    {"text": "Подарил Вере детектив и фонарик — она была рада"},
    {"text": "«Вечная зима» была куплена себе на НГ"},
    {"text": "Встретил рассвет на даче", "note": "возможно, было ✨"},
]

# 8. Статистика по дням: крупные задачи по месяцам (июль — декабрь)
TASKS_BY_MONTH = [("Июл", 10), ("Авг", 15), ("Сен", 20), ("Окт", 25), ("Ноя", 18), ("Дек", 30)]
TASKS_APPROX_YEAR = 200  # приблизительно, включая мелкие дела

# 9. Самые частые слова года: (слово, тон, размер)
POPULAR_WORDS = [
    {"text": "ВАК", "tone": "gold", "size": "xl"},
    {"text": "вождение", "tone": "plain", "size": "lg"},
    {"text": "настолки", "tone": "gold", "size": "xl"},
    {"text": "праздник", "tone": "red", "size": "lg"},
    {"text": "подарки", "tone": "plain", "size": "md"},
    {"text": "гречка", "tone": "plain", "size": "md"},
    {"text": "пианино", "tone": "violet", "size": "lg"},
    {"text": "аудиокнига", "tone": "violet", "size": "md"},
]

# 10. Люди, которые были рядом: имя, роль, эмодзи, тёплая фраза «от их лица»
PEOPLE = [
    {
        "name": "Рамиль",
        "role": "друг · спорт",
        "emoji": "🏋️",
        "text": "Всегда знал, когда надо подстраховать. И на жиме, и в жизни. 115 кг — это только начало.",
    },
    {
        "name": "Алёна",
        "role": "близкий человек",
        "emoji": "🧑‍🤝‍🧑",
        "text": "Ты всегда помнил про мелочи. Футболка, открытка, фонарик — это было очень приятно.",
    },
    {
        "name": "Настя",
        "role": "близкий человек",
        "emoji": "🧀",
        "text": "Спасибо за то, что был рядом. И за сыр — он был вкусный.",
    },
    {
        "name": "Вера",
        "role": "близкий человек",
        "emoji": "🔦",
        "text": "Детектив и фонарик — идеальный подарок. Ты умеешь удивить.",
    },
    {
        "name": "Тайный Санта",
        "role": "новогодний волшебник",
        "emoji": "🎅",
        "text": "Ты умеешь делать сюрпризы. Я оценил.",
    },
    {
        "name": "Папа",
        "role": "семья",
        "emoji": "👨‍👩‍👧",
        "text": "Спасибо, что помог с ремонтом. И что не забыл про хоккей.",
    },
    {
        "name": "Мама",
        "role": "семья",
        "emoji": "👩‍👦",
        "text": "Спасибо, что помнишь о нас. И что заботишься о себе.",
    },
    {
        "name": "Научный руководитель",
        "role": "наука",
        "emoji": "🎓",
        "text": "Ты хорошо движешься. Статья ВАК — это большой шаг. Продолжай в том же духе.",
    },
    {
        "name": "Коллега",
        "role": "работа",
        "emoji": "🥂",
        "text": "Спасибо за праздники и за то, что ты рядом.",
    },
    {
        "name": "Подруга",
        "role": "дружба",
        "emoji": "👭",
        "text": "Спасибо за прогулки и за то, что умеешь слушать.",
    },
]

# 11. Хроника года: месяц, номер, эмодзи и 2–4 события
# У события: date (необязательно), title, text, tone (необязательно: red / gold)
CHRONICLE = [
    {
        "month": "Июнь", "num": "06", "emoji": "🌿",
        "events": [
            {"title": "Начало пути", "text": "первые мысли о ежедневнике"},
            {"title": "Первые настолки", "text": "Unmatched — с него начинается коллекция"},
        ],
    },
    {
        "month": "Июль", "num": "07", "emoji": "🏖️",
        "events": [
            {"date": "13.07", "title": "Старт ежедневника", "text": "«Бро, сможешь работать как ежедневник?»"},
            {"date": "15.07", "title": "Личная статья сдана", "text": "первая личная статья — начало научного пути"},
            {"date": "18–19.07", "title": "Дни рождения Доминика и Паши", "text": "Доминик — 18.07, Паша — 19.07"},
            {"date": "26–27.07", "title": "Вождение №1 и №2", "text": "первые занятия за рулём · 27.07 — начало отпуска"},
        ],
    },
    {
        "month": "Август", "num": "08", "emoji": "🌊",
        "events": [
            {"date": "04.08", "title": "Вождение №4", "text": "продолжаем набирать часы за рулём"},
            {"date": "08.08", "title": "Субботник на озере и «Одиссея» с подругой", "text": "день у воды и в хорошей компании"},
            {"date": "13–14.08", "title": "Внутренний экзамен сдан", "text": "13.08 — экзамен сдан · 14.08 — появилась горячая вода"},
            {"date": "22.08 · 31.08", "title": "Праздник на даче и запись на вождение", "text": "лето, близкие и тёплый вечер · запись на вождение"},
        ],
    },
    {
        "month": "Сентябрь", "num": "09", "emoji": "🎤",
        "events": [
            {"date": "02.09", "title": "Вождение №5 и очки забраны", "text": "пятое занятие за рулём · очки наконец забраны"},
            {"date": "12–13.09", "title": "Две конференции", "text": "Совет молодёжи (12.09) и Новосибирск (13.09)"},
            {"date": "14.09", "title": "Внутренний экзамен по теории сдан", "text": "ещё одна ступенька позади"},
            {"date": "19.09 · 23.09", "title": "Теория ГИБДД и встреча с научным", "text": "теория ГИБДД (19.09) · встреча с научным руководителем (23.09)"},
        ],
    },
    {
        "month": "Октябрь", "num": "10", "emoji": "🍁",
        "events": [
            {"date": "03.10", "title": "Вождение №10", "text": "десяток занятий позади"},
            {"date": "каждый чт", "title": "Максидом", "text": "поездки каждый четверг — уже традиция"},
            {"title": "Начало подготовки к ГАИ", "text": "первые шаги перед главным экзаменом"},
        ],
    },
    {
        "month": "Ноябрь", "num": "11", "emoji": "🎓",
        "events": [
            {"date": "13.11", "title": "Защита работы на конференции", "text": "выступил и защитил исследование"},
            {"date": "14.11 · 23.11 · 28.11", "title": "Вождение №11–14", "text": "ещё четыре занятия перед экзаменом"},
            {"date": "15.11", "title": "Праздник", "text": "повод собраться и отметить вместе"},
            {"date": "06.09 · 30.09", "title": "Оплата «Кинфайра»", "text": "настолка из предзаказа — оплачено"},
        ],
    },
    {
        "month": "Декабрь", "num": "12", "emoji": "🎄", "wide": True,
        "events": [
            {"date": "23–27.12", "title": "Дни рождения и праздники", "text": "с друзьями (23.12) · на работе (24.12) · корпоратив (25.12) · с родителями (27.12)"},
            {"date": "29.12", "title": "Экзамен ГАИ", "text": "не сдан — пересдача в 2027, всё получится", "tone": "red"},
            {"title": "Подарки близким", "text": "Алёна, Настя, Вера, Рамиль, Тайный Санта, родители"},
            {"title": "Новогоднее приложение для игр", "text": "то, что ты сейчас читаешь 🎄"},
        ],
    },
]

# 12. Подарки и люди: имя, эмодзи, список подарков (эмодзи, название)
GIFTS = [
    {
        "name": "Алёна", "emoji": "🙋‍♀️",
        "items": [("👕", "футболка"), ("🥤", "протеин"), ("🔦", "фонарик"), ("💌", "открытка"), ("🧀", "протеиновый сыр")],
    },
    {
        "name": "Настя", "emoji": "👧",
        "items": [("👕", "футболка"), ("🥤", "протеин"), ("🔦", "фонарик"), ("💌", "открытка"), ("🧀", "протеиновый сыр")],
    },
    {
        "name": "Вера", "emoji": "👩",
        "items": [("📖", "«Исторический детектив»"), ("🔦", "фонарик"), ("💌", "открытка")],
    },
    {
        "name": "Рамиль", "emoji": "💪",
        "items": [("🥤", "протеин"), ("🔦", "фонарик"), ("💌", "открытка")],
    },
    {
        "name": "Тайный Санта", "emoji": "🎅",
        "items": [("💊", "L-карнитин"), ("💌", "открытка")],
    },
    {
        "name": "Родители", "emoji": "👨‍👩‍👧",
        "items": [("⌚", "часы Honor"), ("💌", "открытка")],
    },
    {
        "name": "Папа", "emoji": "🏒",
        "items": [("🏒", "хоккей"), ("💌", "открытка")],
    },
]

# 13. Учёба и работа: иконка, название, статус, тон бейджа, подробность
STUDY_WORK = [
    {"icon": "📝", "title": "Статья РИНЦ", "status": "сдана 02.12", "tone": "gold", "text": "главный научный итог года"},
    {"icon": "🎧", "title": "Аудиокнига", "status": "в работе", "tone": "violet", "text": "перенесена на праздники — вернёмся совсем скоро"},
    {"icon": "🎤", "title": "Конференции", "status": "12.09 · 13.09", "tone": "gold", "text": "Совет молодёжи (12.09) и Новосибирск (13.09)"},
    {"icon": "🤝", "title": "Встреча с научным", "status": "23.09", "tone": "gold", "text": "сверили планы и направление"},
    {"icon": "📚", "title": "Автореферат", "status": "начата структура", "tone": "violet", "text": "структура уже намечена — впереди большой текст"},
    {"icon": "🛡️", "title": "Защита работы на конференции", "status": "13.11", "tone": "gold", "text": "выступил и защитил исследование"},
    {"icon": "🛠️", "title": "Ремонт", "status": "в процессе", "tone": "violet", "text": "ванна готова · обои и полы в процессе"},
    {"icon": "🩺", "title": "Здоровье", "status": "анализы сданы", "tone": "mint", "text": "витамин D · плечо"},
]

# 14. Инсайты и цитаты года
QUOTES = [
    "Цена вещи — это её стоимость, делённая на время использования, минус цена продажи",
    "Чем больше ты понимаешь в теме, тем более открыт к ней",
    "В целом неплохо, это я уже для приличия ругаюсь",
    "Любимый артист — это тот, который в определённый момент жизни смог сильнее всего усилить твои эмоции",
]

# 15. Быт и ремонт: название, эмодзи, статус, тон (done — готово, process — в процессе)
HOME_ITEMS = [
    {"name": "Ванна", "emoji": "🛁", "status": "готова", "tone": "done"},
    {"name": "Обои", "emoji": "🖼️", "status": "в процессе", "tone": "process"},
    {"name": "Полы", "emoji": "🪵", "status": "в процессе", "tone": "process"},
    {"name": "Стиралка", "emoji": "🧺", "status": "установлена", "tone": "done"},
    {"name": "Кровать", "emoji": "🛏️", "status": "собрана", "tone": "done"},
    {"name": "Холодильник", "emoji": "🧊", "status": "забран", "tone": "done"},
]

# 16. Топ-5 побед года: медаль, тон, место, бейдж, заголовок, описание
TOP_WINS = [
    {"medal": "🥇", "tone": "first", "place": "1 место", "badge": "02.12",
     "title": "Статья РИНЦ отправлена", "text": "главный научный итог года — и большой шаг к защите"},
    {"medal": "🥈", "tone": "second", "place": "2 место", "badge": "экономия 54 870 ₽",
     "title": "Коллекция настолок выросла до 93 754 ₽", "text": "41 игра на полке — и всё это любимое хобби"},
    {"medal": "🥉", "tone": "third", "place": "3 место", "badge": "13.11",
     "title": "Защита работы на конференции", "text": "выступил и защитил исследование перед коллегами"},
    {"medal": "🏅", "tone": "honor", "place": "Победа 04", "badge": "5 праздников",
     "title": "Организовал 5 праздников", "text": "15.11 · 23.12 · 24.12 · 25.12 · 27.12 — пять поводов собрать близких"},
    {"medal": "🏅", "tone": "honor", "place": "Победа 05", "badge": "за вечер",
     "title": "Сделал новогоднее приложение для игр за вечер", "text": "то, что ты сейчас читаешь 🎄"},
]

# 17. Случайные факты обо мне (для кнопки «🎲 Другой факт»)
RANDOM_FACTS = [
    "Угадал карту из 54 — просто наугад",
    "Пожал 90 кг (цель была 100)",
    "Научился готовить гречку по вечерам",
    "Сделал новогоднее приложение за вечер",
    "Подарил Вере детектив и фонарик — она была рада",
    "«Вечная зима» была куплена себе на НГ",
    "Завёл ежедневник и не бросил (почти 6 месяцев)",
    "Прошёл 15 занятий по вождению",
    "Собрал коллекцию из 41 настолки",
]

# 18. Книги и фильмы года: эмодзи, тип, тон тега, название, заметка
MEDIA = [
    {"emoji": "📖", "type": "книга", "tone": "book", "title": "«Граф Монте-Кристо»", "note": "читал"},
    {"emoji": "🏴‍☠️", "type": "кино", "tone": "movie", "title": "«Пираты Карибского моря»", "note": "пересматривал"},
    {"emoji": "🎬", "type": "кино", "tone": "movie", "title": "«Одиссея»", "note": "кино, 08.08"},
    {"emoji": "🕷️", "type": "кино", "tone": "movie", "title": "«Человек-паук 4»", "note": "кино"},
    {"emoji": "🎲", "type": "история года", "tone": "story", "title": "«Вечная зима»", "note": "настолка, но стала историей года"},

    {"emoji": "🎵", "type": "песня", "tone": "music", "title": "Ваня Дмитриенко — «Ртуть»", "note": "песня года"},
    {"emoji": "🕷️", "type": "кино", "tone": "movie", "title": "«Человек-паук 4»", "note": "фильм года"},
    {"emoji": "📺", "type": "сериал", "tone": "series", "title": "Не смотрел", "note": "сериал года — пауза"},
    {"emoji": "🎲", "type": "настолка", "tone": "board", "title": "Unmatched", "note": "настольная игра года"},
    {"emoji": "🎮", "type": "игра", "tone": "game", "title": "Marvel Rivals", "note": "игра на ПК года"},
]

# 19. Спасибо тем, кто был рядом: эмодзи, имя, тёплые слова
THANKS = [
    {"emoji": "💪", "name": "Рамиль", "text": "за поддержку и 115 кг на жиме"},
    {"emoji": "💛", "name": "Алёна и Настя", "text": "за то, что были рядом"},
    {"emoji": "😊", "name": "Вера", "text": "за улыбку и детектив"},
    {"emoji": "🎅", "name": "Тайный Санта", "text": "за сюрприз"},
    {"emoji": "👨‍👩‍👧", "name": "Родители", "text": "за помощь и терпение"},
    {"emoji": "🎓", "name": "Научный руководитель", "text": "за веру в тебя"},
    {"emoji": "🤝", "name": "Коллеги", "text": "за праздники и поддержку"},
    {"emoji": "🌿", "name": "Подруга", "text": "за прогулки и разговоры"},
]

# Исходные значения редактируемых полей — снимок до применения user_edits.json.
# Нужен, чтобы «Сбросить к исходным» возвращало ровно то, что было в коде.
DEFAULT_TITLE = APP_TITLE
DEFAULT_METRICS = {
    "lessons": int(DRIVING["total"]),
    "spent": int(BOARDGAMES["spent"]),
    "value": int(BOARDGAMES["value"]),
    "saved": int(BOARDGAMES["saved"]),
}
DEFAULT_ACHIEVEMENTS = copy.deepcopy(ACHIEVEMENTS)
DEFAULT_QUOTES = list(QUOTES)
DEFAULT_FACTS = list(RANDOM_FACTS)
DEFAULT_PEOPLE = copy.deepcopy(PEOPLE)
DEFAULT_TOP_WINS = copy.deepcopy(TOP_WINS)
LESSON_FACT_INDEX = next(
    (i for i, fact in enumerate(DEFAULT_FACTS) if "занятий по вождению" in fact), None
)

# Снежинки: (left %, размер px, длительность с, задержка с, снос px, символ, золотая)
SNOWFLAKES = [
    (4, 16, 15, -2, 26, "❄", False),
    (11, 11, 19, -9, -22, "❄", True),
    (18, 20, 14, -6, 34, "❄", False),
    (26, 12, 21, -14, -18, "❄", False),
    (33, 17, 16, -4, 22, "✦", True),
    (41, 10, 23, -18, -28, "❄", False),
    (48, 15, 17, -11, 18, "❄", False),
    (55, 21, 15, -7, -24, "❄", False),
    (62, 12, 20, -16, 30, "✦", True),
    (69, 16, 14, -3, -16, "❄", False),
    (76, 11, 22, -12, 24, "❄", False),
    (83, 18, 16, -8, -20, "❄", False),
    (90, 13, 19, -15, 28, "❄", True),
    (96, 15, 17, -5, -26, "❄", False),
    (8, 9, 24, -20, 16, "❄", False),
    (58, 9, 25, -21, -14, "❄", True),
    (37, 13, 18, -10, 20, "❄", False),
    (86, 9, 26, -19, -18, "✦", True),
]


# ---------------------------------------------------------------------------
# ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ
# ---------------------------------------------------------------------------

def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def plural(n: int, one: str, few: str, many: str) -> str:
    n = abs(int(n))
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11:
        return one
    if 2 <= n10 <= 4 and not 12 <= n100 <= 14:
        return few
    return many


def money(amount: int) -> str:
    return f"{amount:,}".replace(",", " ") + " ₽"


def snow_layer() -> str:
    spans = []
    for left, size, duration, delay, drift, glyph, is_gold in SNOWFLAKES:
        cls = ' class="gold"' if is_gold else ""
        spans.append(
            f'<span{cls} style="left:{left}%;font-size:{size}px;'
            f"animation-duration:{duration}s;animation-delay:{delay}s;"
            f'--drift:{drift}px">{glyph}</span>'
        )
    return '<div class="ny-snow" aria-hidden="true">' + "".join(spans) + "</div>"


# ---------------------------------------------------------------------------
# РЕДАКТИРУЕМЫЕ ДАННЫЕ (data/user_edits.json)
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
EDITS_PATH = DATA_DIR / "user_edits.json"

EDITOR_PREFIX = "ed_"
EDITOR_REV_KEY = "editor_rev"
EDITOR_FLASH_KEY = "editor_flash"
EDITOR_SAVED_MESSAGE = "✅ Изменения сохранены"
EDITOR_RESET_MESSAGE = "🔄 Изменения сброшены к исходным"

METRIC_LIMITS = {
    "lessons": (0, 500),
    "spent": (0, 100_000_000),
    "value": (0, 100_000_000),
    "saved": (0, 100_000_000),
}


def clean_text(value: Any, fallback: str) -> str:
    """Непустая строка без краевых пробелов или запасное значение."""
    if isinstance(value, str):
        cleaned = value.strip()
        if cleaned:
            return cleaned
    return fallback


def clean_int(value: Any, fallback: int, low: int, high: int) -> int:
    """Целое число в допустимых границах или запасное значение."""
    if isinstance(value, bool):
        return fallback
    try:
        number = int(value)
    except (TypeError, ValueError):
        return fallback
    return max(low, min(high, number))


def as_overrides(value: Any) -> dict[str, Any]:
    """Правки хранятся словарём с индексами-строками; всё остальное игнорируем."""
    return value if isinstance(value, dict) else {}


def lesson_fact(total: int) -> str:
    word = plural(total, "занятие", "занятия", "занятий")
    return f"Прошёл {total} {word} по вождению"


def base_data(metrics: dict[str, int]) -> dict[str, Any]:
    """Значения по умолчанию с подставленными метриками — база для ручных правок."""
    spent, value, lessons = metrics["spent"], metrics["value"], metrics["lessons"]
    achievements = [{"title": title, "text": text} for _icon, title, text in DEFAULT_ACHIEVEMENTS]
    if len(achievements) > 1:
        achievements[1]["text"] = f"{money(spent)} → {money(value)}"
    facts = list(DEFAULT_FACTS)
    if LESSON_FACT_INDEX is not None:
        facts[LESSON_FACT_INDEX] = lesson_fact(lessons)
    return {
        "title": DEFAULT_TITLE,
        "metrics": dict(metrics),
        "achievements": achievements,
        "quotes": list(DEFAULT_QUOTES),
        "facts": facts,
        "people": [{"name": p["name"], "text": p["text"]} for p in DEFAULT_PEOPLE],
    }


def load_edits() -> dict[str, Any]:
    """Прочитать data/user_edits.json. Нет файла или он повреждён — правок нет."""
    try:
        with EDITS_PATH.open("r", encoding="utf-8") as fh:
            data = json.load(fh)
    except (OSError, ValueError):
        return {}
    return data if isinstance(data, dict) else {}


def save_edits(edits: dict[str, Any]) -> None:
    """Записать правки в data/user_edits.json; папка data создаётся при необходимости."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    tmp_path = EDITS_PATH.with_name(EDITS_PATH.name + ".tmp")
    with tmp_path.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(edits, fh, ensure_ascii=False, indent=2)
        fh.write("\n")
    tmp_path.replace(EDITS_PATH)


def apply_edits(edits: dict[str, Any] | None = None) -> dict[str, Any]:
    """Подменить глобальные данные года значениями из user_edits.json.

    Сначала берутся значения по умолчанию (с учётом метрик), затем поверх —
    только те тексты, которые пользователь действительно менял.
    """
    global APP_TITLE

    edits = edits if isinstance(edits, dict) else {}
    raw_metrics = as_overrides(edits.get("metrics"))
    metrics = {
        key: clean_int(raw_metrics.get(key), DEFAULT_METRICS[key], low, high)
        for key, (low, high) in METRIC_LIMITS.items()
    }
    base = base_data(metrics)

    title = clean_text(edits.get("title"), base["title"])

    ach_over = as_overrides(edits.get("achievements"))
    achievements = []
    for i, item in enumerate(base["achievements"]):
        override = as_overrides(ach_over.get(str(i)))
        achievements.append({
            "title": clean_text(override.get("title"), item["title"]),
            "text": clean_text(override.get("text"), item["text"]),
        })

    quote_over = as_overrides(edits.get("quotes"))
    quotes = [clean_text(quote_over.get(str(i)), quote) for i, quote in enumerate(base["quotes"])]

    fact_over = as_overrides(edits.get("facts"))
    facts = [clean_text(fact_over.get(str(i)), fact) for i, fact in enumerate(base["facts"])]

    people_over = as_overrides(edits.get("people"))
    people = []
    for i, person in enumerate(base["people"]):
        override = as_overrides(people_over.get(str(i)))
        people.append({
            "name": clean_text(override.get("name"), person["name"]),
            "text": clean_text(override.get("text"), person["text"]),
        })

    # Глобальные данные, которые читают разделы приложения при отрисовке.
    APP_TITLE = title
    DRIVING["total"] = metrics["lessons"]
    BOARDGAMES["spent"] = metrics["spent"]
    BOARDGAMES["value"] = metrics["value"]
    BOARDGAMES["saved"] = metrics["saved"]

    ACHIEVEMENTS[:] = [
        (DEFAULT_ACHIEVEMENTS[i][0], achievements[i]["title"], achievements[i]["text"])
        for i in range(len(DEFAULT_ACHIEVEMENTS))
    ]
    QUOTES[:] = quotes
    RANDOM_FACTS[:] = facts
    for i, person in enumerate(people):
        PEOPLE[i]["name"] = person["name"]
        PEOPLE[i]["text"] = person["text"]

    TOP_WINS[:] = copy.deepcopy(DEFAULT_TOP_WINS)
    if len(TOP_WINS) > 1:
        TOP_WINS[1]["title"] = f"Коллекция настолок выросла до {money(metrics['value'])} ₽"
        TOP_WINS[1]["badge"] = f"экономия {money(metrics['saved'])} ₽"

    return {
        "title": title,
        "metrics": metrics,
        "achievements": achievements,
        "quotes": quotes,
        "facts": facts,
        "people": people,
    }


def current_data() -> dict[str, Any]:
    """Текущие (эффективные) значения — то, что сейчас видят разделы."""
    return {
        "title": APP_TITLE,
        "metrics": {
            "lessons": int(DRIVING["total"]),
            "spent": int(BOARDGAMES["spent"]),
            "value": int(BOARDGAMES["value"]),
            "saved": int(BOARDGAMES["saved"]),
        },
        "achievements": [{"title": title, "text": text} for _icon, title, text in ACHIEVEMENTS],
        "quotes": list(QUOTES),
        "facts": list(RANDOM_FACTS),
        "people": [{"name": p["name"], "text": p["text"]} for p in PEOPLE],
    }


def old_text_overrides(old: dict[str, Any], field: str, keys: tuple[str, ...]) -> dict[str, dict[str, str]]:
    """Аккуратно перенести уже сохранённые текстовые правки из старого JSON."""
    result: dict[str, dict[str, str]] = {}
    for index, entry in as_overrides(old.get(field)).items():
        if not isinstance(entry, dict):
            continue
        cleaned = {
            key: entry[key].strip()
            for key in keys
            if isinstance(entry.get(key), str) and entry[key].strip()
        }
        if cleaned:
            result[str(index)] = cleaned
    return result


def editor_key(name: str) -> str:
    """Ключ виджета редактора для текущего поколения формы.

    После сохранения и сброса поколение увеличивается, поэтому все поля
    пересоздаются с актуальными значениями (а не остаются со старым вводом).
    """
    rev = int(st.session_state.get(EDITOR_REV_KEY, 0))
    return f"{EDITOR_PREFIX}{rev}_{name}"


def bump_editor_rev() -> None:
    st.session_state[EDITOR_REV_KEY] = int(st.session_state.get(EDITOR_REV_KEY, 0)) + 1


def build_edits(previous: dict[str, Any], old: dict[str, Any], rev: int = 0) -> dict[str, Any]:
    """Собрать JSON правок из полей формы.

    Метрики и заголовок сохраняются всегда. Тексты — только если поле отличается
    от текущего значения: неизменённые поля продолжают следовать за метриками
    (например, подпись «Коллекция настолок» и факт о занятиях).
    """
    state = st.session_state
    prefix = f"{EDITOR_PREFIX}{rev}_"

    metrics = {
        key: clean_int(
            state.get(f"{prefix}{key}"), previous["metrics"][key], low, high
        )
        for key, (low, high) in METRIC_LIMITS.items()
    }
    title = clean_text(state.get(f"{prefix}title"), previous["title"])

    ach_over = old_text_overrides(old, "achievements", ("title", "text"))
    for i, item in enumerate(previous["achievements"]):
        sub_title = clean_text(state.get(f"{prefix}ach_title_{i}"), item["title"])
        sub_text = clean_text(state.get(f"{prefix}ach_text_{i}"), item["text"])
        if sub_title != item["title"] or sub_text != item["text"]:
            ach_over[str(i)] = {"title": sub_title, "text": sub_text}

    def flat_text_overrides(field: str, name: str) -> dict[str, str]:
        overrides = {
            str(index): value.strip()
            for index, value in as_overrides(old.get(field)).items()
            if isinstance(value, str) and value.strip()
        }
        for i, value in enumerate(previous[field]):
            submitted = clean_text(state.get(f"{prefix}{name}_{i}"), value)
            if submitted != value:
                overrides[str(i)] = submitted
        return overrides

    quotes_over = flat_text_overrides("quotes", "quote")
    facts_over = flat_text_overrides("facts", "fact")

    people_over = old_text_overrides(old, "people", ("name", "text"))
    for i, person in enumerate(previous["people"]):
        sub_name = clean_text(state.get(f"{prefix}person_name_{i}"), person["name"])
        sub_text = clean_text(state.get(f"{prefix}person_text_{i}"), person["text"])
        if sub_name != person["name"] or sub_text != person["text"]:
            people_over[str(i)] = {"name": sub_name, "text": sub_text}

    return {
        "title": title,
        "metrics": metrics,
        "achievements": ach_over,
        "quotes": quotes_over,
        "facts": facts_over,
        "people": people_over,
    }


def clear_editor_state() -> None:
    """Убрать из session_state значения полей редактора (всех поколений)."""
    for key in [k for k in st.session_state.keys() if str(k).startswith(EDITOR_PREFIX)]:
        st.session_state.pop(key, None)


CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800;900&display=swap');

:root {
    --gold: #f6c453;
    --gold-2: #ffe08a;
    --red: #e5484d;
    --red-2: #ff9b9e;
    --violet: #a855f7;
    --text: #f7f3e8;
    --muted: #b9b3d0;
    --line: rgba(255, 255, 255, .08);
    --gold-line: rgba(246, 196, 83, .32);
}

html, body, .stApp, .stApp * {
    font-family: 'Montserrat', 'Segoe UI', system-ui, sans-serif !important;
}

header[data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
[data-testid="stStatusWidget"], #MainMenu, footer { display: none !important; }

.stApp {
    color: var(--text);
    background:
        radial-gradient(920px 520px at 12% -6%, rgba(246, 196, 83, .14), transparent 62%),
        radial-gradient(820px 540px at 92% 4%, rgba(229, 72, 77, .11), transparent 60%),
        radial-gradient(900px 600px at 50% 112%, rgba(168, 85, 247, .14), transparent 66%),
        linear-gradient(160deg, #0f0c29 0%, #302b63 52%, #24243e 100%);
    background-attachment: fixed;
}

.block-container {
    max-width: 1180px;
    padding-top: 1.5rem;
    padding-bottom: 2.6rem;
}

/* --- Снежинки --- */
.ny-snow { position: fixed; inset: 0; z-index: 4; overflow: hidden; pointer-events: none; }
.ny-snow span {
    position: absolute; top: -8vh; color: rgba(255, 255, 255, .78);
    text-shadow: 0 0 10px rgba(255, 255, 255, .38);
    animation-name: ny-fall; animation-timing-function: linear; animation-iteration-count: infinite;
    will-change: transform;
}
.ny-snow span.gold { color: var(--gold-2); text-shadow: 0 0 12px rgba(246, 196, 83, .65); }
@keyframes ny-fall {
    0% { transform: translate3d(0, -10vh, 0) rotate(0deg); opacity: 0; }
    8% { opacity: .9; }
    88% { opacity: .75; }
    100% { transform: translate3d(var(--drift, 24px), 112vh, 0) rotate(360deg); opacity: 0; }
}

/* --- Hero --- */
.ny-hero {
    position: relative; overflow: hidden; margin: 4px 0 8px; padding: 42px 28px 36px;
    text-align: center; border-radius: 30px;
    background:
        radial-gradient(560px 280px at 50% -20%, rgba(246, 196, 83, .26), transparent 66%),
        radial-gradient(420px 240px at 6% 112%, rgba(168, 85, 247, .26), transparent 70%),
        radial-gradient(420px 240px at 94% 112%, rgba(229, 72, 77, .20), transparent 70%),
        linear-gradient(160deg, rgba(36, 36, 62, .92), rgba(15, 12, 41, .94));
    border: 1px solid rgba(246, 196, 83, .42);
    box-shadow: 0 34px 80px -44px rgba(246, 196, 83, .55), 0 20px 60px -30px rgba(15, 12, 41, .9),
                inset 0 1px 0 rgba(255, 255, 255, .08);
}
.ny-hero::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px;
    background: linear-gradient(90deg, transparent, #e5484d 18%, #f6c453 50%, #e5484d 82%, transparent);
    opacity: .92;
}
.ny-hero::after {
    content: ""; position: absolute; inset: 10px; border-radius: 22px;
    border: 1px solid rgba(246, 196, 83, .14); pointer-events: none;
}
.ny-hero-flake {
    position: absolute; color: rgba(255, 255, 255, .10); line-height: 1;
    pointer-events: none; user-select: none;
}
.ny-hero-flake--1 { left: 2%; top: 2%; font-size: 110px; transform: rotate(-14deg); }
.ny-hero-flake--2 { right: 1%; bottom: -8%; font-size: 120px; transform: rotate(16deg); }
.ny-hero-flake--3 { left: 12%; bottom: 14%; font-size: 30px; color: rgba(246, 196, 83, .35); }
.ny-hero-tree {
    display: inline-block; font-size: 3.1rem; line-height: 1; margin-bottom: 10px;
    filter: drop-shadow(0 10px 26px rgba(246, 196, 83, .55));
    animation: ny-sway 4.5s ease-in-out infinite;
}
@keyframes ny-sway {
    0%, 100% { transform: rotate(-3deg); }
    50% { transform: rotate(3deg); }
}
.ny-kicker {
    display: inline-block; padding: 6px 15px; border-radius: 999px;
    background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .40);
    color: var(--gold-2); font-size: .68rem; font-weight: 700;
    letter-spacing: .18em; text-transform: uppercase;
}
.ny-title {
    margin: 14px 0 10px; font-size: clamp(2.3rem, 6vw, 4rem) !important; font-weight: 900;
    line-height: 1.05; letter-spacing: -.015em; color: #fff;
}
.ny-title span {
    background: linear-gradient(95deg, #ffe08a 0%, #f6c453 48%, #ffb347 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
    filter: drop-shadow(0 6px 22px rgba(246, 196, 83, .25));
}
.ny-sub { margin: 0 auto; max-width: 730px; color: #d6d0e8; font-size: 1rem; line-height: 1.65; }
.ny-chips { display: flex; flex-wrap: wrap; justify-content: center; gap: 9px; margin-top: 22px; }
.ny-chip {
    padding: 8px 15px; border-radius: 999px; font-size: .8rem; font-weight: 600; color: #f3eedf;
    background: rgba(255, 255, 255, .055); border: 1px solid rgba(246, 196, 83, .26);
    transition: transform .18s ease, border-color .18s ease, background .18s ease;
}
.ny-chip:hover { transform: translateY(-2px); border-color: rgba(246, 196, 83, .72); background: rgba(246, 196, 83, .12); }

/* --- Заголовки разделов --- */
.ny-sec { display: flex; align-items: center; gap: 14px; margin: 32px 0 14px; }
.ny-sec-num {
    flex: 0 0 auto; width: 48px; height: 48px; display: flex; align-items: center; justify-content: center;
    border-radius: 15px; font-weight: 900; font-size: .95rem; letter-spacing: .04em; color: #1c1200;
    background: linear-gradient(135deg, #ffe08a, #f6c453);
    box-shadow: 0 12px 26px -10px rgba(246, 196, 83, .7);
}
.ny-sec-title { font-size: 1.5rem; font-weight: 800; color: #fff; line-height: 1.2; }
.ny-sec-sub { margin-top: 3px; font-size: .86rem; color: var(--muted); line-height: 1.45; }
.ny-sec::after {
    content: ""; flex: 1; height: 1px; margin-left: 6px;
    background: linear-gradient(90deg, rgba(246, 196, 83, .5), transparent);
}

/* --- Карточки с золотой рамкой --- */
.ny-card, .ny-goal {
    position: relative; overflow: hidden; box-sizing: border-box;
    padding: 22px 22px 20px; border-radius: 22px;
    background:
        radial-gradient(300px 180px at 100% 0%, rgba(246, 196, 83, .10), transparent 70%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(20, 17, 48, .86) 60%, rgba(15, 12, 41, .92));
    border: 1px solid var(--gold-line);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
}
.ny-card::before, .ny-goal::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .78), transparent); opacity: .65;
}
.ny-card:hover, .ny-goal:hover {
    transform: translateY(-4px); border-color: rgba(246, 196, 83, .80);
    box-shadow: 0 28px 58px -30px rgba(246, 196, 83, .42), 0 22px 50px -36px rgba(0, 0, 0, .95),
                inset 0 1px 0 rgba(255, 255, 255, .09);
}

/* --- Карточки-метрики --- */
.ny-stat {
    position: relative; overflow: hidden; height: 100%; min-height: 158px;
    box-sizing: border-box; padding: 20px 22px 18px; border-radius: 22px;
    background:
        radial-gradient(240px 150px at 100% 100%, rgba(246, 196, 83, .13), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(20, 17, 48, .88));
    border: 1px solid var(--gold-line);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
}
.ny-stat:hover {
    transform: translateY(-4px); border-color: rgba(246, 196, 83, .80);
    box-shadow: 0 28px 58px -30px rgba(246, 196, 83, .42), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-stat-top { display: flex; align-items: center; gap: 10px; }
.ny-stat-icon {
    flex: 0 0 36px; width: 36px; height: 36px; display: inline-flex; align-items: center; justify-content: center;
    font-size: 18px; border-radius: 12px;
    background: rgba(246, 196, 83, .13); border: 1px solid rgba(246, 196, 83, .32);
}
.ny-stat-label {
    font-size: .68rem; font-weight: 700; letter-spacing: .13em; text-transform: uppercase;
    color: var(--muted); line-height: 1.35;
}
.ny-stat-value {
    margin-top: 14px; font-size: clamp(1.75rem, 3vw, 2.3rem); font-weight: 900;
    line-height: 1.05; color: #fff; letter-spacing: -.01em; overflow-wrap: anywhere;
}
.ny-stat-value--name {
    font-size: clamp(1.5rem, 2.5vw, 2rem);
    background: linear-gradient(95deg, #ffb0b2, #e5484d);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-stat-sub { margin-top: 8px; font-size: .82rem; color: var(--muted); line-height: 1.45; }
.ny-stat--gold {
    border-color: rgba(246, 196, 83, .58);
    background:
        radial-gradient(260px 170px at 100% 0%, rgba(246, 196, 83, .32), transparent 70%),
        linear-gradient(160deg, rgba(246, 196, 83, .14), rgba(20, 17, 48, .9));
}
.ny-stat--gold .ny-stat-value {
    background: linear-gradient(95deg, #ffe08a, #f6c453);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-stat--gold .ny-stat-icon { background: rgba(246, 196, 83, .2); border-color: rgba(246, 196, 83, .5); }
.ny-stat--red {
    border-color: rgba(229, 72, 77, .52);
    background:
        radial-gradient(260px 170px at 100% 0%, rgba(229, 72, 77, .28), transparent 70%),
        linear-gradient(160deg, rgba(229, 72, 77, .12), rgba(20, 17, 48, .9));
}
.ny-stat--red .ny-stat-icon { background: rgba(229, 72, 77, .17); border-color: rgba(229, 72, 77, .42); }

/* --- Графики Plotly --- */
[data-testid="stPlotlyChart"] {
    overflow: hidden; padding: 6px 6px 2px; border-radius: 24px;
    border: 1px solid var(--gold-line);
    background:
        radial-gradient(340px 200px at 100% 0%, rgba(246, 196, 83, .10), transparent 70%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(20, 17, 48, .88));
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: border-color .22s ease, box-shadow .22s ease;
}
[data-testid="stPlotlyChart"]:hover {
    border-color: rgba(246, 196, 83, .78);
    box-shadow: 0 28px 58px -30px rgba(246, 196, 83, .42), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-note {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px 20px;
    margin: 10px 4px 0; font-size: .82rem; color: var(--muted); line-height: 1.5;
}
.ny-note b { color: var(--gold-2); font-weight: 700; }
.ny-dot {
    display: inline-block; width: 10px; height: 10px; margin-right: 7px;
    border-radius: 50%; vertical-align: middle;
}
.ny-dot--gold { background: var(--gold); box-shadow: 0 0 10px rgba(246, 196, 83, .75); }
.ny-dot--red { background: var(--red); box-shadow: 0 0 10px rgba(229, 72, 77, .75); }

/* --- Шапка карточки --- */
.ny-card-head {
    display: flex; flex-wrap: wrap; align-items: baseline; justify-content: space-between;
    gap: 6px 14px; margin-bottom: 14px;
}
.ny-card-title { display: flex; align-items: center; gap: 8px; font-size: 1.12rem; font-weight: 800; color: #fff; }
.ny-card-hint { font-size: .8rem; color: var(--muted); }

/* --- Таймлайн учёбы --- */
.ny-timeline { margin: 2px 0 0; }
.ny-tl-item {
    display: grid; grid-template-columns: 88px 40px minmax(0, 1fr); gap: 12px; align-items: start;
    padding: 13px 0;
}
.ny-tl-item + .ny-tl-item { border-top: 1px dashed rgba(255, 255, 255, .09); }
.ny-tl-date { padding-top: 9px; font-size: .95rem; font-weight: 800; letter-spacing: .02em; color: var(--gold); white-space: nowrap; }
.ny-tl-date--text { padding-top: 11px; font-size: .72rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; color: var(--red-2); }
.ny-tl-ico {
    width: 40px; height: 40px; margin-top: 2px; display: flex; align-items: center; justify-content: center;
    font-size: 19px; border-radius: 13px;
    background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .34);
}
.ny-tl-item--gold .ny-tl-ico {
    background: rgba(246, 196, 83, .16); border-color: rgba(246, 196, 83, .48);
    box-shadow: 0 8px 22px -10px rgba(246, 196, 83, .65);
}
.ny-tl-item--red .ny-tl-ico { background: rgba(229, 72, 77, .15); border-color: rgba(229, 72, 77, .40); }
.ny-tl-body { min-width: 0; }
.ny-tl-title {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    font-size: 1rem; font-weight: 700; line-height: 1.35; color: #fff;
}
.ny-tl-text { margin-top: 3px; font-size: .86rem; color: var(--muted); line-height: 1.5; }

/* --- Теги --- */
.ny-tag {
    display: inline-block; padding: 3px 10px; border-radius: 999px;
    font-size: .66rem; font-weight: 700; letter-spacing: .06em; text-transform: uppercase; white-space: nowrap;
}
.ny-tag--event { color: #dcc6ff; background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .38); }
.ny-tag--gold {
    color: #2a1c00; background: linear-gradient(135deg, #ffe08a, #f6c453);
    border: 1px solid rgba(246, 196, 83, .6);
}
.ny-tag--red { color: #ffb4b6; background: rgba(229, 72, 77, .14); border: 1px solid rgba(229, 72, 77, .42); }
.ny-tag--green { color: #b9f6ca; background: rgba(74, 222, 128, .12); border: 1px solid rgba(74, 222, 128, .38); }

/* --- Топ-3 новинок --- */
.ny-top3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.ny-top-item {
    padding: 16px 14px 14px; text-align: center; border-radius: 18px;
    background: rgba(255, 255, 255, .04); border: 1px solid rgba(255, 255, 255, .08);
    transition: transform .2s ease, border-color .2s ease, background .2s ease;
}
.ny-top-item:hover { transform: translateY(-3px); border-color: rgba(246, 196, 83, .65); background: rgba(246, 196, 83, .07); }
.ny-top-item--first {
    background: radial-gradient(200px 120px at 50% 0%, rgba(246, 196, 83, .22), transparent 72%), rgba(255, 255, 255, .04);
    border-color: rgba(246, 196, 83, .48);
}
.ny-top-medal { font-size: 1.9rem; line-height: 1; }
.ny-top-name { margin-top: 8px; font-size: 1.05rem; font-weight: 800; color: #fff; line-height: 1.3; }
.ny-top-meta { margin-top: 4px; font-size: .72rem; font-weight: 600; letter-spacing: .08em; text-transform: uppercase; color: var(--muted); }

/* --- Личное: сетка плиток --- */
.ny-grid-4 { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.ny-tile {
    height: 100%; box-sizing: border-box; padding: 18px 17px 16px; border-radius: 18px;
    background: rgba(255, 255, 255, .04); border: 1px solid rgba(255, 255, 255, .08);
    transition: transform .2s ease, border-color .2s ease, background .2s ease;
}
.ny-tile:hover { transform: translateY(-3px); border-color: rgba(246, 196, 83, .62); background: rgba(246, 196, 83, .06); }
.ny-tile-ico {
    width: 42px; height: 42px; margin-bottom: 12px; display: flex; align-items: center; justify-content: center;
    font-size: 21px; border-radius: 13px;
    background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .30);
}
.ny-tile-title { margin-bottom: 10px; font-size: 1rem; font-weight: 800; color: #fff; }
.ny-row {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 8px;
    padding: 8px 0; border-top: 1px dashed rgba(255, 255, 255, .09);
    font-size: .86rem; line-height: 1.4; color: #e9e4d6;
}
.ny-row:first-child { padding-top: 0; border-top: none; }
.ny-row b { color: var(--gold-2); font-weight: 700; }
.ny-mini-chips { display: flex; flex-wrap: wrap; gap: 7px; }
.ny-mini-chip {
    padding: 5px 11px; border-radius: 999px; font-size: .8rem; color: #f1ecdf;
    background: rgba(255, 255, 255, .06); border: 1px solid rgba(246, 196, 83, .24);
}
.ny-mini-chip--gold { color: var(--gold-2); background: rgba(246, 196, 83, .13); border-color: rgba(246, 196, 83, .42); }

/* --- Цели на 2027 --- */
.ny-goal { display: flex; flex-direction: column; height: 100%; min-height: 246px; }
.ny-goal-top { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.ny-goal-num { font-size: .68rem; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; color: var(--gold); }
.ny-goal-emoji {
    width: 54px; height: 54px; margin-top: 14px; display: flex; align-items: center; justify-content: center;
    font-size: 28px; border-radius: 17px;
    background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .36);
    box-shadow: 0 10px 26px -12px rgba(246, 196, 83, .65);
}
.ny-goal-title { margin-top: 13px; font-size: 1.22rem; font-weight: 800; line-height: 1.25; color: #fff; }
.ny-goal-text { margin-top: 6px; font-size: .88rem; line-height: 1.55; color: var(--muted); }

/* --- Подвал --- */
.ny-footer {
    position: relative; overflow: hidden; margin-top: 12px; padding: 36px 22px 28px; text-align: center;
    border-radius: 28px;
    background:
        radial-gradient(520px 220px at 50% 0%, rgba(246, 196, 83, .22), transparent 70%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(15, 12, 41, .92));
    border: 1px solid rgba(246, 196, 83, .42);
    box-shadow: 0 30px 70px -40px rgba(246, 196, 83, .5), inset 0 1px 0 rgba(255, 255, 255, .06);
}
.ny-footer::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 3px;
    background: linear-gradient(90deg, transparent, #e5484d 18%, #f6c453 50%, #e5484d 82%, transparent);
    opacity: .9;
}
.ny-footer-star { margin-bottom: 10px; font-size: .8rem; letter-spacing: .55em; color: var(--gold); opacity: .75; }
.ny-footer-title { font-size: clamp(1.15rem, 2.7vw, 1.8rem); font-weight: 900; line-height: 1.35; }
.ny-footer-grad {
    background: linear-gradient(95deg, #ffe08a 0%, #f6c453 42%, #ff9b9e 78%, #ffe08a 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-footer-sub { margin-top: 12px; font-size: .8rem; letter-spacing: .04em; color: var(--muted); }

/* --- Кнопка --- */
.stButton > button {
    background: linear-gradient(135deg, #ffe08a, #f6c453) !important;
    color: #1c1200 !important; border: none !important; border-radius: 14px !important;
    font-weight: 800 !important; font-size: .9rem !important; padding: .62rem 1.25rem !important;
    box-shadow: 0 14px 30px -12px rgba(246, 196, 83, .85) !important;
    transition: transform .16s ease, filter .16s ease, box-shadow .16s ease !important;
}
.stButton > button:hover {
    transform: translateY(-2px); filter: brightness(1.06);
    box-shadow: 0 18px 36px -12px rgba(246, 196, 83, .95) !important; color: #1c1200 !important;
}
.stButton > button:focus-visible { outline: 2px solid #fff !important; outline-offset: 3px; }

/* --- 06. Достижения года --- */
.ny-ach-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.ny-ach {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%; min-height: 166px;
    padding: 20px 18px 17px; border-radius: 22px;
    background:
        radial-gradient(220px 140px at 100% 0%, rgba(246, 196, 83, .17), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(20, 17, 48, .88));
    border: 1px solid rgba(246, 196, 83, .44);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .62s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-ach::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .82), transparent); opacity: .7;
}
.ny-ach:hover {
    transform: translateY(-4px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 28px 58px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
@keyframes ny-rise {
    0% { opacity: 0; transform: translateY(16px) scale(.97); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}
.ny-ach-medal {
    width: 50px; height: 50px; display: flex; align-items: center; justify-content: center;
    font-size: 23px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .40), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .15), 0 12px 26px -10px rgba(246, 196, 83, .78);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-ach:hover .ny-ach-medal {
    transform: rotate(-7deg) scale(1.07);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .22), 0 14px 30px -10px rgba(246, 196, 83, .92);
}
.ny-ach-title { margin-top: 13px; font-size: 1rem; font-weight: 800; line-height: 1.3; color: #fff; }
.ny-ach-text { margin-top: 4px; font-size: .82rem; line-height: 1.45; color: var(--muted); }

/* --- 07. Случайные моменты года --- */
.ny-moment {
    position: relative; overflow: hidden; padding: 26px 28px 22px; border-radius: 24px;
    background:
        radial-gradient(360px 200px at 0% 100%, rgba(168, 85, 247, .22), transparent 68%),
        radial-gradient(300px 180px at 100% 0%, rgba(246, 196, 83, .14), transparent 70%),
        linear-gradient(160deg, rgba(48, 43, 99, .64), rgba(15, 12, 41, .94));
    border: 1px solid rgba(246, 196, 83, .46); border-left: 3px solid var(--gold);
    box-shadow: 0 24px 56px -36px rgba(246, 196, 83, .45), 0 22px 50px -34px rgba(0, 0, 0, .95),
                inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-fade .5s ease backwards;
}
.ny-moment:hover {
    transform: translateY(-3px); border-color: rgba(246, 196, 83, .82); border-left-color: var(--gold-2);
    box-shadow: 0 28px 58px -32px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
@keyframes ny-fade {
    0% { opacity: 0; transform: translateY(10px); }
    100% { opacity: 1; transform: translateY(0); }
}
.ny-moment-top { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; }
.ny-moment-tag {
    font-size: .68rem; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; color: var(--gold-2);
}
.ny-moment-count {
    padding: 4px 11px; border-radius: 999px; font-size: .72rem; font-weight: 700; white-space: nowrap;
    color: #dcc6ff; background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .38);
}
.ny-moment-quote {
    position: relative; margin: 16px 0 8px; padding-right: 26px;
    font-size: clamp(1.15rem, 2.5vw, 1.65rem); font-weight: 700; line-height: 1.5; color: #fff;
}
.ny-moment-quote::after {
    content: "”"; position: absolute; right: 0; top: -22px;
    font-size: 4.6rem; font-weight: 900; line-height: 1; color: rgba(246, 196, 83, .17); pointer-events: none;
}
.ny-moment-foot {
    display: flex; flex-wrap: wrap; align-items: center; gap: 8px; margin-top: 14px;
    font-size: .8rem; line-height: 1.5; color: var(--muted);
}

/* --- 08. Статистика по дням --- */
.ny-tasks-card { display: flex; flex-direction: column; min-height: 378px; }
.ny-tasks-kicker {
    margin-top: 16px; font-size: .68rem; font-weight: 700; letter-spacing: .16em;
    text-transform: uppercase; color: var(--gold);
}
.ny-tasks-value {
    margin-top: 8px; font-size: clamp(2.7rem, 5vw, 3.6rem); font-weight: 900; line-height: 1.05;
    background: linear-gradient(95deg, #ffe08a, #f6c453);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-tasks-label { margin-top: 6px; font-size: .95rem; font-weight: 600; line-height: 1.45; color: #e9e4d6; }
.ny-task-rows { margin-top: auto; padding-top: 16px; }
.ny-task-row {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 10px;
    padding: 10px 0; border-top: 1px dashed rgba(255, 255, 255, .09);
    font-size: .83rem; line-height: 1.4; color: var(--muted);
}
.ny-task-row b { font-size: .95rem; font-weight: 800; color: var(--gold-2); white-space: nowrap; }

/* --- 09. Самые частые слова года --- */
.ny-words {
    display: flex; flex-wrap: wrap; align-items: center; justify-content: center;
    gap: 12px; margin-top: 14px; padding: 6px 0 4px;
}
.ny-word {
    display: inline-block; padding: 9px 18px; border-radius: 999px; font-weight: 800; line-height: 1.2;
    color: #f1ecdf; background: rgba(255, 255, 255, .055); border: 1px solid rgba(246, 196, 83, .28);
    transition: transform .2s ease, border-color .2s ease, box-shadow .2s ease, filter .2s ease;
    animation: ny-pop .5s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-word--xl { font-size: 1.65rem; padding: 11px 24px; }
.ny-word--lg { font-size: 1.28rem; padding: 10px 20px; }
.ny-word--md { font-size: 1.02rem; }
.ny-word--gold {
    color: #1c1200; background: linear-gradient(135deg, #ffe08a, #f6c453);
    border-color: rgba(246, 196, 83, .78); box-shadow: 0 14px 32px -16px rgba(246, 196, 83, .85);
}
.ny-word--red { color: #ffb4b6; background: rgba(229, 72, 77, .14); border-color: rgba(229, 72, 77, .45); }
.ny-word--violet { color: #dcc6ff; background: rgba(168, 85, 247, .16); border-color: rgba(168, 85, 247, .42); }
.ny-word--plain:nth-child(odd) { transform: rotate(-1.6deg); }
.ny-word--plain:nth-child(even) { transform: rotate(1.4deg); }
.ny-words .ny-word:hover {
    transform: translateY(-3px) rotate(0deg) scale(1.05);
    border-color: rgba(246, 196, 83, .78); box-shadow: 0 14px 30px -14px rgba(246, 196, 83, .6);
}
@keyframes ny-pop {
    0% { opacity: 0; transform: translateY(12px) scale(.9); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
}

/* --- 10. Люди, которые были рядом --- */
.ny-people-spot-body { display: flex; align-items: center; gap: 18px; margin-top: 10px; }
.ny-people-spot-ava {
    flex: none; width: 64px; height: 64px; display: flex; align-items: center; justify-content: center;
    font-size: 30px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .40), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .15), 0 12px 26px -10px rgba(246, 196, 83, .78);
}
.ny-people-spot-quote { margin: 0 0 8px; padding-right: 36px; font-style: italic; font-weight: 700; }
.ny-people-spot-name { font-size: .86rem; font-weight: 700; line-height: 1.45; color: var(--gold-2); }
.ny-people-spot-name span { font-weight: 600; color: var(--muted); }

.ny-people-grid {
    display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 12px; margin-top: 14px;
}
.ny-person {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 18px 16px 17px; border-radius: 20px;
    background:
        radial-gradient(200px 130px at 100% 0%, rgba(246, 196, 83, .16), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-person::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-person:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-person-head { display: flex; align-items: center; gap: 10px; }
.ny-person-head > div:last-child { min-width: 0; }
.ny-person-ava {
    flex: none; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
    font-size: 21px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .38), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .14), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-person:hover .ny-person-ava {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-person-name { font-size: 1rem; font-weight: 800; line-height: 1.22; color: #fff; overflow-wrap: break-word; }
.ny-person-name--long { font-size: .8rem; line-height: 1.32; letter-spacing: -.015em; }
.ny-person-role {
    margin-top: 3px; font-size: .62rem; font-weight: 700; letter-spacing: .13em;
    text-transform: uppercase; color: var(--gold);
}
.ny-person-quote {
    margin-top: 12px; padding-top: 12px; border-top: 1px dashed rgba(246, 196, 83, .24);
    font-size: .865rem; font-style: italic; font-weight: 500; line-height: 1.55; color: #ece7db;
}

/* --- 11. Хроника года --- */
.ny-chron-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 14px; }
.ny-chron-card {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 20px 20px 17px; border-radius: 22px;
    background:
        radial-gradient(240px 150px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-chron-card::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-chron-card:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-chron-card--final {
    grid-column: 1 / -1; border-color: rgba(246, 196, 83, .56);
    background:
        radial-gradient(420px 200px at 100% 0%, rgba(246, 196, 83, .2), transparent 70%),
        radial-gradient(320px 200px at 0% 100%, rgba(229, 72, 77, .12), transparent 70%),
        linear-gradient(150deg, rgba(48, 43, 99, .66), rgba(15, 12, 41, .94));
}
.ny-chron-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.ny-chron-month { display: flex; align-items: center; gap: 11px; min-width: 0; }
.ny-chron-emoji {
    flex: none; width: 42px; height: 42px; display: flex; align-items: center; justify-content: center;
    font-size: 20px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .36), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .13), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-chron-card:hover .ny-chron-emoji {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-chron-month-name { font-size: 1.18rem; font-weight: 900; line-height: 1.1; letter-spacing: -.01em; color: #fff; }
.ny-chron-badge {
    flex: none; min-width: 34px; padding: 4px 9px; border-radius: 999px; text-align: center;
    font-size: .68rem; font-weight: 800; letter-spacing: .1em; color: var(--gold-2);
    background: rgba(246, 196, 83, .1); border: 1px solid rgba(246, 196, 83, .34);
}
.ny-chron-events {
    display: flex; flex-direction: column; gap: 13px;
    margin: 14px 0 12px; padding: 14px 0 0; border-top: 1px dashed rgba(246, 196, 83, .24);
}
.ny-chron-item { position: relative; padding-left: 19px; }
.ny-chron-item::before {
    content: ""; position: absolute; left: 4px; top: 14px; bottom: -13px; width: 1px;
    background: linear-gradient(180deg, rgba(246, 196, 83, .38), rgba(246, 196, 83, .08));
}
.ny-chron-item:last-child::before { display: none; }
.ny-chron-dot {
    position: absolute; left: 0; top: 6px; width: 9px; height: 9px; border-radius: 50%;
    background: var(--gold);
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .16), 0 0 12px rgba(246, 196, 83, .55);
}
.ny-chron-item-body { min-width: 0; }
.ny-chron-item-title { font-size: .9rem; font-weight: 800; line-height: 1.38; color: #fff; }
.ny-chron-date {
    display: inline-block; margin-right: 6px; font-size: .73rem; font-weight: 800;
    letter-spacing: .02em; color: var(--gold-2); white-space: nowrap;
}
.ny-chron-item-text { margin-top: 2px; font-size: .8rem; line-height: 1.48; color: var(--muted); }
.ny-chron-item--red .ny-chron-dot {
    background: var(--red); box-shadow: 0 0 0 3px rgba(229, 72, 77, .18), 0 0 12px rgba(229, 72, 77, .6);
}
.ny-chron-item--red .ny-chron-date { color: #ff9b9e; }
.ny-chron-extra {
    margin-top: auto; padding-top: 11px; border-top: 1px dashed rgba(255, 255, 255, .09);
    font-size: .74rem; line-height: 1.5; color: #a8a1c4;
}
.ny-chron-extra b { font-weight: 700; color: var(--gold-2); }
.ny-chron-events--row {
    display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 14px 24px;
}
.ny-chron-events--row .ny-chron-item::before { display: none; }

.ny-chron-finish {
    position: relative; overflow: hidden; margin-top: 16px; padding: 24px 24px 22px;
    border-radius: 24px; text-align: center;
    background:
        radial-gradient(360px 180px at 50% 0%, rgba(246, 196, 83, .2), transparent 70%),
        linear-gradient(150deg, rgba(48, 43, 99, .62), rgba(15, 12, 41, .94));
    border: 1px solid rgba(246, 196, 83, .46);
    box-shadow: 0 24px 56px -36px rgba(246, 196, 83, .45), 0 22px 50px -34px rgba(0, 0, 0, .95),
                inset 0 1px 0 rgba(255, 255, 255, .06);
    animation: ny-fade .5s ease backwards;
}
.ny-chron-finish::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .82), transparent); opacity: .75;
}
.ny-chron-finish-star { padding-left: .5em; font-size: .8rem; letter-spacing: .5em; color: var(--gold); opacity: .85; }
.ny-chron-finish-text {
    margin-top: 9px; font-size: clamp(1.25rem, 2.8vw, 1.8rem); font-weight: 900;
    line-height: 1.3; letter-spacing: -.01em;
    background: linear-gradient(95deg, #ffe08a 0%, #f6c453 44%, #ff9b9e 80%, #ffe08a 100%);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-chron-finish-sub { margin-top: 8px; font-size: .8rem; color: var(--muted); }

/* --- 12. Подарки и люди --- */
.ny-gifts-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.ny-gift-card, .ny-gift-summary {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 18px 16px 16px; border-radius: 20px;
    background:
        radial-gradient(200px 130px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-gift-card::before, .ny-gift-summary::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-gift-card:hover, .ny-gift-summary:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-gift-head { display: flex; align-items: center; gap: 10px; }
.ny-gift-ava {
    flex: none; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
    font-size: 21px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .38), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .14), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-gift-card:hover .ny-gift-ava {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-gift-name { font-size: 1rem; font-weight: 800; line-height: 1.22; color: #fff; overflow-wrap: break-word; }
.ny-gift-count {
    margin-top: 2px; font-size: .62rem; font-weight: 700; letter-spacing: .1em;
    text-transform: uppercase; color: var(--gold);
}
.ny-gift-chips {
    display: flex; flex-wrap: wrap; gap: 6px; margin-top: 13px; padding-top: 12px;
    border-top: 1px dashed rgba(246, 196, 83, .22);
}
.ny-gift-chip {
    display: inline-flex; align-items: center; gap: 5px; padding: 5px 9px; border-radius: 999px;
    font-size: .76rem; font-weight: 600; line-height: 1.3; color: #ece7db;
    background: rgba(255, 255, 255, .055); border: 1px solid rgba(246, 196, 83, .22);
}
.ny-gift-chip--card {
    color: #1c1200; font-weight: 700;
    background: linear-gradient(135deg, #ffe08a, #f6c453); border-color: rgba(246, 196, 83, .78);
}
.ny-gift-summary {
    border-color: rgba(246, 196, 83, .56);
    background:
        radial-gradient(240px 160px at 100% 0%, rgba(246, 196, 83, .24), transparent 72%),
        radial-gradient(220px 160px at 0% 100%, rgba(168, 85, 247, .18), transparent 72%),
        linear-gradient(150deg, rgba(48, 43, 99, .66), rgba(15, 12, 41, .94));
}
.ny-gift-summary-kicker { font-size: .64rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--gold); }
.ny-gift-summary-value {
    margin-top: 8px; font-size: 2.7rem; font-weight: 900; line-height: 1;
    background: linear-gradient(95deg, #ffe08a, #f6c453);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-gift-summary-label { margin-top: 5px; font-size: .9rem; font-weight: 800; line-height: 1.35; color: #f1ecdf; }
.ny-gift-summary-text {
    margin-top: auto; padding-top: 12px; border-top: 1px dashed rgba(255, 255, 255, .09);
    font-size: .76rem; line-height: 1.5; color: var(--muted);
}

/* --- 13. Учёба и работа --- */
.ny-status-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.ny-status-card {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; align-items: flex-start; gap: 13px; padding: 17px 18px 16px; border-radius: 20px;
    background:
        radial-gradient(220px 140px at 100% 0%, rgba(246, 196, 83, .13), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .38);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-status-card::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-status-card:hover {
    transform: translateY(-4px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 28px 58px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-status-icon {
    flex: none; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
    font-size: 20px; line-height: 1; border-radius: 14px;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .34), rgba(15, 12, 41, .88) 72%);
    border: 1.5px solid rgba(246, 196, 83, .75);
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .1), 0 10px 22px -12px rgba(246, 196, 83, .7);
    transition: transform .25s ease;
}
.ny-status-card:hover .ny-status-icon { transform: rotate(-6deg) scale(1.06); }
.ny-status-body { flex: 1; min-width: 0; }
.ny-status-title {
    display: flex; flex-wrap: wrap; align-items: center; gap: 5px 8px;
    font-size: .96rem; font-weight: 800; line-height: 1.3; color: #fff;
}
.ny-status-badge {
    display: inline-block; padding: 3px 9px; border-radius: 999px; white-space: nowrap;
    font-size: .66rem; font-weight: 800; letter-spacing: .03em; line-height: 1.35;
}
.ny-status-badge--gold { color: #ffe08a; background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .4); }
.ny-status-badge--violet { color: #dcc6ff; background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .42); }
.ny-status-badge--mint { color: #9be8cc; background: rgba(126, 224, 184, .12); border: 1px solid rgba(126, 224, 184, .36); }
.ny-status-text { margin-top: 5px; font-size: .81rem; line-height: 1.48; color: var(--muted); }

/* --- 14. Инсайты и цитаты --- */
.ny-quotes-grid { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 14px; }
.ny-quote-card {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 22px 32px 22px 25px; border-radius: 22px;
    background:
        radial-gradient(260px 160px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        radial-gradient(240px 170px at 0% 100%, rgba(168, 85, 247, .16), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .62), rgba(15, 12, 41, .94));
    border: 1px solid rgba(246, 196, 83, .44); border-left: 3px solid var(--gold);
    box-shadow: 0 24px 56px -36px rgba(246, 196, 83, .42), 0 22px 50px -34px rgba(0, 0, 0, .95),
                inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-quote-card::after {
    content: "”"; position: absolute; right: 14px; bottom: -22px; pointer-events: none;
    font-size: 5.6rem; font-weight: 900; line-height: 1; color: rgba(246, 196, 83, .09);
}
.ny-quote-card:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85); border-left-color: var(--gold-2);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-quote-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.ny-quote-num { font-size: .66rem; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; color: var(--gold); }
.ny-quote-symbol { font-size: 1.35rem; line-height: 1; color: rgba(246, 196, 83, .55); }
.ny-quote-text {
    position: relative; z-index: 1; margin-top: 13px;
    font-size: 1.04rem; font-style: italic; font-weight: 600; line-height: 1.6; color: #f3eee3;
}

/* --- 15. Быт и ремонт --- */
.ny-home-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.ny-home-card {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 18px 18px 17px; border-radius: 20px;
    background:
        radial-gradient(200px 130px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-home-card::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-home-card:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-home-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.ny-home-ava {
    flex: none; width: 44px; height: 44px; display: flex; align-items: center; justify-content: center;
    font-size: 21px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .38), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .14), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-home-card:hover .ny-home-ava {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-home-state {
    display: inline-flex; align-items: center; gap: 5px; padding: 4px 10px; border-radius: 999px;
    font-size: .68rem; font-weight: 800; letter-spacing: .02em; white-space: nowrap;
}
.ny-home-card--done .ny-home-state { color: #ffe08a; background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .4); }
.ny-home-card--process .ny-home-state { color: #dcc6ff; background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .42); }
.ny-home-state::before { font-weight: 900; }
.ny-home-card--done .ny-home-state::before { content: "✓"; }
.ny-home-card--process .ny-home-state::before { content: "…"; letter-spacing: -.05em; }
.ny-home-name { margin-top: 12px; font-size: 1.08rem; font-weight: 800; line-height: 1.2; color: #fff; }
.ny-home-bar { height: 5px; margin-top: 12px; border-radius: 999px; background: rgba(255, 255, 255, .07); overflow: hidden; }
.ny-home-bar span { display: block; height: 100%; border-radius: 999px; }
.ny-home-card--done .ny-home-bar span { width: 100%; background: linear-gradient(90deg, #f6c453, #ffe08a); box-shadow: 0 0 12px rgba(246, 196, 83, .5); }
.ny-home-card--process .ny-home-bar span { width: 58%; background: linear-gradient(90deg, #8b5cf6, #c084fc); box-shadow: 0 0 12px rgba(168, 85, 247, .45); }

/* --- 16. Топ-5 побед года --- */
.ny-wins-grid { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 12px; }
.ny-win-card, .ny-win-summary {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 19px 18px 17px; border-radius: 20px;
    background:
        radial-gradient(220px 140px at 100% 0%, rgba(246, 196, 83, .16), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-win-card::before, .ny-win-summary::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-win-card:hover, .ny-win-summary:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-win-card--first {
    border-color: rgba(246, 196, 83, .68);
    background:
        radial-gradient(260px 160px at 100% 0%, rgba(246, 196, 83, .26), transparent 72%),
        radial-gradient(220px 150px at 0% 100%, rgba(168, 85, 247, .14), transparent 72%),
        linear-gradient(150deg, rgba(48, 43, 99, .66), rgba(15, 12, 41, .94));
}
.ny-win-head { display: flex; align-items: center; justify-content: space-between; gap: 10px; }
.ny-win-medal {
    flex: none; width: 50px; height: 50px; display: flex; align-items: center; justify-content: center;
    font-size: 25px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .38), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .14), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-win-card:hover .ny-win-medal {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-win-card--second .ny-win-medal {
    border-color: #cfd6e6;
    background: radial-gradient(circle at 32% 26%, rgba(207, 214, 230, .36), rgba(15, 12, 41, .88) 72%);
    box-shadow: 0 0 0 3px rgba(207, 214, 230, .13), 0 10px 22px -10px rgba(207, 214, 230, .65);
}
.ny-win-card--third .ny-win-medal {
    border-color: #e6a06a;
    background: radial-gradient(circle at 32% 26%, rgba(230, 160, 106, .36), rgba(15, 12, 41, .88) 72%);
    box-shadow: 0 0 0 3px rgba(230, 160, 106, .14), 0 10px 22px -10px rgba(230, 160, 106, .65);
}
.ny-win-meta { min-width: 0; text-align: right; }
.ny-win-rank {
    font-size: .66rem; font-weight: 800; letter-spacing: .16em;
    text-transform: uppercase; color: var(--gold);
}
.ny-win-badge {
    display: inline-block; margin-top: 6px; padding: 3px 10px; border-radius: 999px;
    font-size: .68rem; font-weight: 800; letter-spacing: .02em; line-height: 1.4; color: #ffe08a;
    background: rgba(246, 196, 83, .1); border: 1px solid rgba(246, 196, 83, .36);
}
.ny-win-title { margin-top: 15px; font-size: 1.02rem; font-weight: 800; line-height: 1.34; color: #fff; overflow-wrap: break-word; }
.ny-win-text {
    margin-top: 11px; padding-top: 10px; border-top: 1px dashed rgba(246, 196, 83, .22);
    font-size: .81rem; line-height: 1.5; color: var(--muted);
}
.ny-win-summary {
    border-color: rgba(246, 196, 83, .56);
    background:
        radial-gradient(240px 160px at 100% 0%, rgba(246, 196, 83, .24), transparent 72%),
        radial-gradient(220px 160px at 0% 100%, rgba(168, 85, 247, .18), transparent 72%),
        linear-gradient(150deg, rgba(48, 43, 99, .66), rgba(15, 12, 41, .94));
}
.ny-win-summary-kicker {
    font-size: .64rem; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; color: var(--gold);
}
.ny-win-summary-value {
    margin-top: 8px; font-size: 2.9rem; font-weight: 900; line-height: 1;
    background: linear-gradient(95deg, #ffe08a, #f6c453);
    -webkit-background-clip: text; background-clip: text; color: transparent;
}
.ny-win-summary-label { margin-top: 5px; font-size: .92rem; font-weight: 800; line-height: 1.35; color: #f1ecdf; }
.ny-win-summary-text {
    margin-top: auto; padding-top: 12px; border-top: 1px dashed rgba(255, 255, 255, .09);
    font-size: .78rem; line-height: 1.5; color: var(--muted);
}

/* --- 17. Случайный факт обо мне --- */
.ny-fact {
    background:
        radial-gradient(360px 200px at 0% 100%, rgba(246, 196, 83, .14), transparent 68%),
        radial-gradient(300px 180px at 100% 0%, rgba(229, 72, 77, .12), transparent 70%),
        linear-gradient(160deg, rgba(48, 43, 99, .64), rgba(15, 12, 41, .94));
}
.ny-fact .ny-moment-count {
    color: #ffe08a; background: rgba(246, 196, 83, .12); border-color: rgba(246, 196, 83, .38);
}
.ny-fact-quote { font-style: italic; font-weight: 600; font-size: clamp(1.12rem, 2.4vw, 1.55rem); }

/* --- 18. Книги и фильмы года --- */
.ny-media-card {
    position: relative; overflow: hidden; box-sizing: border-box; padding: 10px 22px 12px; border-radius: 22px;
    background:
        radial-gradient(320px 180px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        radial-gradient(280px 180px at 0% 100%, rgba(168, 85, 247, .14), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .4);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-media-card::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-media-card:hover {
    border-color: rgba(246, 196, 83, .72);
    box-shadow: 0 30px 60px -32px rgba(246, 196, 83, .45), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-media-row {
    display: grid; grid-template-columns: 46px minmax(0, 1fr); align-items: center; gap: 14px;
    padding: 14px 4px; border-bottom: 1px dashed rgba(246, 196, 83, .18);
    transition: transform .22s ease;
}
.ny-media-row:last-child { border-bottom: none; }
.ny-media-row:hover { transform: translateX(5px); }
.ny-media-ico {
    flex: none; width: 46px; height: 46px; display: flex; align-items: center; justify-content: center;
    font-size: 21px; line-height: 1; border-radius: 14px;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .34), rgba(15, 12, 41, .88) 72%);
    border: 1.5px solid rgba(246, 196, 83, .68);
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .1), 0 10px 22px -12px rgba(246, 196, 83, .7);
    transition: transform .25s ease;
}
.ny-media-row:hover .ny-media-ico { transform: rotate(-6deg) scale(1.06); }
.ny-media-body { min-width: 0; }
.ny-media-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 6px 12px; }
.ny-media-title { font-size: 1rem; font-weight: 800; line-height: 1.3; color: #fff; overflow-wrap: break-word; }
.ny-media-tag {
    display: inline-block; padding: 3px 10px; border-radius: 999px; white-space: nowrap;
    font-size: .64rem; font-weight: 800; letter-spacing: .06em; text-transform: uppercase; line-height: 1.4;
}
.ny-media-tag--book { color: #ffe08a; background: rgba(246, 196, 83, .12); border: 1px solid rgba(246, 196, 83, .4); }
.ny-media-tag--movie { color: #dcc6ff; background: rgba(168, 85, 247, .16); border: 1px solid rgba(168, 85, 247, .42); }
.ny-media-tag--story { color: #9be8cc; background: rgba(126, 224, 184, .12); border: 1px solid rgba(126, 224, 184, .36); }
.ny-media-note { margin-top: 3px; font-size: .82rem; line-height: 1.48; color: var(--muted); }

/* --- 19. Спасибо тем, кто был рядом --- */
.ny-thanks-grid { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; }
.ny-thanks-card {
    position: relative; overflow: hidden; box-sizing: border-box; height: 100%;
    display: flex; flex-direction: column; padding: 17px 16px 15px; border-radius: 20px;
    background:
        radial-gradient(200px 130px at 100% 0%, rgba(246, 196, 83, .17), transparent 72%),
        radial-gradient(180px 120px at 0% 100%, rgba(229, 72, 77, .08), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .42);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
    transition: transform .22s ease, border-color .22s ease, box-shadow .22s ease;
    animation: ny-rise .6s cubic-bezier(.2, .8, .2, 1) backwards;
}
.ny-thanks-card::before {
    content: ""; position: absolute; left: 0; right: 0; top: 0; height: 2px;
    background: linear-gradient(90deg, transparent, rgba(246, 196, 83, .8), transparent); opacity: .7;
}
.ny-thanks-card:hover {
    transform: translateY(-5px); border-color: rgba(246, 196, 83, .85);
    box-shadow: 0 30px 60px -30px rgba(246, 196, 83, .5), 0 22px 50px -36px rgba(0, 0, 0, .95);
}
.ny-thanks-head { display: flex; align-items: center; gap: 10px; }
.ny-thanks-ava {
    flex: none; width: 42px; height: 42px; display: flex; align-items: center; justify-content: center;
    font-size: 20px; line-height: 1; border-radius: 50%;
    background: radial-gradient(circle at 32% 26%, rgba(246, 196, 83, .38), rgba(15, 12, 41, .88) 72%);
    border: 2px solid #f6c453;
    box-shadow: 0 0 0 3px rgba(246, 196, 83, .14), 0 10px 22px -10px rgba(246, 196, 83, .75);
    transition: transform .25s ease, box-shadow .25s ease;
}
.ny-thanks-card:hover .ny-thanks-ava {
    transform: rotate(-6deg) scale(1.08);
    box-shadow: 0 0 0 4px rgba(246, 196, 83, .2), 0 12px 26px -10px rgba(246, 196, 83, .9);
}
.ny-thanks-name { min-width: 0; font-size: .98rem; font-weight: 800; line-height: 1.24; color: #fff; overflow-wrap: break-word; }
.ny-thanks-name--long { font-size: .82rem; letter-spacing: -.01em; }
.ny-thanks-text {
    margin-top: 11px; padding-top: 11px; border-top: 1px dashed rgba(246, 196, 83, .24);
    font-size: .87rem; font-style: italic; font-weight: 500; line-height: 1.55; color: #f1e7cf;
}

/* --- ⚙️ Редактор данных --- */
[data-testid="stExpander"]:has([data-testid="stForm"]) {
    margin-top: 6px; padding: 0; border-radius: 22px; overflow: hidden;
    background:
        radial-gradient(320px 180px at 100% 0%, rgba(246, 196, 83, .15), transparent 72%),
        radial-gradient(260px 180px at 0% 100%, rgba(168, 85, 247, .13), transparent 72%),
        linear-gradient(160deg, rgba(48, 43, 99, .6), rgba(20, 17, 48, .9));
    border: 1px solid rgba(246, 196, 83, .42);
    box-shadow: 0 22px 50px -34px rgba(0, 0, 0, .95), inset 0 1px 0 rgba(255, 255, 255, .06);
}
[data-testid="stExpander"]:has([data-testid="stForm"]) > details { background: transparent; border: none; }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary {
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    padding: 15px 20px; background: transparent; color: var(--gold-2);
    font-size: 1.02rem; font-weight: 800; letter-spacing: .01em; cursor: pointer; list-style: none;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary::-webkit-details-marker { display: none; }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary > span { flex: 1 1 auto; min-width: 0; }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary [data-testid="stIconMaterial"] { display: none !important; }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary p { font-size: 1.02rem; font-weight: 800; }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary::after {
    content: "▾"; flex: none; font-size: 1rem; line-height: 1; color: var(--gold);
    transition: transform .2s ease;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) > details[open] > summary::after { transform: rotate(180deg); }
[data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary:hover { color: #fff; }
[data-testid="stExpander"]:has([data-testid="stForm"]) [data-testid="stExpanderDetails"] {
    padding: 0 20px 20px !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) [data-testid="stForm"] {
    border: none !important; padding: 0 !important; background: transparent !important;
}
.ny-editor-sub {
    margin: 10px 0 2px; font-size: .68rem; font-weight: 800; letter-spacing: .14em;
    text-transform: uppercase; color: var(--gold);
}
.ny-editor-item {
    margin-top: 8px; padding-top: 12px; border-top: 1px dashed rgba(246, 196, 83, .22);
    font-size: .86rem; font-weight: 800; color: #ffe08a;
}
.ny-editor-hint { margin: 6px 0 12px; font-size: .78rem; line-height: 1.5; color: var(--muted); }
.ny-editor-hint code { color: #ffe08a; font-size: .76rem; }
.ny-editor-flash {
    margin: 14px 0 2px; padding: 12px 16px; border-radius: 14px;
    font-size: .9rem; font-weight: 700; line-height: 1.4;
    border: 1px solid rgba(126, 224, 184, .45); color: #b8f5de;
    background: linear-gradient(135deg, rgba(126, 224, 184, .14), rgba(20, 17, 48, .6));
    box-shadow: 0 14px 34px -24px rgba(126, 224, 184, .6);
}
.ny-editor-flash--err {
    border-color: rgba(229, 72, 92, .5); color: #ffc2c3;
    background: linear-gradient(135deg, rgba(229, 72, 92, .16), rgba(20, 17, 48, .6));
}
[data-testid="stExpander"]:has([data-testid="stForm"]) [data-testid="stFormSubmitButton"] button {
    width: 100%; min-height: 44px; border-radius: 14px !important;
    font-size: .88rem !important; font-weight: 800 !important; padding: .62rem 1.1rem !important;
    transition: transform .16s ease, filter .16s ease, box-shadow .16s ease, background .16s ease !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) button[kind="primaryFormSubmit"] {
    background: linear-gradient(135deg, #ffe08a, #f6c453) !important;
    color: #1c1200 !important; border: none !important;
    box-shadow: 0 14px 30px -12px rgba(246, 196, 83, .85) !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) button[kind="primaryFormSubmit"]:hover {
    transform: translateY(-2px); filter: brightness(1.06); color: #1c1200 !important;
    box-shadow: 0 18px 36px -12px rgba(246, 196, 83, .95) !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) button[kind="secondaryFormSubmit"] {
    background: rgba(246, 196, 83, .08) !important; color: #ffe08a !important;
    border: 1px solid rgba(246, 196, 83, .45) !important;
    box-shadow: 0 14px 30px -18px rgba(0, 0, 0, .8) !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) button[kind="secondaryFormSubmit"]:hover {
    transform: translateY(-2px); background: rgba(246, 196, 83, .15) !important;
    border-color: rgba(246, 196, 83, .8) !important; color: #fff !important;
}
[data-testid="stExpander"]:has([data-testid="stForm"]) [data-testid="stFormSubmitButton"] button:focus-visible {
    outline: 2px solid #fff !important; outline-offset: 3px;
}

/* --- Адаптивность --- */
@media (max-width: 1150px) {
    .ny-people-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-chron-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-gifts-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-home-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-wins-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-thanks-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 900px) {
    .ny-grid-4 { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-ach-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
    .ny-tasks-card { min-height: 0; }
    .ny-chron-events--row { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 640px) {
    .ny-hero { padding: 30px 18px 28px; }
    .ny-hero-flake { display: none; }
    .ny-hero-tree { font-size: 2.6rem; }
    .ny-title { font-size: 2rem !important; }
    .ny-grid-4 { grid-template-columns: 1fr; }
    .ny-top3 { grid-template-columns: 1fr; }
    .ny-sec { gap: 11px; margin-top: 26px; }
    .ny-sec::after { display: none; }
    .ny-sec-num { width: 42px; height: 42px; border-radius: 13px; font-size: .85rem; }
    .ny-sec-title { font-size: 1.3rem; }
    .ny-tl-item { grid-template-columns: 62px 36px minmax(0, 1fr); gap: 9px; }
    .ny-tl-ico { width: 36px; height: 36px; font-size: 17px; border-radius: 12px; }
    .ny-tl-date { font-size: .86rem; }
    .ny-tl-date--text { font-size: .64rem; letter-spacing: .04em; }
    .ny-card, .ny-goal { padding: 18px 16px 16px; }
    .ny-ach-grid { grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
    .ny-ach { min-height: 0; padding: 16px 14px 14px; border-radius: 18px; }
    .ny-ach-medal { width: 44px; height: 44px; font-size: 20px; }
    .ny-ach-title { margin-top: 11px; font-size: .93rem; }
    .ny-ach-text { font-size: .78rem; }
    .ny-moment { padding: 20px 17px 18px; border-radius: 20px; }
    .ny-moment-quote { padding-right: 14px; }
    .ny-moment-quote::after { right: -4px; top: -12px; font-size: 3.4rem; }
    .ny-tasks-card { padding: 18px 16px 14px; }
    .ny-words { gap: 9px; }
    .ny-word--xl { font-size: 1.32rem; padding: 9px 18px; }
    .ny-word--lg { font-size: 1.06rem; padding: 8px 15px; }
    .ny-word--md { font-size: .9rem; padding: 7px 13px; }
    .ny-people-spot-body { align-items: flex-start; gap: 12px; }
    .ny-people-spot-ava { width: 48px; height: 48px; font-size: 23px; }
    .ny-people-spot-quote { padding-right: 18px; }
    .ny-people-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; margin-top: 12px; }
    .ny-person { padding: 14px 12px 13px; border-radius: 17px; }
    .ny-person-head { align-items: flex-start; gap: 8px; }
    .ny-person-ava { width: 36px; height: 36px; font-size: 18px; border-width: 1.5px; }
    .ny-person-name { font-size: .9rem; }
    .ny-person-name--long { font-size: .84rem; letter-spacing: -.015em; }
    .ny-person-role { margin-top: 2px; font-size: .55rem; letter-spacing: .08em; }
    .ny-person-quote { margin-top: 9px; padding-top: 9px; font-size: .79rem; line-height: 1.5; }
    .ny-chron-grid { grid-template-columns: 1fr; gap: 12px; }
    .ny-chron-card { padding: 17px 16px 15px; border-radius: 19px; }
    .ny-chron-emoji { width: 38px; height: 38px; font-size: 18px; }
    .ny-chron-month-name { font-size: 1.08rem; }
    .ny-chron-events { margin: 12px 0 11px; padding-top: 12px; }
    .ny-chron-events--row { grid-template-columns: 1fr; gap: 13px; }
    .ny-chron-events--row .ny-chron-item::before { display: block; }
    .ny-chron-finish { margin-top: 12px; padding: 21px 16px 19px; border-radius: 20px; }
    .ny-chron-finish-star { padding-left: .38em; letter-spacing: .38em; }
    .ny-gifts-grid, .ny-status-grid, .ny-quotes-grid, .ny-home-grid { grid-template-columns: 1fr; gap: 11px; }
    .ny-gift-card, .ny-gift-summary { padding: 16px 15px 15px; border-radius: 18px; }
    .ny-gift-summary-value { font-size: 2.3rem; }
    .ny-status-card { padding: 15px 14px 14px; border-radius: 18px; gap: 11px; }
    .ny-status-icon { width: 40px; height: 40px; font-size: 18px; border-radius: 12px; }
    .ny-status-title { font-size: .92rem; }
    .ny-quote-card { padding: 19px 22px 19px 19px; border-radius: 19px; }
    .ny-quote-text { font-size: .96rem; line-height: 1.58; }
    .ny-home-card { padding: 16px 15px 15px; border-radius: 18px; }
    .ny-home-ava { width: 40px; height: 40px; font-size: 19px; }
    .ny-home-name { font-size: 1.02rem; }
    .ny-wins-grid, .ny-thanks-grid { grid-template-columns: 1fr; gap: 11px; }
    .ny-win-card, .ny-win-summary { padding: 16px 15px 15px; border-radius: 18px; }
    .ny-win-medal { width: 46px; height: 46px; font-size: 23px; }
    .ny-win-title { font-size: .96rem; }
    .ny-win-summary-value { font-size: 2.4rem; }
    .ny-thanks-card { padding: 15px 14px 14px; border-radius: 18px; }
    .ny-thanks-ava { width: 38px; height: 38px; font-size: 18px; }
    .ny-thanks-text { font-size: .84rem; }
    .ny-media-card { padding: 4px 14px 6px; border-radius: 19px; }
    .ny-media-row { gap: 11px; padding: 12px 2px; }
    .ny-media-ico { width: 40px; height: 40px; font-size: 19px; border-radius: 12px; }
    .ny-media-title { font-size: .93rem; }
    .ny-media-note { font-size: .78rem; }
    [data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary { padding: 13px 15px; font-size: .95rem; }
    [data-testid="stExpander"]:has([data-testid="stForm"]) > details > summary p { font-size: .95rem; }
    [data-testid="stExpander"]:has([data-testid="stForm"]) [data-testid="stExpanderDetails"] { padding: 0 14px 16px !important; }
    .ny-editor-item { font-size: .82rem; }
}
@media (max-width: 370px) {
    .ny-people-grid { grid-template-columns: 1fr; }
    .ny-gift-chip { font-size: .72rem; padding: 4px 8px; }
}
@media (prefers-reduced-motion: reduce) {
    .ny-snow span, .ny-hero-tree, .ny-ach, .ny-moment, .ny-word, .ny-person,
    .ny-chron-card, .ny-chron-finish,
    .ny-gift-card, .ny-gift-summary, .ny-status-card, .ny-quote-card, .ny-home-card,
    .ny-win-card, .ny-win-summary, .ny-media-card, .ny-thanks-card { animation: none; }
    .ny-card, .ny-goal, .ny-stat, .ny-tile, .ny-top-item, .ny-chip,
    .ny-ach, .ny-ach-medal, .ny-moment, .ny-word, .ny-person, .ny-person-ava,
    .ny-chron-card, .ny-chron-emoji,
    .ny-gift-card, .ny-gift-summary, .ny-gift-ava, .ny-status-card, .ny-status-icon,
    .ny-quote-card, .ny-home-card, .ny-home-ava,
    .ny-win-card, .ny-win-summary, .ny-win-medal, .ny-media-card, .ny-media-row, .ny-media-ico,
    .ny-thanks-card, .ny-thanks-ava { transition: none; }
    .ny-card:hover, .ny-goal:hover, .ny-stat:hover, .ny-tile:hover, .ny-top-item:hover, .ny-chip:hover,
    .ny-ach:hover, .ny-ach:hover .ny-ach-medal, .ny-moment:hover, .ny-words .ny-word:hover,
    .ny-person:hover, .ny-person:hover .ny-person-ava,
    .ny-chron-card:hover, .ny-chron-card:hover .ny-chron-emoji,
    .ny-gift-card:hover, .ny-gift-card:hover .ny-gift-ava, .ny-gift-summary:hover,
    .ny-status-card:hover, .ny-status-card:hover .ny-status-icon,
    .ny-quote-card:hover, .ny-home-card:hover, .ny-home-card:hover .ny-home-ava,
    .ny-win-card:hover, .ny-win-card:hover .ny-win-medal, .ny-win-summary:hover,
    .ny-media-row:hover, .ny-media-row:hover .ny-media-ico,
    .ny-thanks-card:hover, .ny-thanks-card:hover .ny-thanks-ava { transform: none; }
}

.ny-gym-table { display: flex; flex-direction: column; margin-top: 8px; border-radius: 10px; overflow: hidden; border: 1px solid rgba(255,200,80,0.15); }
.ny-gym-tr { display: grid; grid-template-columns: 110px 1fr; gap: 12px; padding: 7px 12px; border-bottom: 1px dashed rgba(255,255,255,0.08); }
.ny-gym-tr:last-child { border-bottom: none; }
.ny-gym-tr--head { background: rgba(255,200,80,0.08); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.06em; }
.ny-gym-tr--head .ny-gym-td { color: rgba(255,209,102,0.75); font-weight: 600; }
.ny-gym-td { font-size: 0.92rem; }
.ny-gym-td--month { color: #ffd166; font-weight: 600; }
.ny-gym-td--val { color: rgba(255,255,255,0.86); }

.ny-gym-goals { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; margin-top: 12px; }
.ny-gym-goal { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,200,80,0.18); border-radius: 14px; padding: 14px 16px; }
.ny-gym-goal-head { display: flex; justify-content: space-between; align-items: baseline; margin-bottom: 8px; }
.ny-gym-goal-name { color: #ffd166; font-weight: 600; font-size: 0.95rem; }
.ny-gym-goal-val { color: rgba(255,255,255,0.8); font-size: 0.85rem; }
.ny-gym-goal-bar { height: 10px; background: rgba(255,255,255,0.08); border-radius: 6px; overflow: hidden; }
.ny-gym-goal-fill { height: 100%; border-radius: 6px; transition: width 0.6s ease; }
.ny-gym-goal-pct { margin-top: 6px; font-size: 0.8rem; color: rgba(255,255,255,0.6); text-align: right; }

.ny-gym-grid { display: flex; flex-direction: column; margin: 14px 0 6px; border: 1px solid rgba(255,200,80,0.15); border-radius: 12px; overflow-x: auto; }
.ny-gym-grid-row { display: grid; grid-template-columns: 150px repeat(6, minmax(110px, 1fr)); min-width: 820px; border-bottom: 1px dashed rgba(255,255,255,0.08); }
.ny-gym-grid-row:last-child { border-bottom: none; }
.ny-gym-grid-head { background: rgba(255,200,80,0.08); }
.ny-gym-grid-cell { padding: 9px 12px; font-size: 0.85rem; color: rgba(255,255,255,0.86); border-right: 1px dashed rgba(255,255,255,0.06); }
.ny-gym-grid-cell:last-child { border-right: none; }
.ny-gym-grid-head .ny-gym-grid-cell { color: #ffd166; font-weight: 700; text-transform: uppercase; font-size: 0.72rem; letter-spacing: 0.05em; }
.ny-gym-grid-cell--name { color: #ffd166; font-weight: 600; background: rgba(255,200,80,0.04); }

.ny-gym-grid--two .ny-gym-grid-row { grid-template-columns: 160px 1fr; min-width: 0; }
.ny-gym-grid--two .ny-gym-grid-cell { white-space: normal; word-break: break-word; }
.ny-gym-grid { overflow-x: auto; }
.ny-gym-grid-row { grid-template-columns: 140px repeat(6, minmax(95px, 1fr)); min-width: 740px; }

div[data-testid="stButton"] button {
    background: rgba(255, 200, 80, 0.12) !important;
    color: #ffd166 !important;
    border: 1px solid rgba(255, 200, 80, 0.35) !important;
    border-radius: 10px !important;
    font-size: 0.78rem !important;
    padding: 4px 8px !important;
    white-space: nowrap !important;
}
div[data-testid="stButton"] button:hover {
    background: rgba(255, 200, 80, 0.22) !important;
    border-color: rgba(255, 200, 80, 0.6) !important;
}

.ny-dates-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; margin-top: 12px; }
.ny-date-card { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,200,80,0.18); border-radius: 14px; padding: 12px 14px; display: flex; flex-direction: column; gap: 6px; transition: border-color 0.2s ease, transform 0.2s ease; }
.ny-date-card:hover { border-color: rgba(255,200,80,0.5); transform: translateY(-2px); }
.ny-date-ico { font-size: 1.3rem; line-height: 1; }
.ny-date-day { color: #ffd166; font-weight: 700; font-size: 0.95rem; letter-spacing: 0.02em; }
.ny-date-text { color: rgba(255,255,255,0.85); font-size: 0.85rem; line-height: 1.35; }

/* --- Раздел 21: До / После --- */
.ny-ba-grid { display: flex; flex-direction: column; gap: 14px; margin-top: 14px; }
.ny-ba-card { background: rgba(255,255,255,0.04); border: 1px solid rgba(255,200,80,0.18); border-radius: 16px; padding: 14px 16px; }
.ny-ba-title { color: #ffd166; font-weight: 700; font-size: 0.98rem; margin-bottom: 10px; }
.ny-ba-row { display: grid; grid-template-columns: 1fr 28px 1fr; gap: 10px; align-items: stretch; }
.ny-ba-before, .ny-ba-after { border-radius: 12px; padding: 10px 12px; display: flex; flex-direction: column; gap: 4px; }
.ny-ba-before { background: rgba(255,255,255,0.03); border: 1px dashed rgba(255,255,255,0.14); }
.ny-ba-after { background: rgba(255,200,80,0.08); border: 1px solid rgba(255,200,80,0.35); }
.ny-ba-tag { font-size: 0.68rem; text-transform: uppercase; letter-spacing: 0.08em; color: rgba(255,255,255,0.55); font-weight: 700; }
.ny-ba-tag--gold { color: #ffd166; }
.ny-ba-text { font-size: 0.88rem; line-height: 1.35; color: rgba(255,255,255,0.88); }
.ny-ba-arrow { display: flex; align-items: center; justify-content: center; color: #ffd166; font-size: 1.2rem; font-weight: 700; }
@media (max-width: 760px) {
  .ny-ba-row { grid-template-columns: 1fr; }
  .ny-ba-arrow { transform: rotate(90deg); padding: 2px 0; }
}
</style>
"""


# ---------------------------------------------------------------------------
# HTML-БЛОКИ
# ---------------------------------------------------------------------------

def hero_title_html() -> str:
    """Заголовок в шапке: без ведущей ёлки (она уже нарисована выше) и с золотым акцентом."""
    title = APP_TITLE.strip() or DEFAULT_TITLE
    if title.startswith("🎄"):
        title = title.lstrip("🎄").strip() or DEFAULT_TITLE
    for marker in ("2026", "2027"):
        pos = title.rfind(marker)
        if pos > 0:
            return f"{esc(title[:pos])}<span>{esc(title[pos:])}</span>"
    return esc(title)


def hero_html() -> str:
    chips = "".join(f'<span class="ny-chip">{esc(chip)}</span>' for chip in HERO_CHIPS)
    return (
        '<div class="ny-hero">'
        '<span class="ny-hero-flake ny-hero-flake--1">❄</span>'
        '<span class="ny-hero-flake ny-hero-flake--2">❄</span>'
        '<span class="ny-hero-flake ny-hero-flake--3">✦</span>'
        '<div class="ny-hero-tree">🎄</div>'
        '<div class="ny-kicker">✨ Итоги года · 2026</div>'
        f'<div class="ny-title" role="heading" aria-level="1">{hero_title_html()}</div>'
        f'<p class="ny-sub">{esc(HERO_SUBTITLE)}</p>'
        f'<div class="ny-chips">{chips}</div>'
        "</div>"
    )


def section_head(num: str, title: str, subtitle: str) -> str:
    return (
        '<div class="ny-sec">'
        f'<div class="ny-sec-num">{esc(num)}</div>'
        f'<div><div class="ny-sec-title">{title}</div>'
        f'<div class="ny-sec-sub">{esc(subtitle)}</div></div>'
        "</div>"
    )


def stat_card(icon: str, label: str, value: str, sub: str, tone: str = "", name_value: bool = False) -> str:
    cls = "ny-stat" + (f" ny-stat--{tone}" if tone else "")
    value_cls = "ny-stat-value" + (" ny-stat-value--name" if name_value else "")
    return (
        f'<div class="{cls}">'
        f'<div class="ny-stat-top"><span class="ny-stat-icon">{icon}</span>'
        f'<span class="ny-stat-label">{esc(label)}</span></div>'
        f'<div class="{value_cls}" title="{esc(value)}">{esc(value)}</div>'
        f'<div class="ny-stat-sub">{esc(sub)}</div>'
        "</div>"
    )


def study_card_html() -> str:
    rows = []
    for event in STUDY_EVENTS:
        date = event["date"]
        date_cls = "ny-tl-date" if date[:1].isdigit() else "ny-tl-date ny-tl-date--text"
        item_cls = "ny-tl-item" + (f" ny-tl-item--{event['tone']}" if event["tone"] in ("gold", "red") else "")
        rows.append(
            f'<div class="{item_cls}">'
            f'<div class="{date_cls}">{esc(date)}</div>'
            f'<div class="ny-tl-ico">{event["icon"]}</div>'
            f'<div class="ny-tl-body">'
            f'<div class="ny-tl-title">{esc(event["title"])} '
            f'<span class="ny-tag ny-tag--{event["tag_tone"]}">{esc(event["status"])}</span></div>'
            f'<div class="ny-tl-text">{esc(event["text"])}</div>'
            f"</div></div>"
        )
    return (
        '<div class="ny-card">'
        '<div class="ny-card-head">'
        '<div class="ny-card-title">🗓️ Хронология года</div>'
        '<div class="ny-card-hint">сентябрь → декабрь → праздники</div>'
        "</div>"
        '<div class="ny-timeline">' + "".join(rows) + "</div>"
        "</div>"
    )


def top3_card_html() -> str:
    items = []
    for pos, (medal, name, place) in enumerate(TOP_NEW_GAMES, start=1):
        cls = "ny-top-item ny-top-item--first" if pos == 1 else "ny-top-item"
        items.append(
            f'<div class="{cls}">'
            f'<div class="ny-top-medal">{medal}</div>'
            f'<div class="ny-top-name">{esc(name)}</div>'
            f'<div class="ny-top-meta">{esc(place)}</div>'
            f"</div>"
        )
    return (
        '<div class="ny-card">'
        '<div class="ny-card-head">'
        '<div class="ny-card-title">🏆 Топ-3 новинки года</div>'
        '<div class="ny-card-hint">что нового появилось на полке</div>'
        "</div>"
        '<div class="ny-top3">' + "".join(items) + "</div>"
        "</div>"
    )


def personal_card_html() -> str:
    tiles = []
    for icon, title, body in PERSONAL_TILES:
        tiles.append(
            '<div class="ny-tile">'
            f'<div class="ny-tile-ico">{icon}</div>'
            f'<div class="ny-tile-title">{esc(title)}</div>'
            f'<div class="ny-tile-body">{body}</div>'
            "</div>"
        )
    return (
        '<div class="ny-card">'
        '<div class="ny-card-head">'
        '<div class="ny-card-title">❤️ Тёплые моменты года</div>'
        '<div class="ny-card-hint">люди, дом и забота о себе</div>'
        "</div>"
        '<div class="ny-grid-4">' + "".join(tiles) + "</div>"
        "</div>"
    )


def goal_card_html(pos: int, goal: dict) -> str:
    return (
        '<div class="ny-goal">'
        f'<div class="ny-goal-top"><span class="ny-goal-num">Цель {pos:02d}</span>'
        '<span class="ny-tag ny-tag--gold">2027</span></div>'
        f'<div class="ny-goal-emoji">{goal["icon"]}</div>'
        f'<div class="ny-goal-title">{esc(goal["title"])}</div>'
        f'<div class="ny-goal-text">{esc(goal["text"])}</div>'
        "</div>"
    )


def achievements_html() -> str:
    cards = []
    for pos, (icon, title, text) in enumerate(ACHIEVEMENTS):
        cards.append(
            f'<div class="ny-ach" style="animation-delay:{pos * 0.06:.2f}s">'
            f'<div class="ny-ach-medal">{icon}</div>'
            f'<div class="ny-ach-title">{esc(title)}</div>'
            f'<div class="ny-ach-text">{esc(text)}</div>'
            "</div>"
        )
    return '<div class="ny-ach-grid">' + "".join(cards) + "</div>"


def moment_card_html(index: int) -> str:
    moment = RANDOM_MOMENTS[index]
    count = len(RANDOM_MOMENTS)
    note = ""
    if moment.get("note"):
        note = (
            '<div class="ny-moment-foot">'
            f'<span class="ny-tag ny-tag--gold">наверное</span>{esc(moment["note"])}'
            "</div>"
        )
    return (
        '<div class="ny-moment" data-moment="' + str(index) + '">'
        '<div class="ny-moment-top">'
        '<span class="ny-moment-tag">🎲 Случайный момент</span>'
        f'<span class="ny-moment-count">Момент {index + 1} из {count}</span>'
        "</div>"
        f'<div class="ny-moment-quote">«{esc(moment["text"])}»</div>'
        f"{note}"
        "</div>"
    )


def tasks_card_html() -> str:
    total_top = sum(value for _, value in TASKS_BY_MONTH)
    rows = "".join(
        f'<div class="ny-task-row"><span>{month} · {plural(value, "крупное дело", "крупных дела", "крупных дел")}</span>'
        f"<b>{value}</b></div>"
        for month, value in TASKS_BY_MONTH
    )
    return (
        '<div class="ny-card ny-tasks-card">'
        '<div class="ny-card-title">🗂️ Задачи по дням</div>'
        '<div class="ny-tasks-kicker">за год · приблизительно</div>'
        f'<div class="ny-tasks-value">~{TASKS_APPROX_YEAR}</div>'
        '<div class="ny-tasks-label">задач выполнено за год — от мелких дел до больших целей</div>'
        f'<div class="ny-task-rows"><div class="ny-task-row"><span>Крупных дел по месяцам</span><b>{total_top}</b></div>{rows}</div>'
        "</div>"
    )


def words_html() -> str:
    chips = []
    for pos, word in enumerate(POPULAR_WORDS):
        cls = f"ny-word ny-word--{word['size']} ny-word--{word['tone']}"
        chips.append(
            f'<span class="{cls}" style="animation-delay:{pos * 0.07:.2f}s">{esc(word["text"])}</span>'
        )
    return (
        '<div class="ny-card">'
        '<div class="ny-card-head">'
        '<div class="ny-card-title">🔥 Облако слов 2026</div>'
        '<div class="ny-card-hint">о чём был этот год — в нескольких словах</div>'
        "</div>"
        '<div class="ny-words">' + "".join(chips) + "</div>"
        "</div>"
    )


def person_spot_html(index: int) -> str:
    person = PEOPLE[index]
    return (
        f'<div class="ny-moment ny-people-spot" data-person="{index}">'
        '<div class="ny-moment-top">'
        '<span class="ny-moment-tag">🎲 Случайная фраза</span>'
        f'<span class="ny-moment-count">Фраза {index + 1} из {len(PEOPLE)}</span>'
        "</div>"
        '<div class="ny-people-spot-body">'
        f'<div class="ny-people-spot-ava">{person["emoji"]}</div>'
        "<div>"
        f'<div class="ny-moment-quote ny-people-spot-quote">«{esc(person["text"])}»</div>'
        f'<div class="ny-people-spot-name">{esc(person["name"])} '
        f'<span>· {esc(person["role"])} · говорит о тебе</span></div>'
        "</div></div></div>"
    )


def people_grid_html() -> str:
    cards = []
    for pos, person in enumerate(PEOPLE):
        name_cls = "ny-person-name ny-person-name--long" if len(person["name"]) > 14 else "ny-person-name"
        cards.append(
            f'<div class="ny-person" data-person-card="{pos}" style="animation-delay:{pos * 0.05:.2f}s">'
            '<div class="ny-person-head">'
            f'<div class="ny-person-ava">{person["emoji"]}</div>'
            "<div>"
            f'<div class="{name_cls}">{esc(person["name"])}</div>'
            f'<div class="ny-person-role">{esc(person["role"])}</div>'
            "</div></div>"
            f'<div class="ny-person-quote">«{esc(person["text"])}»</div>'
            "</div>"
        )
    return '<div class="ny-people-grid">' + "".join(cards) + "</div>"


def chronicle_card_html(pos: int, month: dict) -> str:
    wide = bool(month.get("wide"))
    events = []
    for event in month["events"]:
        tone = event.get("tone", "")
        item_cls = "ny-chron-item" + (f" ny-chron-item--{tone}" if tone else "")
        date = event.get("date")
        date_html = f'<span class="ny-chron-date">{esc(date)}</span>' if date else ""
        events.append(
            f'<div class="{item_cls}">'
            '<span class="ny-chron-dot"></span>'
            '<div class="ny-chron-item-body">'
            f'<div class="ny-chron-item-title">{date_html}{esc(event["title"])}</div>'
            f'<div class="ny-chron-item-text">{esc(event["text"])}</div>'
            "</div></div>"
        )
    extra = ""
    if month.get("extra"):
        extra = f'<div class="ny-chron-extra"><b>Ещё:</b> {esc(month["extra"])}</div>'
    card_cls = "ny-chron-card ny-chron-card--final" if wide else "ny-chron-card"
    events_cls = "ny-chron-events ny-chron-events--row" if wide else "ny-chron-events"
    return (
        f'<div class="{card_cls}" data-month="{month["num"]}" style="animation-delay:{pos * 0.06:.2f}s">'
        '<div class="ny-chron-head">'
        '<div class="ny-chron-month">'
        f'<span class="ny-chron-emoji">{month["emoji"]}</span>'
        f'<span class="ny-chron-month-name">{esc(month["month"])}</span>'
        "</div>"
        f'<span class="ny-chron-badge">{month["num"]}</span>'
        "</div>"
        f'<div class="{events_cls}">' + "".join(events) + "</div>"
        f"{extra}"
        "</div>"
    )


def chronicle_html() -> str:
    cards = "".join(chronicle_card_html(pos, month) for pos, month in enumerate(CHRONICLE))
    return f'<div class="ny-chron-grid">{cards}</div>'


def chronicle_finish_html() -> str:
    return (
        '<div class="ny-chron-finish">'
        '<div class="ny-chron-finish-star">✦ ✦ ✦</div>'
        '<div class="ny-chron-finish-text">Год был насыщенным — и это только начало!</div>'
        '<div class="ny-chron-finish-sub">🎄 2026 · впереди ещё столько всего</div>'
        "</div>"
    )


def gift_card_html(pos: int, gift: dict) -> str:
    chips = []
    for icon, label in gift["items"]:
        chip_cls = "ny-gift-chip ny-gift-chip--card" if label == "открытка" else "ny-gift-chip"
        chips.append(
            f'<span class="{chip_cls}"><span aria-hidden="true">{icon}</span>{esc(label)}</span>'
        )
    count = len(gift["items"])
    return (
        f'<div class="ny-gift-card" data-gift="{esc(gift["name"])}" style="animation-delay:{pos * 0.05:.2f}s">'
        '<div class="ny-gift-head">'
        f'<div class="ny-gift-ava">{gift["emoji"]}</div>'
        "<div>"
        f'<div class="ny-gift-name">{esc(gift["name"])}</div>'
        f'<div class="ny-gift-count">{count} {plural(count, "подарок", "подарка", "подарков")}</div>'
        "</div></div>"
        f'<div class="ny-gift-chips">{"".join(chips)}</div>'
        "</div>"
    )


def gift_summary_html() -> str:
    people = len(GIFTS)
    presents = sum(len(gift["items"]) for gift in GIFTS)
    recipients = plural(people, "близкого человека", "близких людей", "близких людей")
    return (
        '<div class="ny-gift-summary" data-gift-summary="1">'
        '<div class="ny-gift-summary-kicker">🎁 Итого</div>'
        f'<div class="ny-gift-summary-value">{presents}</div>'
        f'<div class="ny-gift-summary-label">подарка для {people} {recipients}</div>'
        '<div class="ny-gift-summary-text">Каждому — внимание, упаковка и частичка Нового года. Открытка досталась всем 💌</div>'
        "</div>"
    )


def gifts_html() -> str:
    cards = "".join(gift_card_html(pos, gift) for pos, gift in enumerate(GIFTS))
    return f'<div class="ny-gifts-grid">{cards}{gift_summary_html()}</div>'


def status_card_html(pos: int, item: dict) -> str:
    return (
        f'<div class="ny-status-card" data-status="{pos}" style="animation-delay:{pos * 0.05:.2f}s">'
        f'<div class="ny-status-icon">{item["icon"]}</div>'
        '<div class="ny-status-body">'
        f'<div class="ny-status-title">{esc(item["title"])} '
        f'<span class="ny-status-badge ny-status-badge--{item["tone"]}">{esc(item["status"])}</span></div>'
        f'<div class="ny-status-text">{esc(item["text"])}</div>'
        "</div></div>"
    )


def study_work_html() -> str:
    cards = "".join(status_card_html(pos, item) for pos, item in enumerate(STUDY_WORK))
    return f'<div class="ny-status-grid">{cards}</div>'


def quotes_html() -> str:
    cards = []
    for pos, quote in enumerate(QUOTES):
        cards.append(
            f'<div class="ny-quote-card" data-quote="{pos}" style="animation-delay:{pos * 0.06:.2f}s">'
            '<div class="ny-quote-head">'
            f'<span class="ny-quote-num">Инсайт {pos + 1:02d}</span>'
            '<span class="ny-quote-symbol" aria-hidden="true">❝</span>'
            "</div>"
            f'<div class="ny-quote-text">«{esc(quote)}»</div>'
            "</div>"
        )
    return '<div class="ny-quotes-grid">' + "".join(cards) + "</div>"


def home_card_html(pos: int, item: dict) -> str:
    return (
        f'<div class="ny-home-card ny-home-card--{item["tone"]}" data-home="{esc(item["name"])}" style="animation-delay:{pos * 0.05:.2f}s">'
        '<div class="ny-home-head">'
        f'<div class="ny-home-ava">{item["emoji"]}</div>'
        f'<span class="ny-home-state">{esc(item["status"])}</span>'
        "</div>"
        f'<div class="ny-home-name">{esc(item["name"])}</div>'
        '<div class="ny-home-bar" aria-hidden="true"><span></span></div>'
        "</div>"
    )


def home_html() -> str:
    cards = "".join(home_card_html(pos, item) for pos, item in enumerate(HOME_ITEMS))
    return f'<div class="ny-home-grid">{cards}</div>'


def win_card_html(pos: int, win: dict) -> str:
    return (
        f'<div class="ny-win-card ny-win-card--{win["tone"]}" data-win="{pos}" style="animation-delay:{pos * 0.06:.2f}s">'
        '<div class="ny-win-head">'
        f'<div class="ny-win-medal">{win["medal"]}</div>'
        '<div class="ny-win-meta">'
        f'<div class="ny-win-rank">{esc(win["place"])}</div>'
        f'<span class="ny-win-badge">{esc(win["badge"])}</span>'
        "</div></div>"
        f'<div class="ny-win-title">{esc(win["title"])}</div>'
        f'<div class="ny-win-text">{esc(win["text"])}</div>'
        "</div>"
    )


def win_summary_html() -> str:
    total = len(TOP_WINS)
    return (
        '<div class="ny-win-summary" data-win-summary="1">'
        '<div class="ny-win-summary-kicker">🏆 Итого</div>'
        f'<div class="ny-win-summary-value">{total}</div>'
        f'<div class="ny-win-summary-label">{plural(total, "победа", "победы", "побед")} года — больших и совсем не очень</div>'
        '<div class="ny-win-summary-text">За каждой — характер, вкус к жизни и люди рядом. В 2027 будет ещё больше!</div>'
        "</div>"
    )


def wins_html() -> str:
    cards = "".join(win_card_html(pos, win) for pos, win in enumerate(TOP_WINS))
    return f'<div class="ny-wins-grid">{cards}{win_summary_html()}</div>'


def fact_card_html(index: int) -> str:
    fact = RANDOM_FACTS[index]
    fact_html = esc(fact)
    # Вложенные кавычки: «Вечная зима» → „Вечная зима“ внутри внешних «…»
    if fact_html.startswith("«") and "»" in fact_html[1:]:
        close = fact_html.index("»", 1)
        fact_html = "„" + fact_html[1:close] + "“" + fact_html[close + 1:]
    return (
        f'<div class="ny-moment ny-fact" data-fact="{index}">'
        '<div class="ny-moment-top">'
        '<span class="ny-moment-tag">🎲 Случайный факт</span>'
        f'<span class="ny-moment-count">Факт {index + 1} из {len(RANDOM_FACTS)}</span>'
        "</div>"
        f'<div class="ny-moment-quote ny-fact-quote">«{fact_html}»</div>'
        '<div class="ny-moment-foot"><span class="ny-tag ny-tag--gold">2026</span>маленькие факты, из которых сложился год</div>'
        "</div>"
    )


def media_html() -> str:
    rows = []
    for pos, item in enumerate(MEDIA):
        rows.append(
            f'<div class="ny-media-row" data-media="{pos}">'
            f'<div class="ny-media-ico">{item["emoji"]}</div>'
            '<div class="ny-media-body">'
            '<div class="ny-media-head">'
            f'<span class="ny-media-title">{esc(item["title"])}</span>'
            f'<span class="ny-media-tag ny-media-tag--{item["tone"]}">{esc(item["type"])}</span>'
            "</div>"
            f'<div class="ny-media-note">{esc(item["note"])}</div>'
            "</div></div>"
        )
    return '<div class="ny-media-card"><div class="ny-media-list">' + "".join(rows) + "</div></div>"


def thanks_html() -> str:
    cards = []
    for pos, person in enumerate(THANKS):
        name_cls = "ny-thanks-name ny-thanks-name--long" if len(person["name"]) > 12 else "ny-thanks-name"
        cards.append(
            f'<div class="ny-thanks-card" data-thanks="{pos}" style="animation-delay:{pos * 0.05:.2f}s">'
            '<div class="ny-thanks-head">'
            f'<div class="ny-thanks-ava">{person["emoji"]}</div>'
            f'<div class="{name_cls}">{esc(person["name"])}</div>'
            "</div>"
            f'<div class="ny-thanks-text">{esc(person["text"])}</div>'
            "</div>"
        )
    return '<div class="ny-thanks-grid">' + "".join(cards) + "</div>"


def gym_html() -> str:
    months = ["Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
    gym_data = {
        "Жим лёжа": {
            "Июль": "60–85, 85×2", "Август": "80×3", "Сентябрь": "80×5, 85×1",
            "Октябрь": "85×2, 90×1", "Ноябрь": "95×1, попытка 100", "Декабрь": "90×1",
        },
        "Подтягивания": {
            "Июль": "12/12/10/8 (42)", "Август": "10/10/8/8 (36)", "Сентябрь": "4×10 (40)",
            "Октябрь": "4×10 (40)", "Ноябрь": "4×10 (40), с 10 кг — 10/5/5/5", "Декабрь": "4×10 (40)",
        },
        "Присед": {
            "Июль": "80/4×10", "Август": "80/4×10", "Октябрь": "70/4×10",
            "Ноябрь": "80/4×10", "Декабрь": "80/4×10",
        },
        "Бицепс (гантели)": {
            "Июль": "12.5 кг — 7/7/3", "Август": "12.5 кг — 7/6/10/5", "Сентябрь": "12.5 кг — 9/8/7/6 (30)",
            "Октябрь": "15 кг — 5/7/7/7", "Ноябрь": "15 кг — 4×8 (32)", "Декабрь": "10 кг — 4×7 (стоя)",
        },
        "Бицепс (блок)": {
            "Июль": "40 кг — 4×10", "Сентябрь": "45 кг — 40/10, 45/10, 45/7, 45/5",
            "Октябрь": "50 кг — 1×10", "Ноябрь": "45 кг — 4×10", "Декабрь": "40 кг — 4×10",
        },
        "Плечи": {
            "Сентябрь": "сидя 27.5 кг — 4×10", "Октябрь": "сидя 30 кг — 4×10; стоя 20 кг — 7",
            "Ноябрь": "стоя 17.5 кг — 4×5; сидя 25 кг — 4×10", "Декабрь": "сидя 50 кг (25×2) — 4×10",
        },
        "Спина": {
            "Сентябрь": "тяга сидя 50 кг — 4×10", "Октябрь": "тяга сидя 55–60 кг; лёжа 35–40 кг",
            "Ноябрь": "тяга сидя 55 кг — 4×10; лёжа 30 кг — 4×10", "Декабрь": "тяга сидя 50 кг — 2×10; лёжа 40 кг — 3×10",
        },
        "Трицепс": {
            "Июль": "60 кг — 2×10, 1×6", "Август": "55 кг — 3×10", "Сентябрь": "55/60 кг — 10",
            "Октябрь": "55 кг — 3×10", "Ноябрь": "55 кг — 2×10", "Декабрь": "50 кг — 3×10",
        },
        "Ноги": {
            "Июль": "присед 80/4×10", "Август": "присед 80/4×10", "Октябрь": "присед 70/4×10",
            "Ноябрь": "присед 80/4×10; становая 60/3×10; жим ногами 100/2×10",
            "Декабрь": "присед 80/4×10; становая 70/5/7/7 + 80/3; подъём ног 60/4×10; пресс 90/4×10",
        },
    }

    head = (
        '<div class="ny-gym-grid-row ny-gym-grid-head">'
        '<div class="ny-gym-grid-cell ny-gym-grid-cell--name">Упражнение</div>'
        + "".join(f'<div class="ny-gym-grid-cell">{esc(m)}</div>' for m in months)
        + '</div>'
    )

    body = []
    for exercise, by_month in gym_data.items():
        cells = "".join(
            f'<div class="ny-gym-grid-cell">{esc(by_month.get(m, "—"))}</div>'
            for m in months
        )
        body.append(
            '<div class="ny-gym-grid-row">'
            f'<div class="ny-gym-grid-cell ny-gym-grid-cell--name">{esc(exercise)}</div>'
            f'{cells}'
            '</div>'
        )

    table = f'<div class="ny-gym-grid">{head}{"".join(body)}</div>'

    achievements_rows = [
        ("🥇 Жим лёжа", "95×1 (ноябрь), попытка 100"),
        ("🥈 Подтягивания", "4×10 = 40 (стабильно), пик 42"),
        ("🥉 Присед", "80/4×10"),
        ("🏅 Бицепс", "15 кг × 4×8 (32)"),
        ("🏅 Плечи сидя", "30 кг × 4×10"),
        ("🏅 Спина", "55 кг × 4×10"),
        ("🏅 Вес тела", "74.5 кг (+1.9 кг)"),
    ]
    achievements_body = "".join(
        '<div class="ny-gym-grid-row ny-gym-grid-row--two">'
        f'<div class="ny-gym-grid-cell ny-gym-grid-cell--name">{esc(name)}</div>'
        f'<div class="ny-gym-grid-cell">{esc(val)}</div>'
        '</div>'
        for name, val in achievements_rows
    )
    achievements = (
        '<div class="ny-media-row">'
        '<div class="ny-media-ico">🎯</div>'
        '<div class="ny-media-body">'
        '<div class="ny-media-head"><span class="ny-media-title">Главные достижения года</span></div>'
        '<div class="ny-gym-grid ny-gym-grid--two">'
        '<div class="ny-gym-grid-row ny-gym-grid-row--two ny-gym-grid-head">'
        '<div class="ny-gym-grid-cell ny-gym-grid-cell--name">Достижение</div>'
        '<div class="ny-gym-grid-cell">Результат</div>'
        '</div>'
        f'{achievements_body}'
        '</div></div></div>'
    )

    future_rows = [
        ("Жим", "100 кг — цель №1"),
        ("Вес", "80 кг — +5.5 кг"),
        ("Подтягивания", "4×11 — побить 40"),
        ("Присед", "85/4×10 — добавить 5 кг"),
    ]
    future_body = "".join(
        '<div class="ny-gym-grid-row ny-gym-grid-row--two">'
        f'<div class="ny-gym-grid-cell ny-gym-grid-cell--name">{esc(name)}</div>'
        f'<div class="ny-gym-grid-cell">{esc(val)}</div>'
        '</div>'
        for name, val in future_rows
    )
    future = (
        '<div class="ny-media-row">'
        '<div class="ny-media-ico">📌</div>'
        '<div class="ny-media-body">'
        '<div class="ny-media-head"><span class="ny-media-title">Что дальше (2027)</span></div>'
        '<div class="ny-gym-grid ny-gym-grid--two">'
        '<div class="ny-gym-grid-row ny-gym-grid-row--two ny-gym-grid-head">'
        '<div class="ny-gym-grid-cell ny-gym-grid-cell--name">Цель</div>'
        '<div class="ny-gym-grid-cell">План</div>'
        '</div>'
        f'{future_body}'
        '</div></div></div>'
    )

    return (
        '<div class="ny-media-card"><div class="ny-media-list">'
        + table + achievements + future +
        '</div></div>'
    )

def build_gym_chart() -> go.Figure:
    months = ["Июль", "Август", "Сентябрь", "Октябрь", "Ноябрь", "Декабрь"]
    bench = [85, 80, 85, 90, 95, 90]
    pullups = [42, 36, 40, 40, 40, 40]

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=months, y=bench, mode="lines+markers+text",
        name="Жим лёжа, кг",
        line=dict(color="#ffd166", width=3),
        marker=dict(size=9, color="#ffd166", line=dict(color="#1a1a2e", width=2)),
        text=[str(v) for v in bench], textposition="top center",
        textfont=dict(color="#ffd166", size=12),
        hovertemplate="%{x}: %{y} кг<extra></extra>",
    ))
    fig.add_trace(go.Scatter(
        x=months, y=pullups, mode="lines+markers+text",
        name="Подтягивания, сумма",
        line=dict(color="#5eead4", width=3, dash="dot"),
        marker=dict(size=9, color="#5eead4", line=dict(color="#1a1a2e", width=2)),
        text=[str(v) for v in pullups], textposition="bottom center",
        textfont=dict(color="#5eead4", size=12),
        hovertemplate="%{x}: %{y} раз<extra></extra>",
    ))
    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#e8e6f0", size=13),
        margin=dict(l=20, r=20, t=40, b=20),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
        xaxis=dict(showgrid=False, title=None),
        yaxis=dict(gridcolor="rgba(255,255,255,0.08)", title=None, zeroline=False),
        hovermode="x unified",
    )
    return fig


def gym_goals_html() -> str:
    goals = [
        ("Жим лёжа", 95, 100, "кг", "#ffd166"),
        ("Вес тела", 74.5, 80, "кг", "#5eead4"),
        ("Подтягивания", 40, 44, "раз", "#f472b6"),
    ]
    cards = []
    for name, cur, target, unit, color in goals:
        pct = min(100, round(cur / target * 100))
        cards.append(
            '<div class="ny-gym-goal">'
            f'<div class="ny-gym-goal-head"><span class="ny-gym-goal-name">{esc(name)}</span>'
            f'<span class="ny-gym-goal-val">{cur} / {target} {unit}</span></div>'
            f'<div class="ny-gym-goal-bar"><div class="ny-gym-goal-fill" style="width:{pct}%; background:{color};"></div></div>'
            f'<div class="ny-gym-goal-pct">{pct}%</div>'
            '</div>'
        )
    return '<div class="ny-gym-goals">' + "".join(cards) + "</div>"

def before_after_html() -> str:
    pairs = [
        ("🚗 Вождение",
         "Не умел водить, не было прав.",
         "Прошёл 15+ занятий, сдал теорию, попытка экзамена ГАИ (пересдача в 2027)."),
        ("🎓 Учёба / наука",
         "Не было статей.",
         "Статья РИНЦ отправлена, начата аудиокнига, автореферат, конференции (12.09, 13.09)."),
        ("🎲 Настолки",
         "Несколько игр.",
         "Коллекция из 41 игры на 93 754 ₽ (потрачено 38 884 ₽, экономия 54 870 ₽)."),
        ("💪 Физическая форма",
         "Вес 72.6 кг, жим 85×2.",
         "Вес 74.5 кг, жим 95×1 (попытка 100), подтягивания 4×10, присед 80/4×10."),
        ("🏠 Быт / ремонт",
         "Ремонт не начат.",
         "Ванна готова, обои и полы в процессе, стиралка установлена, кровать собрана."),
        ("❤️ Личное / творчество",
         "Не было ежедневника, не было приложения.",
         "Ежедневник (13.07), новогоднее приложение для игр (30.12), первый раз в D&D (23.12), концерт Стервелла (24.05)."),
        ("📅 Привычки / дисциплина",
         "Не было системы.",
         "Система зон, целей, отчётов, 200+ задач выполнено."),
    ]

    cards = []
    for title, before, after in pairs:
        cards.append(
            '<div class="ny-ba-card">'
            f'<div class="ny-ba-title">{esc(title)}</div>'
            '<div class="ny-ba-row">'
            f'<div class="ny-ba-before"><span class="ny-ba-tag">До</span><span class="ny-ba-text">{esc(before)}</span></div>'
            '<div class="ny-ba-arrow">→</div>'
            f'<div class="ny-ba-after"><span class="ny-ba-tag ny-ba-tag--gold">После</span><span class="ny-ba-text">{esc(after)}</span></div>'
            '</div>'
            '</div>'
        )

    return '<div class="ny-ba-grid">' + "".join(cards) + '</div>'

def footer_html() -> str:
    return (
        '<div class="ny-footer">'
        '<div class="ny-footer-star">✦ ✦ ✦</div>'
        '<div class="ny-footer-title">🎄 <span class="ny-footer-grad">С Новым годом! Пусть 2027 будет ещё ярче!</span> 🎲</div>'
        '<div class="ny-footer-sub">Итоги 2026 · Миша (Бро) · собрано с теплом</div>'
        "</div>"
    )


# ---------------------------------------------------------------------------
# ГРАФИКИ PLOTLY
# ---------------------------------------------------------------------------

def build_lessons_chart() -> go.Figure:
    df = pd.DataFrame({"month": DRIVING["months"], "lessons": DRIVING["lessons"]})
    colors = [RED if month == "Дек" else GOLD for month in df["month"]]
    total = int(df["lessons"].sum())

    fig = go.Figure(
        go.Bar(
            x=df["month"],
            y=df["lessons"],
            text=df["lessons"],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=14, color="#ffffff", family="Montserrat, Segoe UI, sans-serif"),
            marker=dict(color=colors, line=dict(width=0)),
            width=0.52,
            hovertemplate="%{x}: <b>%{y}</b> занятий<extra></extra>",
        )
    )
    fig.update_layout(
        height=372,
        margin=dict(l=12, r=12, t=92, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        bargap=0.38,
        title=dict(
            text=(
                "<b>📈 Занятия по месяцам</b><br>"
                f"<span style='font-size:12px;color:#b9b3d0'>июль — декабрь · всего {total} занятий</span>"
            ),
            x=0.015, xanchor="left", y=0.96, yanchor="top",
            font=dict(size=18, color="#ffffff", family="Montserrat, Segoe UI, sans-serif"),
        ),
        font=dict(family="Montserrat, Segoe UI, sans-serif", color="#d6d0e8", size=12),
        hoverlabel=dict(
            bgcolor="#1a1640", bordercolor="rgba(246,196,83,.65)",
            font=dict(color="#f7f3e8", family="Montserrat, Segoe UI, sans-serif"),
        ),
        xaxis=dict(
            tickfont=dict(size=13, color="#e6e0f2", family="Montserrat, Segoe UI, sans-serif"),
            fixedrange=True, showgrid=False, zeroline=False,
        ),
        yaxis=dict(
            range=[0, max(DRIVING["lessons"]) * 1.28],
            dtick=1,
            gridcolor="rgba(255,255,255,.07)",
            zeroline=False,
            tickfont=dict(size=11, color="#9f98bd"),
            fixedrange=True,
            title=None,
        ),
    )
    return fig


def build_categories_chart() -> go.Figure:
    df = pd.DataFrame(COLLECTION_CATEGORIES)
    total = int(df["games"].sum())
    # Неразрывные пробелы в конце дают запас ширины: Plotly меряет легенду до загрузки Montserrat
    labels = [f"{name} — {games}\u00a0\u00a0\u00a0" for name, games in zip(df["name"], df["games"])]
    hover_names = list(df["name"])
    hover_units = [plural(int(games), "игра", "игры", "игр") for games in df["games"]]

    fig = go.Figure(
        go.Pie(
            labels=labels,
            values=df["games"],
            hole=0.58,
            sort=False,
            direction="clockwise",
            rotation=0,
            domain=dict(x=[0.0, 0.52], y=[0.0, 1.0]),
            marker=dict(colors=list(df["color"]), line=dict(color=PIE_BG, width=3)),
            textinfo="none",
            customdata=list(zip(hover_names, hover_units)),
            hovertemplate="%{customdata[0]}: <b>%{value}</b> %{customdata[1]} · <b>%{percent}</b><extra></extra>",
        )
    )
    fig.add_annotation(
        xref="paper", yref="paper", x=0.26, y=0.5, xanchor="center", yanchor="middle",
        showarrow=False, align="center",
        text=(
            f"<b>{total}</b><br>"
            f"<span style='font-size:12px;color:#b9b3d0'>{plural(total, 'игра', 'игры', 'игр')}</span>"
        ),
        font=dict(size=32, color=GOLD, family="Montserrat, Segoe UI, sans-serif"),
    )
    fig.update_layout(
        height=452,
        margin=dict(l=16, r=18, t=92, b=16),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=True,
        title=dict(
            text=(
                "<b>🍩 Коллекция по категориям</b><br>"
                f"<span style='font-size:12px;color:#b9b3d0'>{total} {plural(total, 'игра', 'игры', 'игр')} · "
                f"{len(df)} категорий · по играм в коллекции</span>"
            ),
            x=0.015, xanchor="left", y=0.96, yanchor="top",
            font=dict(size=18, color="#ffffff", family="Montserrat, Segoe UI, sans-serif"),
        ),
        legend=dict(
            orientation="v", x=0.96, xanchor="right", y=0.47, yanchor="middle",
            traceorder="normal", itemsizing="constant",
            font=dict(size=12, color="#e6e0f2", family="Montserrat, Segoe UI, sans-serif"),
            bgcolor="rgba(0,0,0,0)",
        ),
        font=dict(family="Montserrat, Segoe UI, sans-serif", color="#d6d0e8", size=12),
        hoverlabel=dict(
            bgcolor="#1a1640", bordercolor="rgba(246,196,83,.65)",
            font=dict(color="#f7f3e8", family="Montserrat, Segoe UI, sans-serif"),
        ),
    )
    return fig


def build_tasks_chart() -> go.Figure:
    df = pd.DataFrame(TASKS_BY_MONTH, columns=["month", "tasks"])
    palette = ["rgba(246,196,83,.40)", "rgba(246,196,83,.48)", "rgba(246,196,83,.58)",
               "rgba(246,196,83,.70)", "rgba(246,196,83,.82)", "#ffe08a"]
    total = int(df["tasks"].sum())

    fig = go.Figure(
        go.Bar(
            x=df["month"],
            y=df["tasks"],
            text=df["tasks"],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=13, color="#ffffff", family="Montserrat, Segoe UI, sans-serif"),
            marker=dict(color=palette, line=dict(width=0)),
            width=0.56,
            hovertemplate="%{x}: <b>%{y}</b> задач<extra></extra>",
        )
    )
    fig.update_layout(
        height=378,
        margin=dict(l=12, r=12, t=92, b=10),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        showlegend=False,
        bargap=0.36,
        title=dict(
            text=(
                "<b>📅 Задачи по месяцам</b><br>"
                f"<span style='font-size:12px;color:#b9b3d0'>июль — декабрь · {total} крупных дел, приблизительно</span>"
            ),
            x=0.015, xanchor="left", y=0.96, yanchor="top",
            font=dict(size=18, color="#ffffff", family="Montserrat, Segoe UI, sans-serif"),
        ),
        font=dict(family="Montserrat, Segoe UI, sans-serif", color="#d6d0e8", size=12),
        hoverlabel=dict(
            bgcolor="#1a1640", bordercolor="rgba(246,196,83,.65)",
            font=dict(color="#f7f3e8", family="Montserrat, Segoe UI, sans-serif"),
        ),
        xaxis=dict(
            tickfont=dict(size=13, color="#e6e0f2", family="Montserrat, Segoe UI, sans-serif"),
            fixedrange=True, showgrid=False, zeroline=False,
        ),
        yaxis=dict(
            range=[0, max(value for _, value in TASKS_BY_MONTH) * 1.28],
            dtick=5,
            gridcolor="rgba(255,255,255,.07)",
            zeroline=False,
            tickfont=dict(size=11, color="#9f98bd"),
            fixedrange=True,
            title=None,
        ),
    )
    return fig


def show_chart(fig: go.Figure, key: str | None = None) -> None:
    kwargs = {"config": PLOTLY_CONFIG}
    if key:
        kwargs["key"] = key
    try:
        st.plotly_chart(fig, width="stretch", **kwargs)
    except TypeError:
        st.plotly_chart(fig, use_container_width=True, **kwargs)



def render_editor() -> None:
    """Раздел «⚙️ Редактировать данные»: форма правок и сохранение в data/user_edits.json."""
    flash = st.session_state.pop(EDITOR_FLASH_KEY, None)
    with st.expander("⚙️ Редактировать данные", expanded=bool(flash)):
        if flash:
            message = str(flash)
            if message.startswith("⚠️"):
                st.markdown(
                    f'<div class="ny-editor-flash ny-editor-flash--err" role="alert">{esc(message)}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="ny-editor-flash ny-editor-flash--ok" role="status">{esc(message)}</div>',
                    unsafe_allow_html=True,
                )
                st.toast(message)
        st.caption(
            "Меняйте заголовок, метрики, тексты достижений, цитаты, факты, имена и фразы — "
            "изменения сразу появятся во всех разделах. Правки хранятся в `data/user_edits.json` "
            "и подхватываются при каждом открытии приложения."
        )

        with st.form("ny_editor_form", clear_on_submit=False, border=False):
            tab_main, tab_ach, tab_texts, tab_people = st.tabs(
                ["🎯 Основное", "🏆 Достижения", "💬 Цитаты и факты", "❤️ Люди"]
            )

            with tab_main:
                st.text_input(
                    "Заголовок приложения",
                    value=APP_TITLE,
                    key=editor_key("title"),
                    help="Показывается в шапке страницы и в названии вкладки браузера. "
                         "Эмодзи 🎄 в начале можно оставить: в шапке он не дублируется.",
                )
                st.markdown(
                    '<div class="ny-editor-sub">📊 Ключевые метрики</div>', unsafe_allow_html=True
                )
                st.number_input(
                    "🚗 Пройдено занятий по вождению",
                    min_value=METRIC_LIMITS["lessons"][0],
                    max_value=METRIC_LIMITS["lessons"][1],
                    step=1,
                    value=int(DRIVING["total"]),
                    key=editor_key("lessons"),
                    help="Карточка «Пройдено занятий» в разделе 01 и факт о вождении в разделе 17.",
                )
                st.number_input(
                    "💸 Потрачено на настолки, ₽",
                    min_value=METRIC_LIMITS["spent"][0],
                    max_value=METRIC_LIMITS["spent"][1],
                    step=500,
                    value=int(BOARDGAMES["spent"]),
                    key=editor_key("spent"),
                    help="Карточка «Потрачено» в разделе 03 и подпись достижения «Коллекция настолок».",
                )
                st.number_input(
                    "💎 Стоимость коллекции настолок, ₽",
                    min_value=METRIC_LIMITS["value"][0],
                    max_value=METRIC_LIMITS["value"][1],
                    step=500,
                    value=int(BOARDGAMES["value"]),
                    key=editor_key("value"),
                    help="Карточка «Текущая стоимость» в разделе 03, достижение «Коллекция настолок» "
                         "и победа №2 в разделе 16.",
                )
                st.number_input(
                    "📈 Экономия на настолках, ₽",
                    min_value=METRIC_LIMITS["saved"][0],
                    max_value=METRIC_LIMITS["saved"][1],
                    step=500,
                    value=int(BOARDGAMES["saved"]),
                    key=editor_key("saved"),
                    help="Карточка «Экономия» в разделе 03 и бейдж победы №2 в разделе 16.",
                )

            with tab_ach:
                for i, (icon, title, text) in enumerate(ACHIEVEMENTS):
                    st.markdown(
                        f'<div class="ny-editor-item">{icon} Достижение {i + 1}</div>',
                        unsafe_allow_html=True,
                    )
                    st.text_input(
                        f"Достижение {i + 1} · заголовок",
                        value=title,
                        key=editor_key(f"ach_title_{i}"),
                    )
                    st.text_area(
                        f"Достижение {i + 1} · подпись",
                        value=text,
                        height=68,
                        key=editor_key(f"ach_text_{i}"),
                    )

            with tab_texts:
                st.markdown(
                    '<div class="ny-editor-sub">🧠 Цитаты года · раздел 14</div>', unsafe_allow_html=True
                )
                for i, quote in enumerate(QUOTES):
                    st.text_area(
                        f"Цитата {i + 1}",
                        value=quote,
                        height=86,
                        key=editor_key(f"quote_{i}"),
                    )
                st.markdown(
                    '<div class="ny-editor-sub">🎲 Случайные факты · раздел 17</div>', unsafe_allow_html=True
                )
                for i, fact in enumerate(RANDOM_FACTS):
                    st.text_area(
                        f"Факт {i + 1} из {len(RANDOM_FACTS)}",
                        value=fact,
                        height=68,
                        key=editor_key(f"fact_{i}"),
                    )

            with tab_people:
                st.markdown(
                    '<div class="ny-editor-sub">❤️ Люди, которые были рядом · раздел 10</div>',
                    unsafe_allow_html=True,
                )
                for i, person in enumerate(PEOPLE):
                    st.markdown(
                        f'<div class="ny-editor-item">{person["emoji"]} Человек {i + 1}</div>',
                        unsafe_allow_html=True,
                    )
                    st.text_input(
                        f"Человек {i + 1} · имя",
                        value=person["name"],
                        key=editor_key(f"person_name_{i}"),
                    )
                    st.text_area(
                        f"Человек {i + 1} · фраза",
                        value=person["text"],
                        height=86,
                        key=editor_key(f"person_text_{i}"),
                    )

            st.markdown(
                '<div class="ny-editor-hint">После сохранения страница перезагрузится, '
                "а правки подтянутся из <code>data/user_edits.json</code>.</div>",
                unsafe_allow_html=True,
            )
            save_clicked = st.form_submit_button("💾 Сохранить изменения", type="primary")
            reset_clicked = st.form_submit_button("🔄 Сбросить к исходным")

        if save_clicked:
            rev = int(st.session_state.get(EDITOR_REV_KEY, 0))
            previous = current_data()
            new_edits = build_edits(previous, load_edits(), rev)
            try:
                save_edits(new_edits)
            except OSError as exc:
                st.session_state[EDITOR_FLASH_KEY] = f"⚠️ Не удалось сохранить изменения: {exc}"
            else:
                st.session_state["user_edits"] = new_edits
                st.session_state[EDITOR_FLASH_KEY] = EDITOR_SAVED_MESSAGE
                clear_editor_state()
                bump_editor_rev()
            st.rerun()

        if reset_clicked:
            try:
                if EDITS_PATH.exists():
                    EDITS_PATH.unlink()
            except OSError as exc:
                st.session_state[EDITOR_FLASH_KEY] = f"⚠️ Не удалось сбросить изменения: {exc}"
            else:
                st.session_state["user_edits"] = {}
                st.session_state[EDITOR_FLASH_KEY] = EDITOR_RESET_MESSAGE
                clear_editor_state()
                bump_editor_rev()
            st.rerun()


# ---------------------------------------------------------------------------
# ПРИЛОЖЕНИЕ
# ---------------------------------------------------------------------------

def main() -> None:
    if "collapsed" not in st.session_state:
        st.session_state.collapsed = set()

    def is_collapsed(key: str) -> bool:
        return key in st.session_state.collapsed

    def toggle_section(key: str) -> None:
        if key in st.session_state.collapsed:
            st.session_state.collapsed.remove(key)
        else:
            st.session_state.collapsed.add(key)
        st.rerun()
    # Сначала подхватываем data/user_edits.json (если файла нет — значения по умолчанию),
    # чтобы заголовок вкладки браузера тоже был актуальным.
    edits = load_edits()
    apply_edits(edits)
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🎄",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    st.session_state["user_edits"] = edits
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(snow_layer(), unsafe_allow_html=True)
    st.markdown(hero_html(), unsafe_allow_html=True)

    # 00. 📅 Основные даты 2026
    st.markdown(
        section_head(
            "00", "📅 Основные даты 2026",
            "Ключевые события года — дата и событие.",
        ),
        unsafe_allow_html=True,
    )
    dates_2026 = [
        ("29.01", "Начал учиться на права", "🚗"),
        ("~20.02", "Турнир на работе по настольному теннису", "🏓"),
        ("25.02", "Сертификат «Введение в Python» (Атомэнергопроект / Росатом)", "🎓"),
        ("24.05", "Концерт Стервелла (любимый исполнитель)", "🎵"),
        ("12.05", "1080 минут слушал музыку", "🎵"),
        ("13.07", "Старт ежедневника", "📓"),
        ("15.07", "Купил телефон + личная статья сдана", "📱"),
        ("18.07", "ДР Доминика", "🎂"),
        ("19.07", "ДР Паши", "🎂"),
        ("27.07", "Начало отпуска + цветы коллеге", "🌴"),
        ("08.08", "Субботник на озере + «Одиссея» с подругой", "🏞️"),
        ("13.08", "Внутренний экзамен сдан", "📝"),
        ("14.08", "Горячая вода появилась", "🚿"),
        ("22.08", "Праздник на даче", "🏡"),
        ("12.09", "Конференция Совета молодёжи", "🎤"),
        ("12.09", "Начал изучать OpenCode и создание сайтов", "💻"),
        ("13.09", "Конференция в Новосибирске", "🎤"),
        ("14.09", "Внутренний экзамен по теории сдан", "📝"),
        ("19.09", "Теория ГИБДД", "📝"),
        ("21.09", "Кормил оленей (Городец)", "🦌"),
        ("23.09", "Встреча с научным руководителем", "📚"),
        ("сентябрь", "Убрали озеро Сортировочное", "🧹"),
        ("13.11", "Защита работы на конференции", "🎤"),
        ("15.11", "Праздник", "🎉"),
        ("30.11", "День здоровья (сдача анализов)", "💊"),
        ("02.12", "Статья РИНЦ отправлена (не ВАК!)", "📄"),
        ("23.12", "ДР с друзьями (ДнД-клуб, первый раз в D&D)", "🎲"),
        ("24.12", "Отмечание на работе", "🎉"),
        ("25.12", "Корпоратив", "🎉"),
        ("27.12", "ДР с родителями", "🎂"),
        ("29.12", "Экзамен ГАИ (не сдан)", "📝"),
        ("30.12", "Новогоднее приложение для игр", "🎮"),
        ("31.12", "Новый год", "🎄"),
    ]
    date_cards = "".join(
        '<div class="ny-date-card">'
        f'<div class="ny-date-ico">{icon}</div>'
        f'<div class="ny-date-day">{esc(date)}</div>'
        f'<div class="ny-date-text">{esc(event)}</div>'
        '</div>'
        for date, event, icon in dates_2026
    )
    st.markdown(f'<div class="ny-dates-grid">{date_cards}</div>', unsafe_allow_html=True)
    # 01. Вождение
    _key01 = "sec01"
    _c01 = is_collapsed(_key01)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "01", "🚗 Вождение",
                    "Пятнадцать занятий, экзамен 29 декабря — и пересдача в новом году. Главное — не останавливаться.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c01 else "Развернуть ▼", key="tog01", use_container_width=True):
            toggle_section(_key01)
    if not _c01:
            col1, col2, col3 = st.columns(3, gap="medium")
            with col1:
                st.markdown(
                    stat_card("🏁", "Пройдено занятий", str(DRIVING["total"]), "с июля по декабрь · приблизительно"),
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(
                    stat_card(
                        "📝", f"Экзамен ГАИ · {DRIVING['exam_date']}", "не сдан",
                        f"пересдача в {DRIVING['retake']} году — всё получится", tone="red", name_value=True,
                    ),
                    unsafe_allow_html=True,
                )
            with col3:
                st.markdown(
                    stat_card("🔁", "Пересдача", DRIVING["retake"], "цель — сдать и уверенно ездить", tone="gold"),
                    unsafe_allow_html=True,
                )
            show_chart(build_lessons_chart())
            st.markdown(
                '<div class="ny-note">'
                '<span><span class="ny-dot ny-dot--gold"></span>Занятия по месяцам</span>'
                f'<span><span class="ny-dot ny-dot--red"></span>Декабрь: <b>{DRIVING["exam_date"]}</b> — '
                f'экзамен в ГАИ не сдан, пересдача в {DRIVING["retake"]}</span>'
                "</div>",
                unsafe_allow_html=True,
            )

    # 02. Учёба / аспирантура
    _key02 = "sec02"
    _c02 = is_collapsed(_key02)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "02", "🎓 Учёба / аспирантура",
                    "Статья РИНЦ отправлена, конференции позади, встреча с научным — в сентябре. А аудиокнига ждёт праздников.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c02 else "Развернуть ▼", key="tog02", use_container_width=True):
            toggle_section(_key02)
    if not _c02:
            st.markdown(study_card_html(), unsafe_allow_html=True)

    # 03. Настолки
    _key03 = "sec03"
    _c03 = is_collapsed(_key03)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "03", "🎲 Настолки",
                    "Коллекция растёт и радует: посчитали, сколько вложено, сколько она стоит сейчас и что нового появилось на полке.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c03 else "Развернуть ▼", key="tog03", use_container_width=True):
            toggle_section(_key03)
    if not _c03:
            col1, col2, col3 = st.columns(3, gap="medium")
            with col1:
                st.markdown(
                    stat_card("💸", "Потрачено", money(BOARDGAMES["spent"]), "на настолки за год"),
                    unsafe_allow_html=True,
                )
            with col2:
                st.markdown(
                    stat_card("💎", "Текущая стоимость", money(BOARDGAMES["value"]), "столько коллекция стоит сейчас"),
                    unsafe_allow_html=True,
                )
            with col3:
                st.markdown(
                    stat_card("📈", "Экономия", money(BOARDGAMES["saved"]), "текущая стоимость минус потраченное", tone="gold"),
                    unsafe_allow_html=True,
                )
            st.markdown(top3_card_html(), unsafe_allow_html=True)
            show_chart(build_categories_chart())

    # 04. Личное
    _key04 = "sec04"
    _c04 = is_collapsed(_key04)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "04", "❤️ Личное",
                    "Дни рождения, подарки близким, ремонт и забота о себе — всё, что делает год тёплым.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c04 else "Развернуть ▼", key="tog04", use_container_width=True):
            toggle_section(_key04)
    if not _c04:
            st.markdown(personal_card_html(), unsafe_allow_html=True)

    # 05. Цели на 2027
    _key05 = "sec05"
    _c05 = is_collapsed(_key05)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "05", "🚀 Цели на 2027",
                    "Три направления, с которых хочется начать новый год.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c05 else "Развернуть ▼", key="tog05", use_container_width=True):
            toggle_section(_key05)
    if not _c05:
            for col, (pos, goal) in zip(st.columns(3, gap="medium"), enumerate(GOALS, start=1)):
                with col:
                    st.markdown(goal_card_html(pos, goal), unsafe_allow_html=True)

    # 06. Достижения года
    _key06 = "sec06"
    _c06 = is_collapsed(_key06)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "06", "🏆 Достижения года",
                    "Восемь медалей, которые хочется сохранить: учёба, настолки, встречи, праздники и подарки.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c06 else "Развернуть ▼", key="tog06", use_container_width=True):
            toggle_section(_key06)
    if not _c06:
            st.markdown(achievements_html(), unsafe_allow_html=True)

    # 07. Случайные моменты года
    _key07 = "sec07"
    _c07 = is_collapsed(_key07)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "07", "💡 Случайные моменты года",
                    "Маленькие истории, из которых и складывается год. Нажми на кнопку — покажем ещё один момент.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c07 else "Развернуть ▼", key="tog07", use_container_width=True):
            toggle_section(_key07)
    if not _c07:
            if "moment_idx" not in st.session_state:
                st.session_state.moment_idx = random.randrange(len(RANDOM_MOMENTS))
            st.markdown(moment_card_html(st.session_state.moment_idx), unsafe_allow_html=True)
            if st.button("🎲 Другой момент", key="next_moment"):
                current = st.session_state.moment_idx
                choices = [i for i in range(len(RANDOM_MOMENTS)) if i != current]
                st.session_state.moment_idx = random.choice(choices)
                st.rerun()

    # 08. Статистика по дням
    _key08 = "sec08"
    _c08 = is_collapsed(_key08)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "08", "📊 Статистика по дням",
                    "Сколько задач и крупных дел накопилось за год — по ощущениям и по месяцам.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c08 else "Развернуть ▼", key="tog08", use_container_width=True):
            toggle_section(_key08)
    if not _c08:
            col_tasks, col_chart = st.columns([1, 2.15], gap="medium")
            with col_tasks:
                st.markdown(tasks_card_html(), unsafe_allow_html=True)
            with col_chart:
                show_chart(build_tasks_chart())

    # 09. Самые частые слова года
    _key09 = "sec09"
    _c09 = is_collapsed(_key09)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "09", "🔥 Самые частые слова года",
                    "Слова, которые чаще всего звучали в 2026-м.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c09 else "Развернуть ▼", key="tog09", use_container_width=True):
            toggle_section(_key09)
    if not _c09:
            st.markdown(words_html(), unsafe_allow_html=True)

    # 10. Люди, которые были рядом
    _key10 = "sec10"
    _c10 = is_collapsed(_key10)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "10", "❤️ Люди, которые были рядом",
                    "Год — это не только цифры, а люди, которые прошли его рядом. Вот что они, скорее всего, сказали бы о тебе.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c10 else "Развернуть ▼", key="tog10", use_container_width=True):
            toggle_section(_key10)
    if not _c10:
            if "person_idx" not in st.session_state:
                st.session_state.person_idx = random.randrange(len(PEOPLE))
            st.markdown(person_spot_html(st.session_state.person_idx), unsafe_allow_html=True)
            if st.button("🎲 Случайная фраза", key="next_person_quote"):
                current = st.session_state.person_idx
                choices = [i for i in range(len(PEOPLE)) if i != current]
                st.session_state.person_idx = random.choice(choices)
                st.rerun()
            st.markdown(people_grid_html(), unsafe_allow_html=True)

    # 11. Хроника года
    _key11 = "sec11"
    _c11 = is_collapsed(_key11)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "11", "📅 Хроника года",
                    "От первых идей в июне до праздничного декабря — месяц за месяцем, событие за событием.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c11 else "Развернуть ▼", key="tog11", use_container_width=True):
            toggle_section(_key11)
    if not _c11:
            st.markdown(chronicle_html(), unsafe_allow_html=True)
            st.markdown(chronicle_finish_html(), unsafe_allow_html=True)

    # 12. Подарки и люди
    _key12 = "sec12"
    _c12 = is_collapsed(_key12)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "12", "🎁 Подарки и люди",
                    "Люди, которым хотелось сделать приятно, и подарки, которые для них выбирались.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c12 else "Развернуть ▼", key="tog12", use_container_width=True):
            toggle_section(_key12)
    if not _c12:
            st.markdown(gifts_html(), unsafe_allow_html=True)

    # 13. Учёба и работа
    _key13 = "sec13"
    _c13 = is_collapsed(_key13)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "13", "📚 Учёба и работа",
                    "Наука, конференции, аудиокнига и быт — всё, что было в работе в 2026-м.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c13 else "Развернуть ▼", key="tog13", use_container_width=True):
            toggle_section(_key13)
    if not _c13:
            st.markdown(study_work_html(), unsafe_allow_html=True)

    # 14. Инсайты и цитаты
    _key14 = "sec14"
    _c14 = is_collapsed(_key14)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "14", "🧠 Инсайты и цитаты",
                    "Мысли года, которые хочется сохранить.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c14 else "Развернуть ▼", key="tog14", use_container_width=True):
            toggle_section(_key14)
    if not _c14:
            st.markdown(quotes_html(), unsafe_allow_html=True)

    # 15. Быт и ремонт
    _key15 = "sec15"
    _c15 = is_collapsed(_key15)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
            st.markdown(
                section_head(
                    "15", "🏠 Быт и ремонт",
                    "Что уже готово, а что ещё в процессе — маленькие победы большого ремонта.",
                ),
                unsafe_allow_html=True,
            )
    with _col2:
        if st.button("Свернуть ▲" if not _c15 else "Развернуть ▼", key="tog15", use_container_width=True):
            toggle_section(_key15)
    if not _c15:
            st.markdown(home_html(), unsafe_allow_html=True)

    # 16. Топ-5 побед года
    _key16 = "sec16"
    _c16 = is_collapsed(_key16)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(section_head("16", "🏆 Топ-5 побед года", "Пять достижений, которыми хочется гордиться: от статьи РИНЦ до приложения за один вечер."), unsafe_allow_html=True)
    with _col2:
        if st.button("Свернуть ▲" if not _c16 else "Развернуть ▼", key="tog16", use_container_width=True):
            toggle_section(_key16)
    if not _c16:
        st.markdown(wins_html(), unsafe_allow_html=True)

    # 17. Случайный факт обо мне
    _key17 = "sec17"
    _c17 = is_collapsed(_key17)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(section_head("17", "🎲 Случайный факт обо мне", "Иногда полезно напомнить себе, какой ты человек. Нажми — и узнаешь случайный факт."), unsafe_allow_html=True)
    with _col2:
        if st.button("Свернуть ▲" if not _c17 else "Развернуть ▼", key="tog17", use_container_width=True):
            toggle_section(_key17)
    if not _c17:
        if "fact_idx" not in st.session_state:
            st.session_state.fact_idx = random.randrange(len(RANDOM_FACTS))
        st.markdown(fact_card_html(st.session_state.fact_idx), unsafe_allow_html=True)
        if st.button("🎲 Другой факт", key="next_fact"):
            current = st.session_state.fact_idx
            choices = [i for i in range(len(RANDOM_FACTS)) if i != current]
            st.session_state.fact_idx = random.choice(choices)
            st.rerun()

    # 18. Книги и фильмы года
    _key18 = "sec18"
    _c18 = is_collapsed(_key18)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(section_head("18", "📚 Книги и фильмы года", "Пять историй, которые запомнились в 2026-м: книги, кино и одна особенная настолка."), unsafe_allow_html=True)
    with _col2:
        if st.button("Свернуть ▲" if not _c18 else "Развернуть ▼", key="tog18", use_container_width=True):
            toggle_section(_key18)
    if not _c18:
        st.markdown(media_html(), unsafe_allow_html=True)

    # 19. Спасибо тем, кто был рядом
    _key19 = "sec19"
    _c19 = is_collapsed(_key19)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(section_head("19", "🎁 Спасибо тем, кто был рядом", "Люди, которые делали этот год теплее. Спасибо, что были рядом!"), unsafe_allow_html=True)
    with _col2:
        if st.button("Свернуть ▲" if not _c19 else "Развернуть ▼", key="tog19", use_container_width=True):
            toggle_section(_key19)
    if not _c19:
        st.markdown(thanks_html(), unsafe_allow_html=True)

    # ⚙️ Редактировать данные (data/user_edits.json)
    # 20. 🏋️ Зал и тренировки
    _key20 = "sec20"
    _c20 = is_collapsed(_key20)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(section_head("20", "🏋️ Зал и тренировки", "Твои результаты за год (июль–декабрь 2026): жим, подтягивания, присед, бицепс, плечи, спина, трицепс, ноги."), unsafe_allow_html=True)
    with _col2:
        if st.button("Свернуть ▲" if not _c20 else "Развернуть ▼", key="tog20", use_container_width=True):
            toggle_section(_key20)
    if not _c20:
        st.markdown(gym_html(), unsafe_allow_html=True)
        st.markdown("### 📈 Динамика года")
        show_chart(build_gym_chart(), key="gym_chart")
        st.markdown("### 🎯 Цели 2027 — прогресс")
        st.markdown(gym_goals_html(), unsafe_allow_html=True)
    st.markdown("### 📈 Динамика года")
    
    st.markdown("### 🎯 Цели 2027 — прогресс")
    st.markdown(gym_goals_html(), unsafe_allow_html=True)

    # 21. 🔄 До / После 2026
    _key21 = "sec21"
    _c21 = is_collapsed(_key21)
    _col1, _col2 = st.columns([8, 2])
    with _col1:
        st.markdown(
            section_head(
                "21", "🔄 До / После 2026",
                "Что изменилось за год: было — стало.",
            ),
            unsafe_allow_html=True,
        )
    with _col2:
        if st.button("Свернуть ▲" if not _c21 else "Развернуть ▼", key="tog21", use_container_width=True):
            toggle_section(_key21)
    if not _c21:
        st.markdown(before_after_html(), unsafe_allow_html=True)
    render_editor()

    # Финал
    st.markdown(footer_html(), unsafe_allow_html=True)


if __name__ == "__main__":
    main()