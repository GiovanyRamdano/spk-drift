import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="SPK Mobil Drift - Fuzzy SAW",
    page_icon="🏁",
    layout="wide",
)


CRITERIA = [
    "Harga Build",
    "Horsepower",
    "Handling",
    "Fleksibilitas Modifikasi",
    "Ketersediaan Sparepart",
]

FUZZY_WEIGHTS = {
    "Sangat Rendah": 1,
    "Rendah": 2,
    "Cukup": 3,
    "Tinggi": 4,
    "Sangat Tinggi": 5,
}

DEFAULT_DATA = pd.DataFrame(
    [
        {
            "Alternatif": "Toyota Supra MK4",
            "Harga Build": 900,
            "Horsepower": 900,
            "Handling": 80,
            "Fleksibilitas Modifikasi": 90,
            "Ketersediaan Sparepart": 65,
        },
        {
            "Alternatif": "Nissan Silvia S15",
            "Harga Build": 650,
            "Horsepower": 750,
            "Handling": 88,
            "Fleksibilitas Modifikasi": 92,
            "Ketersediaan Sparepart": 70,
        },
        {
            "Alternatif": "Mazda RX7 FD",
            "Harga Build": 700,
            "Horsepower": 800,
            "Handling": 90,
            "Fleksibilitas Modifikasi": 82,
            "Ketersediaan Sparepart": 55,
        },
        {
            "Alternatif": "Toyota GT86",
            "Harga Build": 500,
            "Horsepower": 550,
            "Handling": 86,
            "Fleksibilitas Modifikasi": 80,
            "Ketersediaan Sparepart": 85,
        },
        {
            "Alternatif": "BMW E36",
            "Harga Build": 350,
            "Horsepower": 600,
            "Handling": 82,
            "Fleksibilitas Modifikasi": 75,
            "Ketersediaan Sparepart": 80,
        },
    ]
)


def fuzzy_harga(value: float) -> int:
    if value <= 400:
        return 5
    if value <= 550:
        return 4
    if value <= 700:
        return 3
    if value <= 850:
        return 2
    return 1


def fuzzy_horsepower(value: float) -> int:
    if value < 500:
        return 1
    if value < 650:
        return 2
    if value < 800:
        return 3
    if value < 950:
        return 4
    return 5


def fuzzy_handling(value: float) -> int:
    if value < 70:
        return 1
    if value < 80:
        return 2
    if value < 85:
        return 3
    if value < 90:
        return 4
    return 5


def fuzzy_modifikasi(value: float) -> int:
    if value < 60:
        return 1
    if value < 70:
        return 2
    if value < 80:
        return 3
    if value < 90:
        return 4
    return 5


def fuzzy_sparepart(value: float) -> int:
    if value < 50:
        return 1
    if value < 60:
        return 2
    if value < 70:
        return 3
    if value < 80:
        return 4
    return 5


FUZZY_FUNCTIONS = {
    "Harga Build": fuzzy_harga,
    "Horsepower": fuzzy_horsepower,
    "Handling": fuzzy_handling,
    "Fleksibilitas Modifikasi": fuzzy_modifikasi,
    "Ketersediaan Sparepart": fuzzy_sparepart,
}


def fuzzify_data(data: pd.DataFrame) -> pd.DataFrame:
    fuzzy = data[["Alternatif"]].copy()
    for criterion in CRITERIA:
        fuzzy[criterion] = data[criterion].apply(FUZZY_FUNCTIONS[criterion])
    return fuzzy


def clean_input_data(data: pd.DataFrame) -> pd.DataFrame:
    cleaned = data.copy()
    cleaned = cleaned.dropna(subset=["Alternatif"])
    cleaned["Alternatif"] = cleaned["Alternatif"].astype(str).str.strip()
    cleaned = cleaned[cleaned["Alternatif"] != ""]

    for criterion in CRITERIA:
        cleaned[criterion] = pd.to_numeric(cleaned[criterion], errors="coerce").fillna(0)

    return cleaned.reset_index(drop=True)


def normalize_matrix(fuzzy: pd.DataFrame) -> pd.DataFrame:
    normalized = fuzzy[["Alternatif"]].copy()
    for criterion in CRITERIA:
        max_value = fuzzy[criterion].max()
        normalized[criterion] = fuzzy[criterion] / max_value if max_value else 0
    return normalized


def calculate_saw(normalized: pd.DataFrame, weights: dict[str, float]) -> pd.DataFrame:
    result = normalized[["Alternatif"]].copy()
    result["Skor Akhir"] = 0.0
    for criterion in CRITERIA:
        result["Skor Akhir"] += normalized[criterion] * weights[criterion]

    result["Skor Akhir"] = result["Skor Akhir"].round(4)
    result = result.sort_values("Skor Akhir", ascending=False).reset_index(drop=True)
    result.insert(0, "Ranking", result.index + 1)
    return result


