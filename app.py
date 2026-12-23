import math
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Shuffle Lab｜隨機播放機率分析",
    page_icon="🎧",
    layout="wide",
    initial_sidebar_state="expanded",
)

GREEN = "#1DB954"

st.markdown(
    """
    <style>
    .stApp { background: #ffffff; color: #202124; }
    .block-container { padding-top: 1.8rem; padding-bottom: 3rem; max-width: 1180px; }
    [data-testid="stSidebar"] { background: #f7f9f7; border-right: 1px solid #e7ece8; }
    .hero {
        padding: 1.45rem 1.7rem; border: 1px solid #dce9df;
        border-radius: 18px; background: linear-gradient(120deg, #f0faf3, #ffffff 72%);
        margin-bottom: 1.2rem;
    }
    .hero h1 { margin: 0; color: #17251c; font-size: 2.15rem; }
    .hero p { color: #52645a; margin: .45rem 0 0 0; }
    .result-card {
        padding: 1rem 1.2rem; border: 1px solid #dce9df;
        border-radius: 13px; background: #f7fbf8;
    }
    div.stButton > button[kind="primary"] {
        background: #1DB954; border-color: #1DB954; color: white;
    }
    div.stButton > button[kind="primary"]:hover {
        background: #169c46; border-color: #169c46; color: white;
    }
    [data-testid="stMetricValue"] { color: #176b36; }
    [data-testid="stCaptionContainer"] { color: #647168; }
    [data-baseweb="input"] input, [data-baseweb="textarea"] textarea,
    [data-baseweb="select"] > div, [data-testid="stNumberInput"] input {
        background: #ffffff !important; color: #202124 !important;
    }
    [data-baseweb="select"] * { color: #202124; }
    </style>
    <div class="hero">
      <h1>🎧 Shuffle Lab</h1>
      <p>Spotify 隨機播放機率分析｜互動式模型與模擬驗證</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.write(
    "透過自訂歌單與播放條件，分析隨機播放下不同事件發生的理論機率，"
    "並以電腦模擬比較理論值與實際觀察值。"
)
st.caption("模型假設：每首歌曲被抽中的機率相同，且播放後不放回；此模型不代表 Spotify 的實際內部演算法。")

# -------------------- 使用者設定 --------------------
with st.sidebar:
    st.header("🎛️ 歌單設定")
    artist_count = st.slider("歌手人數", min_value=2, max_value=10, value=5)
    names, counts = [], []
    for i in range(artist_count):
        with st.expander(f"歌手 {i + 1}", expanded=(i < 3)):
            name = st.text_input("歌手名稱", value=f"歌手 {chr(65 + i)}", key=f"artist_name_{i}")
            count = st.number_input(
                "歌曲數量", min_value=1, max_value=500, value=20, step=1,
                key=f"artist_count_{i}"
            )
        names.append(name.strip() or f"歌手 {i + 1}")
        counts.append(int(count))

    st.divider()
    trials = st.select_slider(
        "模擬次數", options=[100, 500, 1000, 5000, 10000, 50000, 100000], value=10000
    )
    seed = st.number_input("隨機種子", min_value=0, max_value=999999, value=42, step=1)
    st.caption("固定隨機種子可重現相同的模擬結果。")

N = sum(counts)
if N < 3:
    st.error("歌曲總數至少需要 3 首，才能分析前三首同歌手的事件。")
    st.stop()

# -------------------- 歌單摘要 --------------------
st.subheader("目前歌單")
cols = st.columns(min(artist_count, 5))
for i, (name, count) in enumerate(zip(names, counts)):
    with cols[i % len(cols)]:
        st.metric(name, f"{count} 首", f"佔歌單 {count / N:.1%}")
st.caption(f"歌單總數：{N:,} 首｜抽樣方式：等機率、不放回")

# -------------------- 分析條件 --------------------
st.divider()
st.header("分析設定")
left, right = st.columns([1.5, 1])
with left:
    analysis_type = st.selectbox(
        "選擇要分析的播放事件",
        [
            "前兩首歌曲來自同一位歌手",
            "前三首歌曲全部來自同一位歌手",
            "指定歌手在前幾首至少出現一次",
            "指定歌手在前幾首出現幾次",
        ],
    )
with right:
    target_idx = st.selectbox(
        "指定歌手",
        options=list(range(artist_count)),
        format_func=lambda i: names[i],
        disabled=analysis_type in ["前兩首歌曲來自同一位歌手", "前三首歌曲全部來自同一位歌手"],
    )

if analysis_type in ["指定歌手在前幾首至少出現一次", "指定歌手在前幾首出現幾次"]:
    k = st.slider("觀察前幾首歌曲", min_value=1, max_value=min(30, N), value=min(10, N))
else:
    k = min(10, N)

target_name = names[target_idx]
target_n = counts[target_idx]

# -------------------- 理論機率與計算說明 --------------------
st.divider()
st.header("分析結果")

p_same2 = sum((c / N) * ((c - 1) / (N - 1)) for c in counts)
p_same3 = sum(
    (c / N) * ((c - 1) / (N - 1)) * ((c - 2) / (N - 2))
    for c in counts if c >= 3
)

if analysis_type == "前兩首歌曲來自同一位歌手":
    st.markdown("**分析事件：** 前兩首播放歌曲的歌手相同。")
    rows = []
    for name, c in zip(names, counts):
        term = (c / N) * ((c - 1) / (N - 1)) if c >= 2 else 0.0
        rows.append({
            "第一首所屬歌手": name,
            "第一首抽中機率": f"{c}/{N}",
            "第二首仍為同歌手": f"{max(c - 1, 0)}/{N - 1}",
            "此情況的機率": f"{term:.4%}",
        })
    st.metric("理論機率", f"{p_same2:.2%}")
    with st.expander("查看理論機率的計算過程", expanded=True):
        st.write("先依第一首歌曲所屬的歌手分類，再計算第二首仍抽到同一歌手的機率，最後加總所有歌手的情況。")
        st.latex(r"P=\sum_i \frac{n_i}{N}\times\frac{n_i-1}{N-1}")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        st.write("代入目前歌單：")
        terms = [rf"\frac{{{c}}}{{{N}}}\times\frac{{{max(c-1, 0)}}}{{{N-1}}}" for c in counts]
        st.latex("+".join(terms))

elif analysis_type == "前三首歌曲全部來自同一位歌手":
    st.markdown("**分析事件：** 前三首播放歌曲全部屬於同一位歌手。")
    rows = []
    for name, c in zip(names, counts):
        term = (c / N) * ((c - 1) / (N - 1)) * ((c - 2) / (N - 2)) if c >= 3 else 0.0
        rows.append({
            "歌手": name,
            "第一首": f"{c}/{N}",
            "第二首仍為同歌手": f"{max(c - 1, 0)}/{N - 1}",
            "第三首仍為同歌手": f"{max(c - 2, 0)}/{N - 2}",
            "此情況的機率": f"{term:.4%}",
        })
    st.metric("理論機率", f"{p_same3:.2%}")
    with st.expander("查看理論機率的計算過程", expanded=True):
        st.write("依第一首所屬歌手分類，連續計算後兩首也抽到同一歌手的機率，再加總所有可能情況。")
        st.latex(r"P=\sum_i \frac{n_i}{N}\times\frac{n_i-1}{N-1}\times\frac{n_i-2}{N-2}")
        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
        terms = [
            rf"\frac{{{c}}}{{{N}}}\times\frac{{{c-1}}}{{{N-1}}}\times\frac{{{c-2}}}{{{N-2}}}"
            for c in counts if c >= 3
        ]
        st.write("代入目前歌單：")
        st.latex("+".join(terms) if terms else "0")

elif analysis_type == "指定歌手在前幾首至少出現一次":
    no_target = (
        math.comb(N - target_n, k) / math.comb(N, k)
        if N - target_n >= k else 0.0
    )
    probability = 1 - no_target
    st.markdown(f"**分析事件：** 前 {k} 首歌曲中，至少出現一次「{target_name}」。")
    st.metric("理論機率", f"{probability:.2%}")
    with st.expander("查看理論機率的計算過程", expanded=True):
        st.write("使用反事件計算：至少出現一次 = 1 − 完全沒有出現。")
        st.write(f"歌單總數：{N} 首；其他歌手歌曲：{N - target_n} 首；觀察播放位置：{k} 首。")
        st.latex(r"P(X\geq1)=1-P(X=0)=1-\frac{\binom{N-n}{k}}{\binom{N}{k}}")
        st.latex(rf"=1-\frac{{\binom{{{N-target_n}}}{{{k}}}}}{{\binom{{{N}}}{{{k}}}}}={probability:.4f}")

else:
    max_x = min(k, target_n)
    xs = list(range(max_x + 1))
    probs = []
    for x in xs:
        if x <= target_n and k - x <= N - target_n:
            probs.append(
                math.comb(target_n, x) * math.comb(N - target_n, k - x) / math.comb(N, k)
            )
        else:
            probs.append(0.0)
    expected = k * target_n / N
    st.markdown(f"**分析事件：** 前 {k} 首歌曲中，「{target_name}」可能出現的首數及其機率。")
    st.metric("理論平均出現首數", f"{expected:.2f} 首")
    with st.expander("查看機率分布的計算過程", expanded=True):
        st.write("這是超幾何分配：從有限歌單中不放回抽出歌曲，計算指定歌手出現 x 首的機率。")
        st.latex(r"P(X=x)=\frac{\binom{n}{x}\binom{N-n}{k-x}}{\binom{N}{k}}")
        st.dataframe(
            pd.DataFrame({"指定歌手出現首數": xs, "理論機率": [f"{p:.2%}" for p in probs]}),
            use_container_width=True,
            hide_index=True,
        )
        st.bar_chart(pd.DataFrame({"理論機率": probs}, index=xs))

# -------------------- 電腦模擬 --------------------
st.divider()
st.header("模擬驗證")
st.write(
    f"依照目前歌單設定，以等機率、不放回方式重複抽樣 {trials:,} 次，"
    "比較模擬觀察值與理論計算值。"
)
if st.button("▶ 執行隨機播放模擬", type="primary", use_container_width=True):
    rng = np.random.default_rng(int(seed))
    artist_ids = np.concatenate([
        np.full(c, i, dtype=np.int16) for i, c in enumerate(counts)
    ])
    batch_size = min(2000, trials)
    done = 0
    same2_count = 0
    same3_count = 0
    target_atleast_count = 0
    target_total_count = 0
    target_hist = np.zeros(min(k, target_n) + 1, dtype=np.int64)
    progress = st.progress(0)
    status = st.empty()

    while done < trials:
        batch = min(batch_size, trials - done)
        scores = rng.random((batch, N), dtype=np.float32)
        chosen = np.argpartition(scores, kth=k - 1, axis=1)[:, :k]
        chosen_scores = np.take_along_axis(scores, chosen, axis=1)
        order = np.argsort(chosen_scores, axis=1)
        selected = np.take_along_axis(chosen, order, axis=1)
        played = artist_ids[selected]

        if k >= 2:
            same2_count += int(np.sum(played[:, 0] == played[:, 1]))
        if k >= 3:
            same3_count += int(np.sum(
                (played[:, 0] == played[:, 1]) & (played[:, 1] == played[:, 2])
            ))
        target_counts = np.sum(played == target_idx, axis=1)
        target_atleast_count += int(np.sum(target_counts >= 1))
        target_total_count += int(np.sum(target_counts))
        hist = np.bincount(target_counts, minlength=len(target_hist))
        target_hist += hist[:len(target_hist)]

        done += batch
        progress.progress(done / trials)
        status.caption(f"已完成 {done:,} / {trials:,} 次")

    st.session_state["simulation"] = {
        "trials": trials,
        "seed": int(seed),
        "same2": same2_count / trials,
        "same3": same3_count / trials,
        "atleast": target_atleast_count / trials,
        "mean": target_total_count / trials,
        "hist": target_hist.tolist(),
        "playlist": list(zip(names, counts)),
        "target": target_name,
        "k": k,
    }

# 顯示最近一次模擬；設定改變時提醒重新執行
if "simulation" in st.session_state:
    sim = st.session_state["simulation"]
    current_playlist = list(zip(names, counts))
    if (sim["trials"] == trials and sim["seed"] == int(seed)
            and sim["playlist"] == current_playlist and sim["target"] == target_name
            and sim["k"] == k):
        st.success(f"模擬完成：共 {trials:,} 次")
        if analysis_type == "前兩首歌曲來自同一位歌手":
            theoretical, observed = p_same2, sim["same2"]
            label = "前兩首同歌手"
        elif analysis_type == "前三首歌曲全部來自同一位歌手":
            theoretical, observed = p_same3, sim["same3"]
            label = "前三首同歌手"
        elif analysis_type == "指定歌手在前幾首至少出現一次":
            theoretical = 1 - (math.comb(N - target_n, k) / math.comb(N, k) if N - target_n >= k else 0.0)
            observed = sim["atleast"]
            label = f"前 {k} 首至少出現一次 {target_name}"
        else:
            theoretical = k * target_n / N
            observed = sim["mean"]
            label = f"前 {k} 首 {target_name} 平均出現首數"

        c1, c2, c3 = st.columns(3)
        c1.metric("理論值", f"{theoretical:.2%}" if "首數" not in label else f"{theoretical:.2f} 首")
        c2.metric("模擬值", f"{observed:.2%}" if "首數" not in label else f"{observed:.2f} 首")
        if "首數" not in label:
            c3.metric("兩者差距", f"{abs(theoretical - observed):.2%}")
        else:
            c3.metric("兩者差距", f"{abs(theoretical - observed):.3f} 首")

        st.dataframe(
            pd.DataFrame({
                "比較項目": [label],
                "理論計算值": [f"{theoretical:.2%}" if "首數" not in label else f"{theoretical:.3f} 首"],
                "電腦模擬值": [f"{observed:.2%}" if "首數" not in label else f"{observed:.3f} 首"],
            }),
            use_container_width=True,
            hide_index=True,
        )
        if analysis_type == "指定歌手在前幾首出現幾次":
            st.write("指定歌手出現首數的理論分布與模擬分布：")
            max_x = min(k, target_n)
            theoretical_probs = []
            for x in range(max_x + 1):
                if x <= target_n and k - x <= N - target_n:
                    theoretical_probs.append(
                        math.comb(target_n, x) * math.comb(N - target_n, k - x) / math.comb(N, k)
                    )
                else:
                    theoretical_probs.append(0.0)
            observed_probs = [v / trials for v in sim["hist"][:max_x + 1]]
            comparison = pd.DataFrame({
                "出現首數": list(range(max_x + 1)),
                "理論機率": theoretical_probs,
                "模擬機率": observed_probs,
            }).set_index("出現首數")
            st.bar_chart(comparison)
    else:
        st.info("歌單、觀察條件或模擬設定已變更，請重新執行模擬以更新比較結果。")

st.divider()
st.subheader("模型範圍")
st.write(
    "本系統以等機率、不放回抽樣作為分析模型。分析結果描述的是在此假設下的理論機率，"
    "模擬結果則用來觀察大量重複抽樣後的比例；兩者不能直接視為 Spotify 真實推薦或隨機播放機制。"
)
st.caption("Shuffle Lab｜互動式隨機播放機率分析")
