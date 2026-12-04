import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

st.set_page_config(page_title="Borsa Analiz Paneli", page_icon="📈", layout="wide")

# ---------- AYARLAR (kendi linklerini buraya yaz) ----------
GELISTIREN = "Kaan Eren Alan"
LINKEDIN = "https://www.linkedin.com/in/kaan-eren-alan-54046a28b/"
GITHUB = "https://github.com/kaanalan"

# ---------- TASARIM (CSS) ----------
st.markdown("""
<style>
.hero {
    padding: 28px 32px; border-radius: 20px; margin-bottom: 20px;
    background: linear-gradient(135deg, #7C5CFF 0%, #3DD6F5 100%);
}
.hero h1 { color: white; margin: 0; font-size: 2.2rem; }
.hero p  { color: rgba(255,255,255,0.85); margin: 6px 0 0 0; }
[data-testid="stMetric"] {
    background: #1A1D29; border: 1px solid #2A2E3F;
    border-radius: 16px; padding: 18px 20px;
}
[data-testid="stMetricLabel"] { color: #9AA0B4; }
.stTabs [data-baseweb="tab"] { font-size: 1rem; padding: 10px 18px; }
.wl-kod { font-weight: 700; font-size: 0.95rem; }
.wl-fiyat { font-size: 1.15rem; font-weight: 600; }
.yukari { color: #22C55E; font-weight: 600; }
.asagi  { color: #EF4444; font-weight: 600; }
.bilgi-kart {
    background: #1A1D29; border: 1px solid #2A2E3F; border-radius: 16px;
    padding: 16px 20px; margin-bottom: 12px;
}
.bilgi-kart .etiket { color: #9AA0B4; font-size: 0.85rem; }
.bilgi-kart .deger  { font-size: 1.25rem; font-weight: 600; }
.footer {
    margin-top: 40px; padding: 24px; border-radius: 16px; text-align: center;
    background: #1A1D29; border: 1px solid #2A2E3F; color: #9AA0B4;
}
.footer a { color: #7C5CFF; text-decoration: none; margin: 0 10px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>📈 Borsa Analiz Paneli</h1>
  <p>Teknik göstergelerle hisse analizi · Yatırım tavsiyesi değildir</p>
</div>
""", unsafe_allow_html=True)

hisseler = {
    "Türk Hava Yolları": "THYAO.IS",
    "Aselsan": "ASELS.IS",
    "BİM": "BIMAS.IS",
    "Koç Holding": "KCHOL.IS",
    "Apple": "AAPL",
    "Nvidia": "NVDA",
}


# ---------- VERİ FONKSİYONLARI ----------
@st.cache_data(ttl=3600)
def veri_cek(kod, sure):
    df = yf.download(kod, period=sure, auto_adjust=True, progress=False)
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.droplevel(1)
    return df


@st.cache_data(ttl=3600)
def izleme_verisi(kodlar):
    df = yf.download(list(kodlar), period="1mo", auto_adjust=True, progress=False)
    return df["Close"]


@st.cache_data(ttl=86400)
def sirket_bilgisi(kod):
    try:
        return yf.Ticker(kod).info
    except Exception:
        return {}


def buyuk_sayi(x):
    if not x:
        return "—"
    for bolen, ek in [(1e12, " T"), (1e9, " Mr"), (1e6, " Mn")]:
        if abs(x) >= bolen:
            return f"{x / bolen:.2f}{ek}"
    return f"{x:,.0f}"


