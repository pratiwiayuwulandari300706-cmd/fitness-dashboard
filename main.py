import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import requests
from streamlit_lottie import st_lottie

# 1. KONFIGURASI HALAMAN (Harus paling atas)
st.set_page_config(layout="wide", page_title="Fitness Analytics", page_icon="🏃‍♂️", initial_sidebar_state="expanded")

# 2. CUSTOM CSS UNTUK UI PREMIUM (Menyembunyikan menu default dan merapikan padding)
st.markdown("""
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .block-container {padding-top: 2rem; padding-bottom: 2rem;}
        h1, h2, h3 {color: #1F2937;}
    </style>
""", unsafe_allow_html=True)

# 3. FUNGSI UNTUK LOAD ANIMASI
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()

# Load Animasi Fitness dari LottieFiles
lottie_fitness = load_lottieurl("https://lottie.host/9c3c0a5f-4d43-4c57-8149-a292434db034/gT6P8E73l9.json")

# 4. LOAD DATA
@st.cache_data
def load_data():
    df = pd.read_csv("all_data_fixed.csv")
    df['date'] = pd.to_datetime(df['date'])
    # Pastikan day_name berurutan
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    df['day_name'] = df['date'].dt.day_name()
    df['day_name'] = pd.Categorical(df['day_name'], categories=days_order, ordered=True)
    return df

original_df = load_data()

# 5. SIDEBAR: FITUR PENCARIAN & FILTER INTERAKTIF
with st.sidebar:
    if lottie_fitness:
        st_lottie(lottie_fitness, height=150, key="fitness_anim")
    
    st.title("🔍 Filter")
    st.markdown("Sesuaikan data yang ingin ditampilkan.")
    
    # Filter Gender
    selected_gender = st.multiselect("Pilih Gender", original_df['gender'].unique(), default=original_df['gender'].unique())
    # Filter Age Group
    selected_age = st.multiselect("Kelompok Usia", original_df['age_group'].unique(), default=original_df['age_group'].unique())
    # Filter Workout Type
    selected_workout = st.multiselect("Jenis Olahraga", original_df['workout_type'].unique(), default=original_df['workout_type'].unique())

# Terapkan filter ke dataframe utama
df = original_df[
    (original_df['gender'].isin(selected_gender)) & 
    (original_df['age_group'].isin(selected_age)) & 
    (original_df['workout_type'].isin(selected_workout))
]

# 6. HEADER DASHBOARD
st.title("🏃‍♂️ Fitness Tracker Analytics Pro")
st.markdown("Visualisasi dan analisis gaya hidup sehat secara interaktif. Gunakan menu filter di kiri untuk eksplorasi spesifik.")

# Tiga Tab Premium: Analytics, Dataset (Kaggle view), dan Insights
tab1, tab2, tab3 = st.tabs(["📊 Dashboard Analytics", "🗃️ Dataset Explorer", "💡 Informasi & Insights"])

