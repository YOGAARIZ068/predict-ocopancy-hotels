import os
import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

# 1. Load dataset
df = pd.read_csv("data/hotel_bookings.csv")

# 2. Pilih fitur yang relevan untuk input form web
categorical_features = [
    "hotel",
    "arrival_date_month",
    "meal",
    "market_segment",
    "deposit_type",
]

numerical_features = [
    "lead_time",
    "stays_in_weekend_nights",
    "stays_in_week_nights",
    "adults",
    "children",
    "adr",
    "total_of_special_requests",
]

features = categorical_features + numerical_features
target = "is_canceled"

# 3. Pembersihan data dasar (Data Cleaning)
df = df[features + [target]].copy()
df["children"] = df["children"].fillna(0)
df = df[(df["adults"] + df["children"]) > 0]
df = df[df["adr"] >= 0]

# Opsional: Jika masih MemoryError di laptop dengan RAM terbatas,
# hapus tanda pagar (#) pada baris di bawah ini untuk membatasi max 60.000 baris:
# if len(df) > 60000:
#     df = df.sample(n=60000, random_state=42)

X = df[features]
y = df[target]

# 4. Bagi data Latih (80%) dan data Uji (20%)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# 5. Pipeline Preprocessing
numeric_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="median"))
])

categorical_transformer = Pipeline(steps=[
    ("imputer", SimpleImputer(strategy="most_frequent")),
    ("onehot", OneHotEncoder(handle_unknown="ignore"))
])

preprocessor = ColumnTransformer(
    transformers=[
        ("num", numeric_transformer, numerical_features),
        ("cat", categorical_transformer, categorical_features),
    ]
)

# 6. Random Forest yang hemat memori
model_pipeline = Pipeline(steps=[
    ("preprocessor", preprocessor),
    ("classifier", RandomForestClassifier(
        n_estimators=100,
        max_depth=15,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=2
    ))
])

print("Sedang melatih model... Mohon tunggu sebentar.")
model_pipeline.fit(X_train, y_train)

# 7. Evaluasi hasil
y_pred = model_pipeline.predict(X_test)
acc = accuracy_score(y_test, y_pred)
print(f"\nAkurasi Model: {acc:.2%}")
print("\nLaporan Klasifikasi:")
print(classification_report(y_test, y_pred))

# 8. Simpan model dengan kompresi
os.makedirs("model", exist_ok=True)
joblib.dump(model_pipeline, "model/hotel_model.joblib", compress=3)
print("Model berhasil disimpan ke model/hotel_model.joblib")
