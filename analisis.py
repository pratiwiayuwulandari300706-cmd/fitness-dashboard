import pandas as pd

# function utk menyimpan data aktivitas harian
def create_daily_activity_df(df):
    daily_activity_df = df.resample(rule='D', on='date').agg({
        "user_id": "nunique",
        "calories_burned": "sum"
    })
    daily_activity_df = daily_activity_df.reset_index()
    daily_activity_df.rename(columns={
        "user_id": "user_count",
        "calories_burned": "total_calories"
    }, inplace=True)
    return daily_activity_df

# function utk menyimpan total kalori per jenis workout (pengganti performa produk)
def create_sum_workout_df(df):
    sum_workout_df = df.groupby("workout_type").calories_burned.sum().sort_values(ascending=False).reset_index()
    return sum_workout_df

# function utk menyimpan data bygender
def create_bygender_df(df):
    bygender_df = df.groupby(by="gender").user_id.nunique().reset_index()
    bygender_df.rename(columns={
        "user_id": "customer_count"
    }, inplace=True)
    return bygender_df

# function utk menyimpan data byage
def create_byage_df(df):
    byage_df = df.groupby(by="age_group").user_id.nunique().reset_index()
    byage_df.rename(columns={
        "user_id": "customer_count"
    }, inplace=True)
    byage_df['age_group'] = pd.Categorical(byage_df['age_group'], ["Youth", "Adults", "Seniors"])
    return byage_df

# function utk menyimpan data bymood (pengganti state)
def create_bymood_df(df):
    bymood_df = df.groupby(by="mood").user_id.nunique().reset_index()
    bymood_df.rename(columns={
        "user_id": "customer_count"
    }, inplace=True)
    return bymood_df

# function utk menghasilkan rfm berbasis aktivitas fitness
def create_rfm_df(df):
    rfm_df = df.groupby(by="user_id", as_index=False).agg({
        "date": "max",              # mengambil tanggal order terakhir
        "gender": "count",          # menghitung frekuensi aktivitas (jumlah baris)
        "calories_burned": "sum"    # menghitung total kalori (monetary)
    })
    rfm_df.columns = ["user_id", "max_order_timestamp", "frequency", "monetary"]
    rfm_df["max_order_timestamp"] = rfm_df["max_order_timestamp"].dt.date
    recent_date = df["date"].dt.date.max()
    rfm_df["recency"] = rfm_df["max_order_timestamp"].apply(lambda x: (recent_date - x).days)
    rfm_df.drop("max_order_timestamp", axis=1, inplace=True)
    return rfm_df