def build_weight_config() -> tuple[dict[str, str], dict[str, float], pd.DataFrame]:
    defaults = {
        "Harga Build": "Tinggi",
        "Horsepower": "Sangat Tinggi",
        "Handling": "Sangat Tinggi",
        "Fleksibilitas Modifikasi": "Tinggi",
        "Ketersediaan Sparepart": "Cukup",
    }

    selected = {}
    st.sidebar.header("Bobot Kriteria")
    for criterion in CRITERIA:
        selected[criterion] = st.sidebar.selectbox(
            criterion,
            list(FUZZY_WEIGHTS.keys()),
            index=list(FUZZY_WEIGHTS.keys()).index(defaults[criterion]),
        )

    total_weight = sum(FUZZY_WEIGHTS[label] for label in selected.values())
    normalized_weights = {
        criterion: FUZZY_WEIGHTS[label] / total_weight
        for criterion, label in selected.items()
    }

    weight_table = pd.DataFrame(
        {
            "Kriteria": CRITERIA,
            "Bobot Fuzzy": [selected[criterion] for criterion in CRITERIA],
            "Nilai Bobot": [FUZZY_WEIGHTS[selected[criterion]] for criterion in CRITERIA],
            "Bobot Normalisasi": [
                round(normalized_weights[criterion], 4) for criterion in CRITERIA
            ],
        }
    )
    return selected, normalized_weights, weight_table


def show_fuzzy_reference() -> None:
    st.subheader("Tabel Fuzzifikasi")
    reference = pd.DataFrame(
        [
            ["Harga Build", "<= 400 jt", "<= 550 jt", "<= 700 jt", "<= 850 jt", "> 850 jt"],
            ["Horsepower", "< 500 hp", "< 650 hp", "< 800 hp", "< 950 hp", ">= 950 hp"],
            ["Handling", "< 70", "< 80", "< 85", "< 90", ">= 90"],
            ["Fleksibilitas Modifikasi", "< 60", "< 70", "< 80", "< 90", ">= 90"],
            ["Ketersediaan Sparepart", "< 50", "< 60", "< 70", "< 80", ">= 80"],
        ],
        columns=["Kriteria", "Fuzzy 1", "Fuzzy 2", "Fuzzy 3", "Fuzzy 4", "Fuzzy 5"],
    )
    st.dataframe(reference, use_container_width=True, hide_index=True)


st.title("Sistem Pendukung Keputusan Pemilihan Mobil Drift Kompetitif")
st.caption("Metode Fuzzy Simple Additive Weighting (Fuzzy SAW)")

st.sidebar.info(
    "Harga Build diperlakukan sebagai kriteria biaya: semakin rendah biaya build, "
    "semakin tinggi nilai fuzzy-nya."
)
_, normalized_weights, weight_table = build_weight_config()

tab_input, tab_process, tab_result = st.tabs(["Input Data", "Proses Fuzzy SAW", "Ranking"])

with tab_input:
    st.subheader("Data Alternatif")
    st.write(
        "Ubah nilai di tabel ini sesuai data risetmu. Harga Build memakai satuan juta rupiah, "
        "Horsepower memakai hp, dan tiga kriteria lain memakai skala 0-100."
    )

    edited_data = st.data_editor(
        DEFAULT_DATA,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        column_config={
            "Alternatif": st.column_config.TextColumn(required=True),
            "Harga Build": st.column_config.NumberColumn(
                "Harga Build (juta rupiah)", min_value=0, step=10
            ),
            "Horsepower": st.column_config.NumberColumn("Horsepower (hp)", min_value=0, step=10),
            "Handling": st.column_config.NumberColumn("Handling (0-100)", min_value=0, max_value=100),
            "Fleksibilitas Modifikasi": st.column_config.NumberColumn(
                "Fleksibilitas Modifikasi (0-100)", min_value=0, max_value=100
            ),
            "Ketersediaan Sparepart": st.column_config.NumberColumn(
                "Ketersediaan Sparepart (0-100)", min_value=0, max_value=100
            ),
        },
    )
    edited_data = clean_input_data(edited_data)

    st.subheader("Bobot yang Dipakai")
    st.dataframe(weight_table, use_container_width=True, hide_index=True)
    show_fuzzy_reference()

fuzzy_matrix = fuzzify_data(edited_data)
normalized_matrix = normalize_matrix(fuzzy_matrix)
ranking = calculate_saw(normalized_matrix, normalized_weights)

with tab_process:
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Matriks Fuzzy")
        st.dataframe(fuzzy_matrix, use_container_width=True, hide_index=True)
    with col2:
        st.subheader("Matriks Normalisasi")
        st.dataframe(
            normalized_matrix.round(4),
            use_container_width=True,
            hide_index=True,
        )

    st.subheader("Rumus")
    st.latex(r"R_{ij} = \frac{X_{ij}}{\max(X_j)}")
    st.latex(r"V_i = \sum_{j=1}^{n} W_j \times R_{ij}")
    st.write(
        "Semua kriteria pada matriks fuzzy dibuat sebagai nilai keuntungan. "
        "Khusus Harga Build, nilai awalnya dibalik melalui fuzzifikasi karena biaya lebih rendah lebih baik."
    )

with tab_result:
    st.subheader("Hasil Ranking")
    st.dataframe(ranking, use_container_width=True, hide_index=True)

    winner = ranking.iloc[0]
    st.success(
        f"Rekomendasi terbaik adalah {winner['Alternatif']} "
        f"dengan skor akhir {winner['Skor Akhir']}."
    )

    chart_data = ranking.set_index("Alternatif")[["Skor Akhir"]]
    st.bar_chart(chart_data)
