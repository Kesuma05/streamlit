import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import os
from io import BytesIO

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

FILE = "riwayat.csv"

st.set_page_config(page_title="AI Dashboard Kelulusan", layout="wide")

# ======================================
# LOGIN
# ======================================
if "login" not in st.session_state:
    st.session_state.login = False

def do_login():
    if user == "admin" and pw == "123":
        st.session_state.login = True
    else:
        st.error("Username/password salah 😅")

if not st.session_state.login:
    st.title("🔐 Login Dulu Sobat")
    user = st.text_input("Username")
    pw = st.text_input("Password", type="password")
    st.button("Login", on_click=do_login)
    st.stop()

# ======================================
# SIDEBAR
# ======================================
st.sidebar.title("⚙️ Pengaturan")

algo = st.sidebar.selectbox(
    "Pilih Algoritma",
    ["Logistic Regression", "Decision Tree"]
)

uploaded = st.sidebar.file_uploader("Upload Dataset CSV", type=["csv"])

# ======================================
# DATASET DEFAULT
# ======================================
default_data = pd.DataFrame({
    "Jam":[1,2,3,4,5,6,7,8],
    "Absensi":[50,60,65,70,80,85,90,95],
    "Tugas":[40,50,55,60,70,75,85,90],
    "Hasil":[0,0,0,0,1,1,1,1]
})

if uploaded:
    data = pd.read_csv(uploaded)
else:
    data = default_data

X = data[["Jam","Absensi","Tugas"]]
y = data["Hasil"]

# ======================================
# TRAIN TEST SPLIT
# ======================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

if algo == "Logistic Regression":
    model = LogisticRegression()
else:
    model = DecisionTreeClassifier()

model.fit(X_train, y_train)
acc = accuracy_score(y_test, model.predict(X_test))

# ======================================
# DASHBOARD
# ======================================
st.title("🎓 AI Dashboard Prediksi Kelulusan")

col1, col2 = st.columns(2)
col1.metric("Jumlah Data", len(data))
col2.metric("Akurasi Model", f"{round(acc*100,2)}%")

st.divider()

# ======================================
# INPUT PREDIKSI
# ======================================
st.subheader("🔮 Prediksi Baru")

c0, c1, c2, c3, c4 = st.columns(5)

nama = c0.text_input("Nama")
kelas = c1.text_input("Kelas")
jam = c2.number_input("Jam Belajar", 0.0, 24.0)
absen = c3.number_input("Absensi", 0.0, 100.0)
tugas = c4.number_input("Tugas", 0.0, 100.0)

if st.button("Prediksi 🚀"):
    if nama == "" or kelas == "":
        st.warning("⚠️ Nama dan Kelas wajib diisi!")
    else:
        hasil = model.predict([[jam, absen, tugas]])[0]
        status = "LULUS" if hasil == 1 else "TIDAK LULUS"

        if hasil == 1:
            st.success(f"✅ {nama} LULUS 🎉")
        else:
            st.error(f"❌ {nama} TIDAK LULUS 😅")

        simpan = pd.DataFrame(
            [[nama, kelas, jam, absen, tugas, status]],
            columns=["Nama", "Kelas", "Jam", "Absensi", "Tugas", "Hasil"]
        )

        if os.path.exists(FILE):
            simpan.to_csv(FILE, mode="a", header=False, index=False)
        else:
            simpan.to_csv(FILE, index=False)

# ======================================
# RIWAYAT + FILTER
# ======================================
if os.path.exists(FILE):
    st.subheader("📁 Riwayat Prediksi")
    df = pd.read_csv(FILE)

    kelas_filter = st.selectbox(
        "Filter berdasarkan Kelas",
        ["Semua"] + sorted(df["Kelas"].unique().tolist())
    )

    if kelas_filter != "Semua":
        df = df[df["Kelas"] == kelas_filter]

    st.dataframe(df, use_container_width=True)

    # ======================================
    # GRAFIK KELULUSAN
    # ======================================
    st.subheader("📊 Grafik Kelulusan")

    hasil_count = df["Hasil"].value_counts()

    fig, ax = plt.subplots()
    hasil_count.plot(kind="bar", ax=ax)
    ax.set_xlabel("Status")
    ax.set_ylabel("Jumlah Siswa")
    ax.set_title("Perbandingan Kelulusan")

    st.pyplot(fig)

    # ======================================
    # DOWNLOAD EXCEL
    # ======================================
    st.subheader("⬇️ Download Data")

buffer = BytesIO()
df.to_excel(buffer, index=False, engine="openpyxl")
buffer.seek(0)

st.download_button(
    label="Download Excel 📥",
    data=buffer,
    file_name="riwayat_kelulusan.xlsx",
    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
)