# ---------- 1) İZLEME LİSTESİ ŞERİDİ ----------
st.markdown("#### 👀 İzleme listesi")
try:
    kapanislar = izleme_verisi(tuple(hisseler.values()))
    kolonlar = st.columns(len(hisseler))
    for kolon, (ad, kod_) in zip(kolonlar, hisseler.items()):
        seri = kapanislar[kod_].dropna()
        if len(seri) < 2:
            continue
        degisim = (seri.iloc[-1] / seri.iloc[-2] - 1) * 100
        sinif, ok = ("yukari", "▲") if degisim >= 0 else ("asagi", "▼")
        cizgi_renk = "#22C55E" if seri.iloc[-1] >= seri.iloc[0] else "#EF4444"
        with kolon:
            with st.container(border=True):
                st.markdown(
                    f"<div class='wl-kod'>{ad}</div>"
                    f"<div class='wl-fiyat'>{seri.iloc[-1]:.2f}</div>"
                    f"<div class='{sinif}'>{ok} {degisim:.2f}%</div>",
                    unsafe_allow_html=True)
                mini = go.Figure(go.Scatter(y=seri.values, mode="lines",
                                            line=dict(color=cizgi_renk, width=2),
                                            hoverinfo="skip"))
                mini.update_layout(height=50, margin=dict(l=0, r=0, t=0, b=0),
                                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                   xaxis=dict(visible=False), yaxis=dict(visible=False),
                                   showlegend=False)
                st.plotly_chart(mini, width="stretch",
                                config={"displayModeBar": False, "staticPlot": True},
                                key=f"mini_{kod_}")
except Exception:
    st.caption("İzleme listesi şu an yüklenemedi.")

st.write("")

# ---------- YAN MENÜ ----------
with st.sidebar:
    st.markdown("## ⚙️ Ayarlar")
    secim = st.selectbox("Hisse seç", list(hisseler.keys()))
    ozel = st.text_input("veya hisse kodu yaz", placeholder="ör. TUPRS.IS")
    sure = st.radio("Süre", ["3mo", "6mo", "1y", "2y", "5y"], index=2, horizontal=True)
    st.markdown("---")
    st.caption("Veri kaynağı: Yahoo Finance")
    st.caption(f"Geliştiren: {GELISTIREN}")

kod = ozel.strip().upper() if ozel else hisseler[secim]

df = veri_cek(kod, sure)
if df.empty or len(df) < 60:
    st.error("Yeterli veri bulunamadı. Hisse kodunu kontrol et veya daha uzun süre seç.")
    st.stop()

# ---------- GÖSTERGELER ----------
df["Getiri"] = df["Close"].pct_change() * 100
df["SMA20"] = df["Close"].rolling(20).mean()
df["SMA50"] = df["Close"].rolling(50).mean()
fark = df["Close"].diff()
kazanc = fark.clip(lower=0).rolling(14).mean()
kayip = -fark.clip(upper=0).rolling(14).mean()
df["RSI"] = 100 - (100 / (1 + kazanc / kayip))

# Al / sat kesişimleri
ust = df["SMA20"] > df["SMA50"]
al = df[ust & ~ust.shift(1, fill_value=False) & df["SMA50"].notna()]
sat = df[~ust & ust.shift(1, fill_value=False) & df["SMA50"].notna()]

son, onceki = df.iloc[-1], df.iloc[-2]
gunluk = (son["Close"] / onceki["Close"] - 1) * 100
toplam = (son["Close"] / df["Close"].iloc[0] - 1) * 100

# ---------- 2) SİNYAL SKORU (0-100) ----------
skor = 50
skor += 20 if son["SMA20"] > son["SMA50"] else -20          # trend
skor += 10 if son["Close"] > son["SMA20"] else -10          # fiyat kısa ortalamanın üstünde mi
momentum = (son["Close"] / df["Close"].iloc[-21] - 1) * 100  # son 20 gün getirisi
skor += max(-10, min(10, momentum))                          # momentum (±10 puan)
if son["RSI"] > 70:
    skor -= 10                                               # aşırı alım
elif son["RSI"] < 30:
    skor += 10                                               # aşırı satım
skor = round(max(0, min(100, skor)))

if skor >= 65:
    skor_etiket, skor_renk = "GÜÇLÜ", "#22C55E"
elif skor >= 35:
    skor_etiket, skor_renk = "NÖTR", "#FFB547"
else:
    skor_etiket, skor_renk = "ZAYIF", "#EF4444"

