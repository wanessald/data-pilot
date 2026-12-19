import os
import pandas as pd


# 1. Extração (Extract / Data Ingestion)

df = pd.read_csv("data/sales.csv")

print("--- Diagnóstico Inicial ---")
print(df.head())
print(df.shape)
print(df.dtypes)
print("-"*30)


# 2. Transformação (Transform / Data prep)

df["data"] = pd.to_datetime(df["data"], errors="coerce")
df = df.dropna(subset=["data", "preco_unitario"])
df["mes"] = df["data"].dt.to_period("M").astype(str)
df["categoria"] = df["categoria"].str.strip().str.capitalize()
df["status"] = df["status"].str.strip().str.lower()
df = df.drop_duplicates()
df["receita"] = df["quantidade"] * df["preco_unitario"]

print("\n--- Diagnóstico Pós-Limpeza ---")
print(f"Shape: {df.shape}")
print("Nulos por coluna:\n", df.isna().sum())
print("Categorias:", sorted(df["categoria"].unique()))
print("Status:", sorted(df["status"].unique()))
print("-" * 30)


# 3. Carregamento (Load / Data Export)

os.makedirs("data_processed", exist_ok=True)
df.to_csv("data_processed/sales_clean.csv", index=False, decimal=",", sep=";")
print("\n[Sucesso] O dado limpo foi salvo em 'data_processed/sales_clean.csv'")
