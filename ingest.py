import sqlite3
import json
import sys
from foundry_local_sdk import Configuration, FoundryLocalManager

print("1. SDK ve Model Hazırlanıyor...")
config = Configuration(app_name="MicrosoftApp")
FoundryLocalManager.initialize(config)
manager = FoundryLocalManager.instance

model_id = "Phi-3.5-mini-instruct-generic-cpu:2"
target_model = next((m for m in manager.catalog.list_models() if m.id == model_id), None)

if not target_model:
    print("❌ Model bulunamadı!")
    sys.exit()

if not target_model.is_loaded:
    target_model.load()

# Embedding İstemcisini Al
embed_client = target_model.get_embedding_client()

# 2. SQLite Veritabanı Tablosunu Oluştur
conn = sqlite3.connect("rag_database.db")
cursor = conn.cursor()
cursor.execute("""
    CREATE TABLE IF NOT EXISTS document_chunks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL,
        embedding TEXT NOT NULL
    )
""")

# 3. Dokümanı Okuve Parçala (Chunking)
try:
    with open("knowledge.txt", "r", encoding="utf-8") as f:
        text = f.read()
except FileNotFoundError:
    print("❌ 'knowledge.txt' dosyası bulunamadı!")
    sys.exit()

chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
print(f"2. {len(chunks)} adet metin parçası (chunk) işleniyor...")

# 4. Embedding Üretip SQLite'a Kaydet
for chunk in chunks:
    try:
        # Metni vektörleştir
        emb_res = embed_client.embed(chunk)
        # Yanıt nesnesinden vektör dizisini al
        vector = getattr(emb_res, 'embedding', emb_res)
        if hasattr(vector, 'data'):
            vector = vector.data[0].embedding

        cursor.execute(
            "INSERT INTO document_chunks (content, embedding) VALUES (?, ?)",
            (chunk, json.dumps(vector))
        )
    except Exception as e:
        print(f"⚠️ Parça işlenirken hata oluştu: {e}")

conn.commit()
conn.close()
print("✅ Veriler ve vektörler 'rag_database.db' dosyasına başarıyla kaydedildi!")