{\rtf1\ansi\ansicpg932\cocoartf2867
\cocoatextscaling0\cocoaplatform0{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
{\colortbl;\red255\green255\blue255;}
{\*\expandedcolortbl;;}
\paperw11900\paperh16840\margl1440\margr1440\vieww11520\viewh8400\viewkind0
\pard\tx720\tx1440\tx2160\tx2880\tx3600\tx4320\tx5040\tx5760\tx6480\tx7200\tx7920\tx8640\pardirnatural\partightenfactor0

\f0\fs24 \cf0 import streamlit as st\
import pandas as pd\
import numpy as np\
import datetime\
import random\
import matplotlib.pyplot as plt\
import matplotlib.dates as mdates\
\
# ---------------------------------------------------------\
# 1. \uc0\u12487 \u12470 \u12452 \u12531 \u12392 \u35373 \u23450  (Liquid Glass UI)\
# ---------------------------------------------------------\
st.set_page_config(page_title="\uc0\u36229 \u12539 \u27671 \u35937 \u30149 ", layout="wide", page_icon="\u55356 \u57129 \u65039 ")\
\
# \uc0\u12459 \u12473 \u12479 \u12512 CSS\u12398 \u36969 \u29992 \
def apply_custom_css():\
    st.markdown("""\
    <style>\
    /* \uc0\u20840 \u20307 \u12398 \u32972 \u26223 \u12434 \u40658 \u12395  */\
    .stApp \{\
        background-color: #000000;\
        color: #ffffff;\
    \}\
    \
    /* \uc0\u12522 \u12461 \u12483 \u12489 \u12464 \u12521 \u12473 \u39080 \u12467 \u12531 \u12486 \u12490  */\
    .glass-panel \{\
        background: rgba(255, 255, 255, 0.08);\
        backdrop-filter: blur(20px);\
        -webkit-backdrop-filter: blur(20px);\
        border-radius: 20px;\
        border: 1px solid rgba(255, 255, 255, 0.15);\
        padding: 25px;\
        margin-bottom: 20px;\
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);\
    \}\
    \
    /* \uc0\u25991 \u23383 \u33394 \u12434 \u30333 \u12395 \u24375 \u21046  */\
    h1, h2, h3, h4, h5, h6, p, label, .stMarkdown \{\
        color: #ffffff !important;\
    \}\
    \
    /* \uc0\u20837 \u21147 \u12501 \u12457 \u12540 \u12512 \u12398 \u12473 \u12479 \u12452 \u12523 \u35519 \u25972  */\
    .stTextInput > div > div > input, .stSelectbox > div > div > div \{\
        color: #ffffff;\
        background-color: rgba(255, 255, 255, 0.1);\
        border-radius: 10px;\
        border: none;\
    \}\
    \
    /* \uc0\u12479 \u12502 \u12398 \u12487 \u12470 \u12452 \u12531  */\
    .stTabs [data-baseweb="tab-list"] \{\
        gap: 10px;\
    \}\
    .stTabs [data-baseweb="tab"] \{\
        background-color: rgba(255, 255, 255, 0.05);\
        border-radius: 10px 10px 0 0;\
        color: white;\
    \}\
    .stTabs [aria-selected="true"] \{\
        background-color: rgba(255, 255, 255, 0.2);\
    \}\
    </style>\
    """, unsafe_allow_html=True)\
\
apply_custom_css()\
\
# ---------------------------------------------------------\
# 2. \uc0\u12487 \u12540 \u12479 \u20966 \u29702 \u12539 \u12525 \u12472 \u12483 \u12463 \u38306 \u25968 \
# ---------------------------------------------------------\
\
# \uc0\u12475 \u12483 \u12471 \u12519 \u12531 \u29366 \u24907 \u12398 \u21021 \u26399 \u21270 \u65288 \u12487 \u12540 \u12479 \u12505 \u12540 \u12473 \u20195 \u12431 \u12426 \u65289 \
if 'db' not in st.session_state:\
    st.session_state.db = pd.DataFrame(columns=[\
        'Date', 'Weather', 'Temp', 'Pressure', 'Mood', 'Headache', 'Headache_Level',\
        'Sleep_Time', 'Sleep_Quality', 'Food_Cal_Total', 'Exercise', 'Stress_Level'\
    ])\
\
# \uc0\u30561 \u30496 \u12487 \u12540 \u12479 \u12398 \u35501 \u12415 \u36796 \u12415 \u38306 \u25968 \
@st.cache_data\
def load_sleep_data(uploaded_file):\
    if uploaded_file is None:\
        return None\
    try:\
        df = pd.read_csv(uploaded_file)\
        # \uc0\u26085 \u20184 \u20966 \u29702 : "2025\u24180 12\u26376 26\u26085  \u37329 \u26332 \u26085 " -> datetime\
        def parse_date(s):\
            return pd.to_datetime(str(s).split(" ")[0], format='%Y\uc0\u24180 %m\u26376 %d\u26085 ')\
        \
        df['Date'] = df['\uc0\u32066 \u20102 \u26085 '].apply(parse_date).dt.date\
        # \uc0\u26178 \u38291 \u25991 \u23383 \u21015 \u12434 \u25968 \u20516 (\u26178 \u38291 )\u12395 \u22793 \u25563 \
        df['Sleep_Hours'] = pd.to_timedelta(df['\uc0\u30561 \u30496 ']).dt.total_seconds() / 3600\
        return df\
    except Exception as e:\
        st.error(f"\uc0\u12487 \u12540 \u12479 \u35501 \u12415 \u36796 \u12415 \u12456 \u12521 \u12540 : \{e\}")\
        return None\
\
# \uc0\u22825 \u27671 API\u12514 \u12483 \u12463 \
def get_weather_data():\
    # \uc0\u26412 \u26469 \u12399 API\u12434 \u21481 \u12367 \u12392 \u12371 \u12429 \u12434 \u12471 \u12511 \u12517 \u12524 \u12540 \u12471 \u12519 \u12531 \
    weathers = ['\uc0\u26228 \u12428 ', '\u26311 \u12426 ', '\u38632 ', '\u38647 \u38632 ']\
    return \{\
        'weather': random.choice(weathers),\
        'temp': round(random.uniform(5, 25), 1),\
        'humidity': random.randint(30, 80),\
        'pressure': random.randint(990, 1025), # hPa\
        'wind': round(random.uniform(0, 10), 1)\
    \}\
\
# \uc0\u12459 \u12525 \u12522 \u12540 \u35336 \u31639 \u12514 \u12483 \u12463 \u65288 \u12300 \u12354 \u12377 \u12369 \u12435 \u12301 \u39080 \u27231 \u33021 \u65289 \
def calculate_calories(food_text):\
    if not food_text:\
        return 0, []\
    \
    # \uc0\u31777 \u26131 \u36766 \u26360 \
    menu_db = \{\
        '\uc0\u12488 \u12540 \u12473 \u12488 ': 200, '\u12467 \u12540 \u12498 \u12540 ': 10, '\u12469 \u12521 \u12480 ': 50, '\u21365 \u28988 \u12365 ': 100,\
        '\uc0\u12372 \u12399 \u12435 ': 250, '\u21619 \u22092 \u27713 ': 50, '\u12495 \u12531 \u12496 \u12540 \u12464 ': 400, '\u28988 \u12365 \u39770 ': 200,\
        '\uc0\u12459 \u12524 \u12540 ': 700, '\u12497 \u12473 \u12479 ': 600, '\u12499 \u12540 \u12523 ': 150, '\u12520 \u12540 \u12464 \u12523 \u12488 ': 80\
    \}\
    \
    items = food_text.replace('\uc0\u12289 ', ',').split(',')\
    total = 0\
    details = []\
    \
    for item in items:\
        item = item.strip()\
        cal = menu_db.get(item, random.randint(100, 500)) # \uc0\u36766 \u26360 \u12395 \u12394 \u12369 \u12428 \u12400 \u25512 \u23450 \u20516 \
        total += cal\
        details.append(f"\{item\}: \{cal\}kcal")\
        \
    return total, details\
\
# AI\uc0\u12450 \u12489 \u12496 \u12452 \u12473 \u29983 \u25104 \
def generate_advice(headache, stress, sleep_hours, pressure):\
    advice = "AI\uc0\u12450 \u12471 \u12473 \u12479 \u12531 \u12488 : "\
    if headache:\
        if pressure < 1005:\
            advice += "\uc0\u20302 \u27671 \u22311 \u12398 \u24433 \u38911 \u12391 \u33258 \u24459 \u31070 \u32076 \u12364 \u20081 \u12428 \u12390 \u12356 \u12427 \u21487 \u33021 \u24615 \u12364 \u12354 \u12426 \u12414 \u12377 \u12290 \u32819 \u12398 \u12510 \u12483 \u12469 \u12540 \u12472 \u12434 \u34892 \u12356 \u12289 \u12459 \u12501 \u12455 \u12452 \u12531 \u12434 \u23569 \u12375 \u25666 \u21462 \u12375 \u12390 \u34880 \u31649 \u12434 \u21454 \u32302 \u12373 \u12379 \u12427 \u12392 \u27005 \u12395 \u12394 \u12427 \u12363 \u12418 \u12375 \u12428 \u12414 \u12379 \u12435 \u12290  "\
        elif sleep_hours < 6:\
            advice += "\uc0\u30561 \u30496 \u19981 \u36275 \u12364 \u38957 \u30171 \u12398 \u24341 \u12365 \u37329 \u12395 \u12394 \u12387 \u12390 \u12356 \u12414 \u12377 \u12290 \u20170 \u26085 \u12399 \u26089 \u12417 \u12395 \u37096 \u23627 \u12434 \u26263 \u12367 \u12375 \u12390 \u20241 \u12415 \u12414 \u12375 \u12423 \u12358 \u12290  "\
        else:\
            advice += "\uc0\u12473 \u12488 \u12524 \u12473 \u12420 \u30524 \u31934 \u30130 \u21172 \u12364 \u21407 \u22240 \u12398 \u32202 \u24373 \u22411 \u38957 \u30171 \u12363 \u12418 \u12375 \u12428 \u12414 \u12379 \u12435 \u12290 \u28201 \u12363 \u12356 \u12479 \u12458 \u12523 \u12391 \u39318 \u20803 \u12434 \u28201 \u12417 \u12390 \u12367 \u12384 \u12373 \u12356 \u12290  "\
    \
    if stress >= 4:\
        advice += "\uc0\u20170 \u26085 \u12399 \u12473 \u12488 \u12524 \u12473 \u20516 \u12364 \u39640 \u12356 \u12391 \u12377 \u12397 \u12290 \u28961 \u29702 \u12379 \u12378 \u12289 \u22909 \u12365 \u12394 \u38899 \u27005 \u12434 \u32884 \u12356 \u12390 \u28145 \u21628 \u21560 \u12377 \u12427 \u26178 \u38291 \u12434 5\u20998 \u12384 \u12369 \u20316 \u12426 \u12414 \u12375 \u12423 \u12358 \u12290 "\
    \
    return advice\
\
# ---------------------------------------------------------\
# 3. \uc0\u12450 \u12503 \u12522 \u12465 \u12540 \u12471 \u12519 \u12531 \u26412 \u20307 \
# ---------------------------------------------------------\
\
st.title("\uc0\u36229 \u12539 \u27671 \u35937 \u30149  \u55356 \u57129 \u65039 ")\
\
# \uc0\u12469 \u12452 \u12489 \u12496 \u12540 \u35373 \u23450 \
with st.sidebar:\
    st.header("\uc0\u35373 \u23450  / \u12487 \u12540 \u12479 \u21462 \u12426 \u36796 \u12415 ")\
    uploaded_file = st.file_uploader("\uc0\u30561 \u30496 \u12487 \u12540 \u12479 (CSV)\u12434 \u12452 \u12531 \u12509 \u12540 \u12488 ", type=['csv'])\
    sleep_df = load_sleep_data(uploaded_file)\
    if sleep_df is not None:\
        st.success("\uc0\u30561 \u30496 \u12487 \u12540 \u12479 \u12434 \u36899 \u25658 \u12375 \u12414 \u12375 \u12383 ")\
    \
    st.markdown("---")\
    st.markdown("### \uc0\u38283 \u30330 \u32773 \u12513 \u12491 \u12517 \u12540 ")\
    if st.button("\uc0\u12469 \u12531 \u12503 \u12523 \u12487 \u12540 \u12479 \u12434 \u29983 \u25104 "):\
        # \uc0\u12487 \u12514 \u29992 \u12395 \u36942 \u21435 \u12487 \u12540 \u12479 \u12434 \u29983 \u25104 \
        dates = pd.date_range(end=datetime.date.today(), periods=14)\
        mock_data = []\
        for d in dates:\
            mock_data.append(\{\
                'Date': d.date(),\
                'Weather': random.choice(['\uc0\u26228 \u12428 ', '\u38632 ']),\
                'Temp': 15, 'Pressure': random.randint(995, 1020),\
                'Mood': random.randint(1, 5), 'Headache': random.choice([True, False]),\
                'Headache_Level': random.randint(1, 5),\
                'Sleep_Time': random.uniform(5, 9),\
                'Sleep_Quality': random.uniform(70, 100),\
                'Food_Cal_Total': random.randint(1500, 2500),\
                'Exercise': random.choice([True, False]),\
                'Stress_Level': random.randint(1, 5)\
            \})\
        st.session_state.db = pd.DataFrame(mock_data)\
        st.success("\uc0\u12469 \u12531 \u12503 \u12523 \u12487 \u12540 \u12479 \u12434 \u12525 \u12540 \u12489 \u12375 \u12414 \u12375 \u12383 ")\
\
# \uc0\u12479 \u12502 \u27083 \u25104 \
tab1, tab2, tab3, tab4, tab5 = st.tabs(["\uc0\u12507 \u12540 \u12512  (\u20837 \u21147 )", "\u35352 \u37682 \u19968 \u35239 ", "\u20998 \u26512 \u12464 \u12521 \u12501 ", "\u30561 \u30496 \u35443 \u32048 ", "AI\u12481 \u12515 \u12483 \u12488 "])\
\
# --- Tab 1: \uc0\u12507 \u12540 \u12512  (\u20837 \u21147 \u30011 \u38754 ) ---\
with tab1:\
    today = st.date_input("\uc0\u26085 \u20184 ", datetime.date.today())\
    \
    # \uc0\u33258 \u21205 \u20837 \u21147 \u38917 \u30446 \u65288 \u22825 \u27671 \u12539 \u30561 \u30496 \u65289 \u12398 \u21462 \u24471 \
    weather_info = get_weather_data()\
    \
    # \uc0\u30561 \u30496 \u12487 \u12540 \u12479 \u12398 \u33258 \u21205 \u21462 \u24471 \
    today_sleep_time = 0.0\
    today_sleep_quality = 0.0\
    if sleep_df is not None:\
        row = sleep_df[sleep_df['Date'] == today]\
        if not row.empty:\
            today_sleep_time = row.iloc[0]['Sleep_Hours']\
            today_sleep_quality = row.iloc[0]['\uc0\u21177 \u29575 \u24615 ']\
    \
    # Display Top Info\
    st.markdown(f"""\
    <div class="glass-panel">\
        <h3>\uc0\u55357 \u56517  \{today.strftime('%Y/%m/%d')\} \u12398 \u29872 \u22659 \u12487 \u12540 \u12479  (\u33258 \u21205 \u21462 \u24471 )</h3>\
        <div style="display: flex; justify-content: space-around;">\
            <div><b>\uc0\u22825 \u27671 :</b> \{weather_info['weather']\}</div>\
            <div><b>\uc0\u27671 \u22311 :</b> \{weather_info['pressure']\} hPa</div>\
            <div><b>\uc0\u27671 \u28201 :</b> \{weather_info['temp']\} \u8451 </div>\
            <div><b>\uc0\u30561 \u30496 :</b> \{today_sleep_time:.1f\} \u26178 \u38291  (\u36074 : \{today_sleep_quality\}%)</div>\
        </div>\
    </div>\
    """, unsafe_allow_html=True)\
\
    col1, col2 = st.columns(2)\
    \
    with col1:\
        st.subheader("\uc0\u55357 \u56541  \u20307 \u35519 \u12539 \u12513 \u12531 \u12479 \u12523 ")\
        mood = st.slider("\uc0\u20170 \u26085 \u12398 \u27671 \u20998 ", 1.0, 5.0, 3.0, 0.5)\
        stress = st.slider("\uc0\u12473 \u12488 \u12524 \u12473 \u12524 \u12505 \u12523 ", 1.0, 5.0, 3.0, 0.5)\
        stress_detail = st.text_area("\uc0\u12473 \u12488 \u12524 \u12473 \u12398 \u21407 \u22240 ", placeholder="\u20363 \u65306 \u20181 \u20107 \u12398 \u32013 \u26399 \u12364 \u36817 \u12356 ...")\
        \
        has_headache = st.selectbox("\uc0\u38957 \u30171 \u12398 \u26377 \u28961 ", ["\u12394 \u12375 ", "\u12354 \u12426 "])\
        headache_detail = \{\}\
        if has_headache == "\uc0\u12354 \u12426 ":\
            st.warning("\uc0\u38957 \u30171 \u35443 \u32048 \u12434 \u20837 \u21147 \u12375 \u12390 \u12367 \u12384 \u12373 \u12356 ")\
            h_level = st.slider("\uc0\u30171 \u12415 \u12524 \u12505 \u12523 ", 1, 5, 3)\
            h_time = st.time_input("\uc0\u30330 \u30151 \u26178 \u38291 ")\
            h_loc = st.text_input("\uc0\u30171 \u12416 \u31623 \u25152 ", placeholder="\u12371 \u12417 \u12363 \u12415 \u12289 \u24460 \u38957 \u37096 \u12394 \u12393 ")\
            headache_detail = \{"level": h_level, "time": h_time, "loc": h_loc\}\
        \
    with col2:\
        st.subheader("\uc0\u55356 \u57213 \u65039  \u39135 \u20107 \u12539 \u36939 \u21205 ")\
        # \uc0\u39135 \u20107 \u20837 \u21147 \u65288 Asken\u39080 \u65289 \
        breakfast = st.text_input("\uc0\u26397 \u12372 \u12399 \u12435 ", placeholder="\u12488 \u12540 \u12473 \u12488 \u12289 \u12467 \u12540 \u12498 \u12540 ")\
        lunch = st.text_input("\uc0\u26172 \u12372 \u12399 \u12435 ", placeholder="\u12497 \u12473 \u12479 \u12289 \u12469 \u12521 \u12480 ")\
        dinner = st.text_input("\uc0\u22812 \u12372 \u12399 \u12435 ", placeholder="\u12495 \u12531 \u12496 \u12540 \u12464 \u12289 \u12372 \u12399 \u12435 ")\
        \
        cal_b, det_b = calculate_calories(breakfast)\
        cal_l, det_l = calculate_calories(lunch)\
        cal_d, det_d = calculate_calories(dinner)\
        total_cal = cal_b + cal_l + cal_d\
        \
        st.info(f"\uc0\u26412 \u26085 \u12398 \u21512 \u35336 : \{total_cal\} kcal")\
        with st.expander("\uc0\u12459 \u12525 \u12522 \u12540 \u20869 \u35379 \u12434 \u35211 \u12427 "):\
            st.write(f"\uc0\u26397 : \{cal_b\} (\{', '.join(det_b)\})")\
            st.write(f"\uc0\u26172 : \{cal_l\} (\{', '.join(det_l)\})")\
            st.write(f"\uc0\u22812 : \{cal_d\} (\{', '.join(det_d)\})")\
\
        has_exercise = st.selectbox("\uc0\u36939 \u21205 \u12398 \u26377 \u28961 ", ["\u12394 \u12375 ", "\u12354 \u12426 "])\
        if has_exercise == "\uc0\u12354 \u12426 ":\
            ex_type = st.text_input("\uc0\u36939 \u21205 \u20869 \u23481 ")\
            ex_time = st.number_input("\uc0\u26178 \u38291 (\u20998 )", min_value=0, step=10)\
\
    # \uc0\u20445 \u23384 \u12508 \u12479 \u12531 \u12392 AI\u12450 \u12489 \u12496 \u12452 \u12473 \
    if st.button("\uc0\u35352 \u37682 \u12434 \u20445 \u23384  & AI\u20998 \u26512 \u38283 \u22987 ", type="primary"):\
        # \uc0\u12487 \u12540 \u12479 \u12398 \u20445 \u23384 \u20966 \u29702 \
        new_record = \{\
            'Date': today,\
            'Weather': weather_info['weather'],\
            'Temp': weather_info['temp'],\
            'Pressure': weather_info['pressure'],\
            'Mood': mood,\
            'Headache': 1 if has_headache == "\uc0\u12354 \u12426 " else 0,\
            'Headache_Level': headache_detail.get('level', 0),\
            'Sleep_Time': today_sleep_time,\
            'Sleep_Quality': today_sleep_quality,\
            'Food_Cal_Total': total_cal,\
            'Exercise': 1 if has_exercise == "\uc0\u12354 \u12426 " else 0,\
            'Stress_Level': stress\
        \}\
        \
        # DataFrame\uc0\u12395 \u36861 \u21152 \
        st.session_state.db = pd.concat([st.session_state.db, pd.DataFrame([new_record])], ignore_index=True)\
        st.session_state.db = st.session_state.db.drop_duplicates(subset=['Date'], keep='last') # \uc0\u21516 \u26085 \u19978 \u26360 \u12365 \
        \
        # AI\uc0\u12450 \u12489 \u12496 \u12452 \u12473 \u34920 \u31034 \
        advice_msg = generate_advice(\
            has_headache == "\uc0\u12354 \u12426 ", stress, today_sleep_time, weather_info['pressure']\
        )\
        st.success("\uc0\u20445 \u23384 \u12375 \u12414 \u12375 \u12383 \u65281 ")\
        st.markdown(f"""\
        <div class="glass-panel" style="border-left: 5px solid #00ff00;">\
            <h4>\uc0\u55358 \u56598  AI\u20998 \u26512 \u12450 \u12489 \u12496 \u12452 \u12473 </h4>\
            <p>\{advice_msg\}</p>\
        </div>\
        """, unsafe_allow_html=True)\
\
# --- Tab 2: \uc0\u35352 \u37682 \u19968 \u35239  ---\
with tab2:\
    st.header("\uc0\u55357 \u56522  \u36942 \u21435 \u12398 \u35352 \u37682 ")\
    \
    # \uc0\u12501 \u12451 \u12523 \u12479 \u12522 \u12531 \u12464 \u27231 \u33021 \
    col_f1, col_f2 = st.columns(2)\
    with col_f1:\
        filter_headache = st.checkbox("\uc0\u38957 \u30171 \u12364 \u12354 \u12387 \u12383 \u26085 \u12398 \u12415 \u34920 \u31034 ")\
    \
    display_df = st.session_state.db.copy()\
    if filter_headache:\
        display_df = display_df[display_df['Headache'] == 1]\
        \
    st.dataframe(display_df, use_container_width=True)\
    \
    # CSV\uc0\u20986 \u21147 \u12508 \u12479 \u12531 \
    csv = display_df.to_csv(index=False).encode('utf-8')\
    st.download_button(\
        "CSV\uc0\u12487 \u12540 \u12479 \u12434 \u12480 \u12454 \u12531 \u12525 \u12540 \u12489 ",\
        data=csv,\
        file_name='weather_sickness_log.csv',\
        mime='text/csv',\
    )\
\
# --- Tab 3: \uc0\u20998 \u26512 \u12464 \u12521 \u12501  ---\
with tab3:\
    st.header("\uc0\u55357 \u56520  \u20670 \u21521 \u20998 \u26512 ")\
    if len(st.session_state.db) > 1:\
        df_chart = st.session_state.db.sort_values('Date')\
        \
        # 2\uc0\u36600 \u12464 \u12521 \u12501 : \u27671 \u22311  vs \u38957 \u30171 \u12524 \u12505 \u12523 \
        fig, ax1 = plt.subplots(figsize=(10, 5))\
        ax1.set_facecolor('#000000') # \uc0\u12464 \u12521 \u12501 \u32972 \u26223 \u40658 \
        fig.patch.set_facecolor('#000000')\
        \
        ax1.set_xlabel('Date', color='white')\
        ax1.set_ylabel('Pressure (hPa)', color='cyan')\
        ax1.plot(df_chart['Date'], df_chart['Pressure'], color='cyan', marker='o', label='\uc0\u27671 \u22311 ')\
        ax1.tick_params(axis='y', labelcolor='cyan', colors='white')\
        ax1.tick_params(axis='x', colors='white')\
        \
        ax2 = ax1.twinx()\
        ax2.set_ylabel('Headache Level', color='red')\
        ax2.bar(df_chart['Date'], df_chart['Headache_Level'], color='red', alpha=0.5, label='\uc0\u38957 \u30171 \u12524 \u12505 \u12523 ')\
        ax2.tick_params(axis='y', labelcolor='red', colors='white')\
        \
        st.pyplot(fig)\
        \
        st.markdown("### \uc0\u20170 \u36913  vs \u20808 \u36913 \u12398 \u27604 \u36611 ")\
        st.caption("\uc0\u12487 \u12540 \u12479 \u33988 \u31309 \u24460 \u12289 \u12371 \u12371 \u12395 \u36913 \u27425 \u27604 \u36611 \u12524 \u12509 \u12540 \u12488 \u12364 \u34920 \u31034 \u12373 \u12428 \u12414 \u12377 ")\
    else:\
        st.info("\uc0\u12487 \u12540 \u12479 \u12364 \u19981 \u36275 \u12375 \u12390 \u12356 \u12414 \u12377 \u12290 \u12300 \u12507 \u12540 \u12512 \u12301 \u12391 \u35352 \u37682 \u12377 \u12427 \u12363 \u12289 \u12469 \u12452 \u12489 \u12496 \u12540 \u12363 \u12425 \u12469 \u12531 \u12503 \u12523 \u12487 \u12540 \u12479 \u12434 \u29983 \u25104 \u12375 \u12390 \u12367 \u12384 \u12373 \u12356 \u12290 ")\
\
# --- Tab 4: \uc0\u30561 \u30496 \u35443 \u32048  (CSV\u36899 \u25658 ) ---\
with tab4:\
    if sleep_df is not None:\
        st.header("\uc0\u55357 \u56484  AutoSleep \u12487 \u12540 \u12479 \u20998 \u26512 ")\
        st.dataframe(sleep_df.head(), use_container_width=True)\
        \
        # \uc0\u30561 \u30496 \u21177 \u29575 \u12392 \u26178 \u38291 \u12398 \u25955 \u24067 \u22259 \
        fig_sleep, ax_s = plt.subplots()\
        ax_s.set_facecolor('#111111')\
        fig_sleep.patch.set_facecolor('#111111')\
        \
        ax_s.scatter(sleep_df['Sleep_Hours'], sleep_df['\uc0\u21177 \u29575 \u24615 '], color='violet', alpha=0.8)\
        ax_s.set_xlabel("Sleep Hours", color='white')\
        ax_s.set_ylabel("Efficiency (%)", color='white')\
        ax_s.tick_params(colors='white')\
        ax_s.grid(True, linestyle='--', alpha=0.3)\
        \
        st.pyplot(fig_sleep)\
    else:\
        st.warning("\uc0\u12469 \u12452 \u12489 \u12496 \u12540 \u12363 \u12425 \u30561 \u30496 \u12487 \u12540 \u12479 CSV\u12434 \u12450 \u12483 \u12503 \u12525 \u12540 \u12489 \u12375 \u12390 \u12367 \u12384 \u12373 \u12356 \u12290 ")\
\
# --- Tab 5: AI\uc0\u12481 \u12515 \u12483 \u12488  ---\
with tab5:\
    st.header("\uc0\u55357 \u56492  \u12504 \u12523 \u12473 \u12465 \u12450 \u12539 \u12481 \u12515 \u12483 \u12488 \u12508 \u12483 \u12488 ")\
    \
    # \uc0\u12481 \u12515 \u12483 \u12488 \u23653 \u27508 \u12398 \u21021 \u26399 \u21270 \
    if "messages" not in st.session_state:\
        st.session_state.messages = [\{"role": "assistant", "content": "\uc0\u20307 \u35519 \u12399 \u12356 \u12363 \u12364 \u12391 \u12377 \u12363 \u65311 \u30561 \u30496 \u12420 \u39135 \u20107 \u12398 \u20670 \u21521 \u12363 \u12425 \u12450 \u12489 \u12496 \u12452 \u12473 \u12391 \u12365 \u12414 \u12377 \u12424 \u12290 "\}]\
\
    # \uc0\u23653 \u27508 \u12398 \u34920 \u31034 \
    for msg in st.session_state.messages:\
        with st.chat_message(msg["role"]):\
            st.write(msg["content"])\
\
    # \uc0\u12518 \u12540 \u12470 \u12540 \u20837 \u21147 \
    if prompt := st.chat_input("\uc0\u20309 \u12363 \u36074 \u21839 \u12399 \u12354 \u12426 \u12414 \u12377 \u12363 \u65311 "):\
        st.session_state.messages.append(\{"role": "user", "content": prompt\})\
        with st.chat_message("user"):\
            st.write(prompt)\
            \
        # \uc0\u31777 \u26131 \u24540 \u31572 \u12525 \u12472 \u12483 \u12463 \
        response = "\uc0\u12354 \u12394 \u12383 \u12398 \u12487 \u12540 \u12479 \u12434 \u20998 \u26512 \u12375 \u12414 \u12375 \u12383 \u12290 \u26368 \u36817 \u27671 \u22311 \u12398 \u22793 \u21205 \u12364 \u22823 \u12365 \u12356 \u12398 \u12391 \u12289 \u27700 \u20998 \u35036 \u32102 \u12434 \u24847 \u35672 \u12375 \u12390 \u12367 \u12384 \u12373 \u12356 \u12290 "\
        if "\uc0\u38957 \u30171 " in prompt:\
            response = "\uc0\u38957 \u30171 \u12364 \u12388 \u12425 \u12356 \u12391 \u12377 \u12397 \u12290 \u36942 \u21435 \u12398 \u12487 \u12540 \u12479 \u12434 \u35211 \u12427 \u12392 \u12289 \u30561 \u30496 \u26178 \u38291 \u12364 6\u26178 \u38291 \u26410 \u28288 \u12398 \u26085 \u12395 \u38957 \u30171 \u12364 \u36215 \u12365 \u12420 \u12377 \u12356 \u20670 \u21521 \u12364 \u12354 \u12426 \u12414 \u12377 \u12290 "\
        elif "\uc0\u39135 \u20107 " in prompt:\
            response = "\uc0\u26368 \u36817 \u12398 \u39135 \u20107 \u12399 \u12459 \u12525 \u12522 \u12540 \u12496 \u12521 \u12531 \u12473 \u12399 \u33391 \u12356 \u12391 \u12377 \u12364 \u12289 \u22633 \u20998 \u12364 \u22810 \u12417 \u12398 \u21487 \u33021 \u24615 \u12364 \u12354 \u12426 \u12414 \u12377 \u12290 "\
            \
        st.session_state.messages.append(\{"role": "assistant", "content": response\})\
        with st.chat_message("assistant"):\
            st.write(response)}