# ---------- ÖZET KARTLAR ----------
st.markdown(f"### {secim if not ozel else kod}  ·  `{kod}`")
c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("💰 Son fiyat", f"{son['Close']:.2f}", f"{gunluk:.2f}%")
c2.metric("📊 Dönem getirisi", f"%{toplam:.1f}")
c3.metric("🌊 Volatilite", f"%{df['Getiri'].std():.2f}")
c4.metric("⚡ RSI (14)", f"{son['RSI']:.1f}")
c5.metric("🎯 Sinyal skoru", f"{skor}/100", skor_etiket, delta_color="off")
st.write("")

# ---------- SEKMELER ----------
tab1, tab2, tab3, tab4 = st.tabs(["📈 Grafik", "🎯 Sinyal", "🏢 Şirket", "🗂️ Veri"])

with tab1:
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True,
                        row_heights=[0.6, 0.15, 0.25], vertical_spacing=0.03)
    fig.add_trace(go.Candlestick(
        x=df.index, open=df["Open"], high=df["High"], low=df["Low"], close=df["Close"],
        name="Fiyat", increasing_line_color="#22C55E", decreasing_line_color="#EF4444"),
        row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA20"], name="SMA20",
                             line=dict(color="#FFB547", width=2)), row=1, col=1)
    fig.add_trace(go.Scatter(x=df.index, y=df["SMA50"], name="SMA50",
                             line=dict(color="#3DD6F5", width=2)), row=1, col=1)
    # 3) Al / sat işaretleri
    fig.add_trace(go.Scatter(x=al.index, y=al["Low"] * 0.97, mode="markers", name="Al sinyali",
                             marker=dict(symbol="triangle-up", size=14, color="#22C55E",
                                         line=dict(color="white", width=1))), row=1, col=1)
    fig.add_trace(go.Scatter(x=sat.index, y=sat["High"] * 1.03, mode="markers", name="Sat sinyali",
                             marker=dict(symbol="triangle-down", size=14, color="#EF4444",
                                         line=dict(color="white", width=1))), row=1, col=1)

    renk = ["#22C55E" if c >= o else "#EF4444" for c, o in zip(df["Close"], df["Open"])]
    fig.add_trace(go.Bar(x=df.index, y=df["Volume"], name="Hacim",
                         marker_color=renk, opacity=0.6), row=2, col=1)

    fig.add_trace(go.Scatter(x=df.index, y=df["RSI"], name="RSI",
                             line=dict(color="#B388FF", width=2)), row=3, col=1)
    fig.add_hrect(y0=70, y1=100, fillcolor="#EF4444", opacity=0.08, line_width=0, row=3, col=1)
    fig.add_hrect(y0=0, y1=30, fillcolor="#22C55E", opacity=0.08, line_width=0, row=3, col=1)

    fig.update_layout(
        template="plotly_dark", height=720,
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis_rangeslider_visible=False, hovermode="x unified",
        legend=dict(orientation="h", y=1.04, x=0),
        margin=dict(l=10, r=10, t=30, b=10))
    fig.update_yaxes(gridcolor="#2A2E3F")
    fig.update_xaxes(gridcolor="#2A2E3F")
    st.plotly_chart(fig, width="stretch")
    st.caption("▲ SMA20, SMA50'yi yukarı kestiğinde (al) · ▼ aşağı kestiğinde (sat)")

