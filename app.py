import json
from datetime import datetime
from pathlib import Path

import streamlit as st


BASE_DIR = Path(__file__).resolve().parent
MENU_FILE = BASE_DIR / "menu.json"
ORDERS_FILE = BASE_DIR / "orders.json"


def load_orders():
    if not ORDERS_FILE.exists():
        return []
    try:
        with ORDERS_FILE.open("r", encoding="utf-8") as file:
            orders = json.load(file)
        return orders if isinstance(orders, list) else []
    except (OSError, json.JSONDecodeError):
        return []


def save_orders(orders):
    with ORDERS_FILE.open("w", encoding="utf-8") as file:
        json.dump(orders, file, ensure_ascii=False, indent=2)


with MENU_FILE.open("r", encoding="utf-8") as file:
    menu = json.load(file)

st.set_page_config(page_title="班級飲料團購點單", page_icon="🥤")
st.title("🥤 班級飲料團購點單")
st.subheader(f"目前開團店家：{menu['store_name']}")

drinks = menu["drinks"]
drink_names = list(drinks.keys())
orders = load_orders()

seat_number = st.number_input("座號", min_value=1, max_value=40, step=1)
student_name = st.text_input("姓名", placeholder="例如：王小明")
drink_name = st.selectbox("選擇飲品", drink_names)
st.caption(f"價格：{drinks[drink_name]} 元")
sweetness = st.selectbox("甜度", menu["sweetness_options"])
ice = st.selectbox("冰塊", menu["ice_options"])
submitted = st.button("送出訂單", type="primary")

if submitted:
    if not student_name.strip():
        st.error("請填寫姓名。")
    elif any(
        order.get("seat_number") == int(seat_number)
        and order.get("student_name", "").strip().casefold()
        == student_name.strip().casefold()
        for order in orders
    ):
        st.error("這個座號與姓名已經送出過訂單。")
    else:
        orders.append(
            {
                "id": datetime.now().strftime("%Y%m%d%H%M%S%f"),
                "seat_number": int(seat_number),
                "student_name": student_name.strip(),
                "drink_name": drink_name,
                "sweetness": sweetness,
                "ice": ice,
                "price": drinks[drink_name],
            }
        )
        save_orders(orders)
        st.success("訂單已送出！")

st.subheader("目前訂單列表")
orders = load_orders()
if orders:
    for order in orders:
        if "seat_number" in order:
            customer = f"{order['seat_number']} 號 {order['student_name']}"
        else:
            customer = order.get("seat_name", "")
        st.write(
            f"{customer}｜{order['drink_name']}｜"
            f"{order.get('sweetness', '未選')}｜{order.get('ice', '未選')}｜"
            f"{order['price']} 元"
        )
else:
    st.info("目前還沒有訂單。")
