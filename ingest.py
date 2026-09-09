import sqlite3
import sys

# SQLite Veritabanı ve Metin Yükleme
conn = sqlite3.connect("rag_database.db")
cursor = conn.cursor()

# Tabloyu sıfırla ve yeniden oluştur
cursor.execute("DROP TABLE IF EXISTS document_chunks")
cursor.execute("""
    CREATE TABLE document_chunks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        content TEXT NOT NULL
    )
""")

try:
    with open("knowledge.txt", "r", encoding="utf-8") as f:
        text = f.read()
except FileNotFoundError:
    print("❌ 'knowledge.txt' dosyası bulunamadı!")
    sys.exit()

# Paragrafları böl
chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
print(f"2. {len(chunks)} adet metin parçası (chunk) veritabanına ekleniyor...")

for chunk in chunks:
    cursor.execute(
        "INSERT INTO document_chunks (content) VALUES (?)", (chunk,)
    )
    print(f"   [+] Eklendi: {chunk[:40]}...")

conn.commit()
conn.close()
print("✅ Veritabanı başarıyla dolduruldu!")