with tab2:
    sol, sag = st.columns([1, 1])
    with sol:
        gauge = go.Figure(go.Indicator(
            mode="gauge+number", value=skor,
            number=dict(suffix=" / 100", font=dict(size=36)),
            title=dict(text=f"Sinyal skoru: <b style='color:{skor_renk}'>{skor_etiket}</b>"),
            gauge=dict(
                axis=dict(range=[0, 100], tickcolor="#9AA0B4"),
                bar=dict(color=skor_renk, thickness=0.3),
                bgcolor="rgba(0,0,0,0)", borderwidth=0,
                steps=[dict(range=[0, 35], color="rgba(239,68,68,0.25)"),
                       dict(range=[35, 65], color="rgba(255,181,71,0.25)"),
                       dict(range=[65, 100], color="rgba(34,197,94,0.25)")],
            )))
        gauge.update_layout(height=320, paper_bgcolor="rgba(0,0,0,0)",
                            font=dict(color="#E6E8EF"), margin=dict(l=30, r=30, t=60, b=10))
        st.plotly_chart(gauge, width="stretch")
    with sag:
        st.markdown("#### Skor nasıl hesaplanıyor?")
        st.markdown(f"""
- **Trend:** SMA20 {'>' if son['SMA20'] > son['SMA50'] else '<'} SMA50 → {'+20' if son['SMA20'] > son['SMA50'] else '−20'}
- **Fiyat / SMA20:** {'üstünde → +10' if son['Close'] > son['SMA20'] else 'altında → −10'}
- **20 günlük momentum:** %{momentum:.1f} → {max(-10, min(10, momentum)):+.1f}
- **RSI:** {son['RSI']:.1f} → {'−10 (aşırı alım)' if son['RSI'] > 70 else '+10 (aşırı satım)' if son['RSI'] < 30 else '0 (nötr)'}
        """)
        if son["SMA20"] > son["SMA50"]:
            st.success("📈 **Trend YUKARI:** kısa vadeli ortalama uzun vadelinin üstünde.")
        else:
            st.warning("📉 **Trend AŞAĞI:** kısa vadeli ortalama uzun vadelinin altında.")
    st.caption("Skor otomatik üretilir ve yalnızca eğitim amaçlıdır, yatırım tavsiyesi değildir.")

with tab3:
    bilgi = sirket_bilgisi(kod)
    if not bilgi:
        st.info("Şirket bilgisi şu an alınamadı.")
    else:
        st.markdown(f"#### {bilgi.get('longName', kod)}")
        st.caption(f"{bilgi.get('sector', '—')} · {bilgi.get('industry', '—')}")
        para = bilgi.get("currency", "")
        pe = bilgi.get("trailingPE")
        kartlar = [
            ("Piyasa değeri", f"{buyuk_sayi(bilgi.get('marketCap'))} {para}"),
            ("F/K oranı", f"{pe:.2f}" if pe else "—"),
            ("52 hafta en yüksek", f"{bilgi.get('fiftyTwoWeekHigh', '—')}"),
            ("52 hafta en düşük", f"{bilgi.get('fiftyTwoWeekLow', '—')}"),
        ]
        cols = st.columns(4)
        for col, (etiket, deger) in zip(cols, kartlar):
            col.markdown(f"<div class='bilgi-kart'><div class='etiket'>{etiket}</div>"
                         f"<div class='deger'>{deger}</div></div>", unsafe_allow_html=True)

        yuksek, dusuk = bilgi.get("fiftyTwoWeekHigh"), bilgi.get("fiftyTwoWeekLow")
        if yuksek and dusuk and yuksek > dusuk:
            konum = (son["Close"] - dusuk) / (yuksek - dusuk)
            st.markdown("**52 haftalık aralıktaki konum**")
            st.progress(max(0.0, min(1.0, float(konum))))
            st.caption(f"Fiyat, 52 haftalık aralığın %{konum * 100:.0f} seviyesinde.")

        if bilgi.get("longBusinessSummary"):
            with st.expander("Şirket hakkında"):
                st.write(bilgi["longBusinessSummary"])

with tab4:
    st.dataframe(df[["Open", "High", "Low", "Close", "Volume", "SMA20", "SMA50", "RSI"]]
                 .tail(60).sort_index(ascending=False).round(2),
                 width="stretch")

# ---------- FOOTER ----------
linkler = f'<a href="{GITHUB}" target="_blank">GitHub</a>'
if LINKEDIN:
    linkler = f'<a href="{LINKEDIN}" target="_blank">LinkedIn</a>' + linkler
footer_html = (
    '<div class="footer">'
    f'<div>Geliştiren <b style="color:#E6E8EF">{GELISTIREN}</b> · Yönetim Bilişim Sistemleri</div>'
    f'<div style="margin-top:10px">{linkler}</div>'
    '<div style="margin-top:10px; font-size:0.8rem">Python · Streamlit · Plotly · yfinance</div>'
    '</div>'
)
st.markdown(footer_html, unsafe_allow_html=True)