# ==========================================
# TAB 1: DASHBOARD ANALYTICS (Grafik Utama)
# ==========================================
with tab1:
    # Top Metrics dalam Container
    with st.container(border=True):
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Pengguna Aktif", f"{df['user_id'].nunique():,} User")
        col2.metric("Rata-rata Durasi", f"{df['workout_duration_minutes'].mean():.1f} Menit")
        col3.metric("Rata-rata Langkah", f"{int(df['steps'].mean()):,} Steps")
        col4.metric("Rata-rata Skor Mood", f"{df['mood_numeric'].mean():.2f} / 5.0")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Baris 1: Workout Duration vs Mood (Full Width Container)
    with st.container(border=True):
        st.subheader("1. Pengaruh Durasi Olahraga terhadap Skor Mood")
        mood_duration = df.groupby('workout_duration_minutes')['mood_numeric'].mean().reset_index()
        fig1, ax1 = plt.subplots(figsize=(15, 4))
        sns.barplot(data=mood_duration, x='workout_duration_minutes', y='mood_numeric', palette="viridis", ax=ax1)
        # Sumbu X yang sudah dirapikan
        all_ticks = mood_duration['workout_duration_minutes'].unique()
        ax1.set_xticks(range(0, len(all_ticks), 10))
        ax1.set_xticklabels(all_ticks[::10])
        ax1.set_ylabel("Skor Mood (Rata-rata)")
        ax1.set_xlabel("Durasi Olahraga (Menit)")
        st.pyplot(fig1)

    # Baris 2: Tidur vs Stres & Duration vs Heart Rate
    col_a, col_b = st.columns(2)
    with col_a:
        with st.container(border=True):
            st.subheader("2. Rata-rata Jam Tidur per Tingkat Stres")
            sleep_stress = df.groupby('stress_level')['sleep_hours'].mean().reset_index()
            fig2, ax2 = plt.subplots(figsize=(8, 5))
            sns.lineplot(data=sleep_stress, x='stress_level', y='sleep_hours', marker='o', color='#e74c3c', linewidth=2, ax=ax2)
            ax2.set_ylabel("Rata-rata Jam Tidur")
            ax2.set_xlabel("Tingkat Stres (1-10)")
            st.pyplot(fig2)
            
    with col_b:
        with st.container(border=True):
            st.subheader("3. Durasi Olahraga vs Detak Jantung")
            fig3, ax3 = plt.subplots(figsize=(8, 5))
            sns.scatterplot(data=df, x='workout_duration_minutes', y='heart_rate_avg', color='#3498db', alpha=0.6, ax=ax3)
            ax3.set_ylabel("Avg Heart Rate (BPM)")
            ax3.set_xlabel("Durasi (Menit)")
            st.pyplot(fig3)

    # Baris 3: Demografi & Popularitas
    col_c, col_d = st.columns(2)
    with col_c:
        with st.container(border=True):
            st.subheader("4. Distribusi Pengguna")
            fig4, (ax4a, ax4b) = plt.subplots(1, 2, figsize=(10, 4))
            sns.countplot(data=df, x='gender', palette="pastel", ax=ax4a)
            ax4a.set_title("Berdasarkan Gender")
            sns.countplot(data=df, x='age_group', palette="pastel", ax=ax4b)
            ax4b.set_title("Berdasarkan Usia")
            st.pyplot(fig4)

    with col_d:
        with st.container(border=True):
            st.subheader("5. Popularitas Jenis Olahraga")
            workout_pop = df.groupby('workout_type')['user_id'].count().reset_index().rename(columns={'user_id': 'user_count'})
            workout_pop = workout_pop.sort_values(by='user_count', ascending=False)
            fig5, ax5 = plt.subplots(figsize=(8, 4.3))
            sns.barplot(data=workout_pop, y='workout_type', x='user_count', palette="viridis", ax=ax5)
            ax5.set_xlabel("Jumlah Pengguna")
            ax5.set_ylabel("")
            st.pyplot(fig5)

    # Baris 4: Tren Mingguan (Full Width)
    with st.container(border=True):
        st.subheader("6. Rata-rata Langkah per Hari dalam Seminggu")
        daily_steps = df.groupby('day_name')['steps'].mean().reset_index()
        fig6, ax6 = plt.subplots(figsize=(15, 4))
        sns.lineplot(data=daily_steps, x='day_name', y='steps', marker='o', color='#16a085', linewidth=2.5, ax=ax6)
        ax6.set_ylabel("Rata-rata Langkah Kaki")
        ax6.set_xlabel("")
        ax6.grid(axis='y', linestyle='--', alpha=0.7)
        st.pyplot(fig6)

# ==========================================
# TAB 2: DATASET EXPLORER (Ala Kaggle)
# ==========================================
with tab2:
    st.subheader("🗃️ Eksplorasi Dataset Mentah")
    st.markdown("Lihat, cari, dan urutkan data secara langsung layaknya di platform Kaggle.")
    
    # Menampilkan tabel yang interaktif
    st.dataframe(
        df,
        use_container_width=True, 
        height=500,
        hide_index=True
    )
    
    # Tombol Download
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Data CSV (Berdasarkan Filter)",
        data=csv,
        file_name='filtered_fitness_data.csv',
        mime='text/csv',
    )

# ==========================================
# TAB 3: INSIGHTS & INFORMASI TEKS
# ==========================================
with tab3:
    st.subheader("💡 Ringkasan Analisis (Executive Summary)")
    
    with st.expander("📌 Tentang Dashboard Ini", expanded=True):
        st.write("""
        Dashboard ini dibuat untuk memvisualisasikan data gaya hidup sehat dan pola olahraga pengguna. 
        Dibangun menggunakan **Python**, **Streamlit**, **Matplotlib**, dan **Seaborn**. Semua grafik bersifat dinamis dan akan beradaptasi dengan filter yang ada di panel sebelah kiri.
        """)
        
    with st.expander("📊 Temuan Utama (Key Findings)"):
        st.write("""
        1. **Mood & Olahraga**: Terlihat ada korelasi positif antara durasi olahraga dengan perbaikan skor mood pengguna.
        2. **Manajemen Stres**: Tingkat stres yang lebih tinggi cenderung berkorelasi dengan jam tidur yang lebih berantakan.
        3. **Aktivitas Mingguan**: Terdapat tren spesifik di hari-hari tertentu (seperti akhir pekan) di mana intensitas langkah kaki meningkat atau menurun drastis.
        """)
        
    with st.info("Tips Showcase: Cobalah mengubah filter di sebelah kiri, dan tunjukkan kepada audiens bagaimana grafik dan tabel dataset di Tab 2 secara otomatis menyesuaikan diri (Real-time Analytics)."):
        pass

# Footer premium
st.markdown("---")
st.markdown("<p style='text-align: center; color: grey;'>© 2026 Fitness Analytics Pro Dashboard | Universitas Ary Ginanjar</p>", unsafe_allow_html=True)