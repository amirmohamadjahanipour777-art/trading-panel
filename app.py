import json

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="پنل تحلیل و تصمیم پیش از معامله",
    page_icon="📊",
    layout="wide",
)

ASSETS = {
    "EURUSD": "FX:EURUSD",
    "GBPUSD": "FX:GBPUSD",
    "USDJPY": "FX:USDJPY",
    "AUDUSD": "FX:AUDUSD",
    "USDCAD": "FX:USDCAD",
    "USDCHF": "FX:USDCHF",
    "XAUUSD (طلا)": "OANDA:XAUUSD",
    "BTCUSD (بیت‌کوین)": "BITSTAMP:BTCUSD",
    "USOIL (نفت)": "TVC:USOIL",
    "US100 (نزدک)": "NASDAQ:NDX",
    "SPX500 (S&P 500)": "SP:SPX",
}

st.markdown(
    """
    <style>
    html, body, [class*="css"], .stApp { direction: rtl; text-align: right; }
    [data-testid="stSidebar"] { direction: rtl; }
    .block-container { max-width: 1400px; padding-top: 1.5rem; }
    h1, h2, h3, p, label { text-align: right; }
    [data-testid="stMetricValue"] { direction: ltr; text-align: right; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("📊 پنل تحلیل و تصمیم پیش از معامله")
st.caption("چک‌لیست و محاسبه‌گر برای نظم بیشتر پیش از ورود؛ این ابزار معامله‌ای اجرا نمی‌کند.")

with st.container(border=True):
    selector_col, interval_col = st.columns([2, 1])
    with selector_col:
        asset_label = st.selectbox("دارایی / نماد", list(ASSETS.keys()))
    with interval_col:
        interval = st.selectbox(
            "بازه نمودار",
            [("15 دقیقه", "15"), ("1 ساعت", "60"), ("4 ساعت", "240"), ("روزانه", "D")],
            format_func=lambda item: item[0],
            index=1,
        )

st.subheader("نمودار زنده TradingView")
chart_symbol = json.dumps(ASSETS[asset_label])
chart_interval = json.dumps(interval[1])
chart_html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;height:100%;overflow:hidden}}
.tradingview-widget-container{{height:100%;width:100%}}
</style></head><body>
<div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div>
<script type="text/javascript" src="https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js" async>
{{"autosize":true,"symbol":{chart_symbol},"interval":{chart_interval},"timezone":"Etc/UTC","theme":"light","style":"1","locale":"fa_IR","allow_symbol_change":false,"calendar":false,"support_host":"https://www.tradingview.com"}}
</script></div></body></html>"""
components.html(chart_html, height=520, scrolling=False)

st.subheader("محاسبه‌گر ریسک و اندازه موقعیت")
risk_col, result_col = st.columns([1.4, 1])
with risk_col:
    input_col, stop_col = st.columns(2)
    with input_col:
        balance = st.number_input("موجودی حساب (واحد پول حساب)", min_value=0.0, value=10000.0, step=500.0)
        risk_percent = st.number_input("ریسک هر معامله (درصد)", min_value=0.0, max_value=100.0, value=1.0, step=0.1)
    with stop_col:
        stop_pips = st.number_input("فاصله حد ضرر (پیپ)", min_value=0.0, value=20.0, step=1.0)
        pip_value = st.number_input(
            "ارزش هر پیپ برای یک لات استاندارد (واحد پول حساب)",
            min_value=0.0,
            value=10.0,
            step=0.5,
            help="این مقدار با نماد و ارز حساب تغییر می‌کند؛ از مشخصات کارگزار خود استفاده کنید.",
        )
with result_col:
    risk_amount = balance * risk_percent / 100.0
    st.metric("حداکثر مبلغ ریسک طبق ورودی‌ها", f"{risk_amount:,.2f}")
    if stop_pips > 0 and pip_value > 0:
        lot_size = risk_amount / (stop_pips * pip_value)
        st.metric("اندازه موقعیت نظری", f"{lot_size:.4f} لات استاندارد")
    else:
        st.metric("اندازه موقعیت نظری", "—")
        st.info("برای محاسبه، حد ضرر و ارزش پیپ باید بیشتر از صفر باشند.")
st.caption(
    "فرمول: مبلغ ریسک ÷ (فاصله حد ضرر به پیپ × ارزش هر پیپ برای یک لات استاندارد). "
    "نتیجه تخمینی است و هزینه، لغزش قیمت، اندازه قرارداد یا قواعد کارگزار را لحاظ نمی‌کند."
)

st.subheader("محرک‌های بازار و احساسات")
st.caption("وضعیت را بر اساس بررسی خود ثبت کنید؛ علامت زدن موارد به‌تنهایی سیگنال معامله نیست.")
driver_groups = {
    "دلار و بازده اوراق": [
        "جهت و ساختار DXY را بررسی کرده‌ام",
        "بازده اوراق ۱۰ ساله آمریکا (US10Y) را بررسی کرده‌ام",
        "جهت دلار و بازده اوراق با سناریوی من سازگار است یا اثرشان را لحاظ کرده‌ام",
    ],
    "خبر و زمان‌بندی": [
        "تقویم اخبار اقتصادی با اثرگذاری بالا را بررسی کرده‌ام",
        "زمان انتشار خبر و احتمال افزایش نوسان را در نظر گرفته‌ام",
        "در زمان رول‌اور یا نقدشوندگی پایین بازار نیستم",
        "سشن فعال بازار و هم‌پوشانی سشن‌ها را در نظر گرفته‌ام",
    ],
}

def render_checklist(title, items, prefix):
    st.markdown(f"**{title}**")
    return [st.checkbox(item, key=f"{prefix}_{index}") for index, item in enumerate(items)]

left_drivers, right_drivers = st.columns(2)
with left_drivers:
    driver_checks = render_checklist("دلار و بازده اوراق", driver_groups["دلار و بازده اوراق"], "driver_macro")
with right_drivers:
    driver_checks += render_checklist("خبر و زمان‌بندی", driver_groups["خبر و زمان‌بندی"], "driver_time")

st.subheader("اعتبارسنجی تکنیکال و روان‌شناختی ورود")
validation_groups = {
    "ساختار و ستاپ": [
        "جهت و ساختار تایم‌فریم بالاتر را بررسی کرده‌ام",
        "ستاپ ورود با برنامه معاملاتی من مطابقت دارد",
        "همگرایی (Confluence) کافی و قابل توضیح دارم",
        "نقدینگی‌گیری (Liquidity sweep) یا شکست ساختار (BOS) را تأیید کرده‌ام، یا دلیل روشن دیگری برای ورود دارم",
        "نقطه ورود، حد ضرر و هدف پیش از ورود مشخص‌اند",
        "نسبت ریسک به بازده با معیار برنامه من سازگار است",
    ],
    "آمادگی ذهنی و مدیریت ریسک": [
        "برای جبران ضرر قبلی وارد معامله نمی‌شوم (بدون Revenge trading)",
        "آرام هستم و از ترسِ جا ماندن یا هیجان تصمیم نمی‌گیرم",
        "ریسک این معامله در سقف مجاز برنامه من است",
        "در صورت نامعتبر شدن سناریو، به حد ضرر پایبند می‌مانم",
    ],
}
left_validation, right_validation = st.columns(2)
with left_validation:
    validation_checks = render_checklist("ساختار و ستاپ", validation_groups["ساختار و ستاپ"], "validation_setup")
with right_validation:
    validation_checks += render_checklist("آمادگی ذهنی و مدیریت ریسک", validation_groups["آمادگی ذهنی و مدیریت ریسک"], "validation_mind")

all_checks = driver_checks + validation_checks
checked_count = sum(all_checks)
if all(all_checks):
    st.success(f"همه موارد این چک‌لیست علامت‌گذاری شده‌اند ({checked_count}/{len(all_checks)}). این وضعیت تضمین‌کننده نتیجه معامله نیست.")
else:
    st.warning(f"موارد علامت‌گذاری‌شده: {checked_count} از {len(all_checks)}. موارد بررسی‌نشده را پیش از تصمیم مرور کنید.")

with st.expander("یادداشت تحلیل بازار"):
    st.text_area("سناریو، سطوح کلیدی، خبرها یا نکات تکمیلی", height=140, placeholder="مشاهدات و دلایل سناریوی خود را بنویسید...")

st.info(
    "سلب مسئولیت: این برنامه صرفاً ابزار آموزشی و پشتیبان تصمیم‌گیری است و مشاوره مالی یا سیگنال معاملاتی نیست. "
    "معامله‌گر مسئول بررسی داده‌ها، محاسبات، ریسک و تصمیم نهایی است. نمودار TradingView برای نمایش به اینترنت نیاز دارد."
)
