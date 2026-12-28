"""Run with uv run streamlit run app/main.py from the project root."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from wine_lab.audit import CLASS_COLORS, DIGEST, FEATURES, FOREST, ROOT, load
from wine_lab.bayes import SCENARIOS, simulate
from wine_lab.publication import OUT, predict

st.set_page_config(page_title="Wine Discriminant Lab", layout="wide")
st.html("<style>" + (HERE/"font.css").read_text(encoding="utf8")
        + (HERE/"style.css").read_text(encoding="utf8") + "</style>")
REPORTS = ROOT/"reports"
NAMES = dict(zip(FEATURES, ["Hàm lượng cồn", "Axit malic", "Tro", "Độ kiềm của tro", "Magie",
                           "Tổng phenol", "Flavonoid", "Phenol ngoài nhóm flavonoid",
                           "Proanthocyanin", "Cường độ màu", "Sắc độ", "OD280/OD315", "Proline"]))
MODELS = {"qda": "QDA", "lda": "LDA", "majority": "Lớp phổ biến nhất"}
PAGES = ["Tổng quan", "Khám phá dữ liệu", "Không gian phân biệt", "So sánh mô hình",
         "Lựa chọn chỉ tiêu", "Dự đoán", "Chi phí phân loại"]


def read(path):
    return pd.read_csv(REPORTS/path)


def pct(x):
    return f"{100*x:.2f}%".replace(".", ",")


def table(data):
    st.dataframe(data, hide_index=True, width="stretch", height=min(390, 41+36*len(data)))


def download(df, name):
    st.download_button("Tải bảng CSV", df.to_csv(index=False).encode("utf-8-sig"),
                       file_name=name+".csv", mime="text/csv")


def scatter(x, y, names, selected=None, visible=None):
    fig = go.Figure()
    for i, color, symbol in zip([1, 2, 3], CLASS_COLORS, ["circle", "diamond", "triangle-up"]):
        mask = data["class"].to_numpy() == i
        if visible is not None:
            mask &= data.index.isin(visible)
        if not mask.any():
            continue
        fig.add_scatter(x=np.asarray(x)[mask], y=np.asarray(y)[mask], mode="markers",
                        name=f"Lớp {i}", customdata=np.flatnonzero(mask)+1,
                        marker=dict(color=color, size=10, symbol=symbol, opacity=.88,
                                    line=dict(width=.8, color="white")),
                        hovertemplate="Quan sát %{customdata}<br>%{x:.2f} · %{y:.2f}")
    if selected is not None:
        fig.add_scatter(x=[x[selected-1]], y=[y[selected-1]], mode="markers", showlegend=False,
                        marker=dict(symbol="circle-open", size=22, color=FOREST, line_width=2),
                        hoverinfo="skip")
    fig.update_layout(height=408, margin=dict(l=65, r=18, t=42, b=56),
                      xaxis_title=names[0], yaxis_title=names[1],
                      legend=dict(orientation="h", y=1.02, yanchor="bottom"),
                      font=dict(color="#073B3A", size=13), plot_bgcolor="white")
    fig.update_xaxes(automargin=True, title_standoff=12, gridcolor="#E4EEE9", zeroline=False)
    fig.update_yaxes(automargin=True, title_standoff=10, gridcolor="#E4EEE9", zeroline=False)
    st.plotly_chart(fig, theme=None, config={"displayModeBar":False}, width="stretch")


def projection(mode, selected=None):
    xy = np.asarray(params[mode])
    axis = "PC" if mode == "PCA" else "LD"
    labels = [f"{axis}{j+1} ({pct(v)})" for j, v in enumerate(params[mode+"_share"])]
    scatter(*xy.T, labels, selected)


def overview():
    st.title("Phân loại giống nho")
    st.write("Ba giống nho trong dữ liệu Wine có thể được phân biệt bằng bao nhiêu chỉ tiêu hóa học?")
    subset = read("04_feature_selection/exhaustive/best.csv")
    best = subset[subset.k == 3].iloc[0]
    qda = comparison.loc["qda"]
    with st.container(key="highlights"):
        for col, name, value in zip(st.columns(4), ["Quan sát", "Chỉ tiêu", "QDA · 13 biến", "Bộ ba ít lỗi nhất"],
                                    [len(data), len(FEATURES), pct(qda.accuracy), pct(best.accuracy)]):
            col.metric(name, value)
    left, right = st.columns([2.15, 1], gap="medium")
    with right:
        with st.container(key="inspect"):
            st.subheader("Xem từng quan sát")
            row = st.number_input("Số thứ tự trong dữ liệu", 1, len(data), 82)
            obs = predictions.iloc[row-1]
            st.write(f"Lớp thực tế **{obs.actual}** · QDA dự đoán **{obs.qda}**")
            if obs.actual != obs.qda:
                st.markdown("**Phân loại sai**")
            else:
                st.markdown("**Phân loại đúng**")
            prob = decisions.query("k == 13 and row == @row").iloc[0]
            for i in (1, 2, 3):
                st.progress(float(prob[f"p{i}"]), text=f"Lớp {i} · {pct(prob[f'p{i}'])}")
            st.caption("Xác suất hậu nghiệm khi giữ lại quan sát này để kiểm tra.")
    with left:
        st.subheader("Phân bố ba giống nho")
        projection("PCA", row)
        st.caption("Hai thành phần chính giải thích 55,41% phương sai. Vòng tròn đánh dấu quan sát đang xem.")
    st.subheader("Khi giảm số chỉ tiêu")
    st.write("Hàm lượng cồn, flavonoid và sắc độ cho 174/178 dự đoán đúng. Bộ ba này được chọn sau khi so sánh 286 tổ hợp trên cùng một mẫu. Cần kiểm chứng trên dữ liệu độc lập.")
    st.download_button("Tải báo cáo tổng hợp", (OUT/"README.md").read_bytes(), "wine-report.md")


def explore():
    st.title("Khám phá dữ liệu")
    a, b, c = st.columns(3)
    x = a.selectbox("Trục ngang", FEATURES, index=6, format_func=NAMES.get)
    y = b.selectbox("Trục dọc", [f for f in FEATURES if f != x],
                    index=[f for f in FEATURES if f != x].index("proline" if x != "proline" else "alcohol"),
                    format_func=NAMES.get)
    group = c.selectbox("Giống nho", ["Cả ba lớp", "Lớp 1", "Lớp 2", "Lớp 3"])
    df = data if group == "Cả ba lớp" else data[data["class"] == int(group[-1])]
    st.write(f"**{len(df)} quan sát** · Tương quan Pearson {df[x].corr(df[y]):.3f}".replace(".", ","))
    scatter(data[x], data[y], [NAMES[x], NAMES[y]], visible=df.index)
    export = df.rename(columns={"class":"Lớp", **NAMES}).rename_axis("Quan sát").reset_index()
    table(export)
    download(export, "wine")


def space():
    st.title("Không gian phân biệt")
    mode = st.radio("Phép chiếu", ["PCA", "Fisher"], horizontal=True)
    projection(mode)
    if mode == "PCA":
        st.write("PCA tìm các hướng có phương sai lớn, không dùng nhãn lớp. Các tỷ lệ trên trục cho biết phần phương sai được giải thích.")
    else:
        st.write("Fisher tìm các hướng phân tách trung bình lớp so với biến động trong lớp. Tỷ lệ trên trục là tỷ trọng trị riêng. Do các ma trận hiệp phương sai khác nhau, hình chỉ dùng để mô tả.")
    st.caption("Phép chiếu dùng toàn mẫu. Phân loại QDA dùng các chỉ tiêu gốc.")
    st.subheader("Kiểm tra giả định")
    st.write("Box’s M cho p ≈ 2,89 × 10⁻⁵⁹. Theo quy ước của dự án, chọn QDA ở mức ý nghĩa 5%. Đuôi phân phối của lớp 2 lệch khỏi đường tham chiếu, cần thận trọng khi diễn giải xác suất.")
    st.image(str(REPORTS/"02_discriminant_analysis/mahalanobis.png"))


def metrics(frame):
    names = {"errors":"Số lỗi", "accuracy":"Độ chính xác", "error_rate":"Tỷ lệ sai",
             "error_1":"Sai lớp 1", "error_2":"Sai lớp 2", "error_3":"Sai lớp 3", "ecm":"ECM"}
    view = frame.copy()
    for key in ["accuracy","error_rate","error_1","error_2","error_3"]:
        view[key] = view[key].map(pct)
    view["ecm"] = view.ecm.map(lambda v: f"{v:.6f}".replace(".", ","))
    table(view.rename(columns=names))


def compare():
    st.title("So sánh mô hình")
    st.write("Mỗi lượt dùng 177 quan sát để huấn luyện và giữ lại một quan sát để kiểm tra.")
    metrics(comparison.rename(index=MODELS).rename_axis("Phương án").reset_index())
    key = st.radio("Xem chi tiết", list(MODELS), format_func=MODELS.get, horizontal=True)
    cm = read("03_model_comparison/confusion.csv")
    st.subheader("Ma trận nhầm lẫn")
    table(cm.loc[cm.model == key].drop(columns="model").set_axis(
        ["Lớp thực tế", "Dự đoán 1", "Dự đoán 2", "Dự đoán 3"], axis=1))
    errors = predictions[predictions.actual != predictions[key]][["row", "actual", key]]
    st.subheader(f"Quan sát bị phân loại sai ({len(errors)})")
    table(errors.set_axis(["Quan sát", "Thực tế", "Dự đoán"], axis=1))
    download(errors, key+"_errors")


def subsets():
    st.title("Lựa chọn chỉ tiêu")
    mode = st.radio("Cách chọn", ["Khảo sát tổ hợp", "Chọn từng bước"], horizontal=True)
    if mode == "Chọn từng bước":
        st.write("Mỗi lượt chọn lại biến theo tiêu chuẩn Fisher trên tập huấn luyện. Phương án tự chọn xác định cả số biến từ tập này.")
        frame = read("04_feature_selection/stepwise/summary.csv")
        frame.option = frame.option.replace({"auto":"Tự chọn"})
        metrics(frame.rename(columns={"option":"Số biến"}))
        st.image(str(REPORTS/"04_feature_selection/stepwise/accuracy.png"))
        return
    frame = read("04_feature_selection/exhaustive/subsets.csv")
    k = st.radio("Số chỉ tiêu", list(range(1, 6)), index=2, horizontal=True)
    scope = frame[frame.k == k]
    required = st.multiselect("Chỉ tiêu bắt buộc", FEATURES, format_func=NAMES.get, max_selections=k)
    target = st.checkbox("Chỉ hiện tổ hợp đạt ít nhất 95%")
    selected = scope.features.map(lambda names: set(required).issubset(names.split(" + ")))
    result = scope[selected & ((scope.accuracy >= .95) if target else True)]
    if result.empty:
        st.info("Không có tổ hợp phù hợp. Hãy bỏ bớt điều kiện hoặc chọn số chỉ tiêu khác.")
        return
    st.write(f"**{len(result)}/{len(scope)} tổ hợp** · Độ chính xác cao nhất {pct(result.accuracy.max())}")
    view = result[["features","errors","accuracy","error_rate","error_1","error_2","error_3","ecm"]].copy()
    view.features = view.features.map(lambda text: " · ".join(NAMES[f] for f in text.split(" + ")))
    metrics(view.rename(columns={"features":"Tổ hợp"}))
    st.caption("Mỗi tổ hợp được đánh giá trên cùng 178 quan sát. Kết quả cao nhất sau lựa chọn có thể lạc quan.")
    download(result, f"subsets_{k}")


def prediction():
    st.title("Dự đoán giống nho")
    k = st.radio("Số chỉ tiêu", [3, 13], horizontal=True)
    model = params["models"][str(k)]
    st.write("Nhập giá trị đo cho một quan sát mới. Các giá trị ban đầu là trung vị của từng chỉ tiêu.")
    values, outside = [], []
    cols = st.columns(3)
    for j, f in enumerate(model["features"]):
        lo, hi = data[f].min(), data[f].max()
        value = cols[j%3].number_input(NAMES[f], min_value=0., value=float(data[f].median()),
                                       step=.01, format="%.3f", key="value_"+f,
                                       help=f"Khoảng quan sát trong mẫu từ {lo:g} đến {hi:g}")
        values.append(value)
        if not lo <= value <= hi:
            outside.append(NAMES[f])
    if outside:
        st.warning("Giá trị ngoài khoảng đã quan sát ở " + ", ".join(outside) + ". Cần thận trọng khi ngoại suy.")
    if not np.isfinite(values).all() or max(values)>1e12:
        st.error("Kiểm tra lại đơn vị và giá trị đo.")
        return
    p = predict(model, values)
    st.subheader(f"{model['method']} dự đoán lớp {p.argmax()+1}")
    for i, value in enumerate(p, 1):
        st.progress(float(value), text=f"Lớp {i} · {pct(value)}")
    st.caption("Mô hình ước lượng từ toàn bộ mẫu, tiên nghiệm bằng nhau và chi phí sai đồng đều. Tên giống cụ thể không có trong dữ liệu. Xác suất ước lượng không phải độ chính xác kiểm tra.")


def costs():
    st.title("Chi phí phân loại")
    st.write("Hàng là lớp thực tế, cột là lớp dự đoán. Mức chi phí giả định có thể thay đổi riêng cho từng chiều nhầm lẫn.")
    sizes, scenarios = st.columns([1, 2])
    k = sizes.radio("Số chỉ tiêu", [3, 13], horizontal=True, key="cost_size")
    options = {"equal": "Mọi lỗi có chi phí 1", "2_to_1": "Nhầm lớp 2 → 1 tốn 5 đơn vị",
               "1_to_2": "Nhầm lớp 1 → 2 tốn 5 đơn vị", "custom": "Tùy chỉnh"}
    preset = scenarios.selectbox("Kịch bản", list(options), format_func=options.get, index=1)
    matrix = SCENARIOS.get(preset, SCENARIOS["equal"]).copy()
    if preset == "custom":
        for i, col in enumerate(st.columns(3)):
            for j in range(3):
                if i != j:
                    matrix[i,j] = col.number_input(f"Lớp {i+1} → {j+1}", 0., 1e6, 1., .5)
    table(pd.DataFrame(matrix, columns=["Dự đoán 1","Dự đoán 2","Dự đoán 3"]).assign(
        **{"Lớp thực tế":[1,2,3]})[["Lớp thực tế","Dự đoán 1","Dự đoán 2","Dự đoán 3"]])
    result = simulate(decisions[decisions.k == k], {preset:matrix})
    stats = result["summary"].drop(columns=["scenario","k"]).rename(columns={"rule":"Quy tắc"})
    stats["Quy tắc"] = ["Hậu nghiệm lớn nhất", "Chi phí thấp nhất"]
    before, after = stats.iloc[0], stats.iloc[1]
    ecm = f"{before.ecm:.6f} → {after.ecm:.6f}".replace(".", ",")
    with st.container(key="impact"):
        st.markdown(f"**Hậu nghiệm lớn nhất → Bayes**  ·  ECM **{ecm}**  ·  "
                    f"Số lỗi **{before.errors} → {after.errors}**")
    metrics(stats)
    diff = result["decisions"].query("map_label != bayes")
    st.subheader(f"{len(diff)} quan sát đổi quyết định")
    if len(diff):
        table(diff[["row","actual","map_label","bayes","risk1","risk2","risk3"]].set_axis(
            ["Quan sát","Thực tế","Hậu nghiệm lớn nhất","Bayes","R(1)","R(2)","R(3)"], axis=1))
    st.caption("R(j) là chi phí kỳ vọng khi chọn lớp j. ECM dùng tiên nghiệm bằng nhau. Ba chỉ tiêu được chọn lại từng bước trên mỗi tập huấn luyện.")
    download(result["decisions"], "bayes")


data = load()
data.index += 1
params = json.loads((OUT/"parameters.json").read_text(encoding="utf8"))
if params["sha256"] != DIGEST:
    st.error("Tham số và dữ liệu khác phiên bản. Hãy tạo lại báo cáo M6.")
    st.stop()
predictions = read("03_model_comparison/predictions.csv")
comparison = read("03_model_comparison/summary.csv").set_index("model")
decisions = read("05_bayes_decision/decisions.csv").query("scenario == 'equal'")
with st.sidebar:
    st.markdown("### Wine Discriminant Lab")
    page = st.session_state.setdefault("page", PAGES[0])
    icons = ["dashboard", "dataset", "scatter_plot", "compare_arrows",
             "filter_alt", "science", "calculate"]
    with st.container(key="navigation", gap="xxsmall"):
        for name, icon in zip(PAGES, icons):
            st.button(name, key="nav_"+icon, icon=f":material/{icon}:", width="stretch",
                      type="primary" if name == page else "tertiary",
                      on_click=st.session_state.update, args=({"page":name},))
    st.divider()
    st.markdown("[UCI Wine](https://doi.org/10.24432/C5PC7J) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)")
    st.caption("S. Aeberhard và M. Forina")
[overview, explore, space, compare, subsets, prediction, costs][PAGES.index(page)]()
