import sys
import sqlite3
import json
from foundry_local_sdk import Configuration, FoundryLocalManager

# 1. SDK'yı Başlat
config = Configuration(app_name="MicrosoftApp")
FoundryLocalManager.initialize(config)
manager = FoundryLocalManager.instance

model_id = "Phi-3.5-mini-instruct-generic-cpu:2"

# 2. Modeli Al ve Yükle
all_models = manager.catalog.list_models()
target_model = next((m for m in all_models if m.id == model_id), None)

if not target_model:
    print("❌ Model bulunamadı!")
    sys.exit()

print("Model RAM'e yükleniyor...")
target_model.load()
print("✅ Model RAM'e yüklendi!")

# 3. Chat İstemcisini Al
client = target_model.get_chat_client()

def get_context_from_db(db_path="rag_database.db"):
    """Veritabanındaki document_chunks tablosundan bilgileri çeker."""
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Tablodan 'content' sütunundaki tüm metinleri çek
        cursor.execute("SELECT content FROM document_chunks")
        rows = cursor.fetchall()
        conn.close()
        
        # Parçaları tek metin bloğuna dönüştür
        context_text = "\n---\n".join([row[0] for row in rows])
        return context_text
    except Exception as e:
        print(f"⚠️ Veritabanı okunurken hata oluştu: {e}")
        return ""

# Veritabanından bağlamı çek
context = get_context_from_db()
print(f"DEBUG - Veritabanından okunan metin uzunluğu: {len(context)} karakter")
print(f"DEBUG - Okunan ilk 100 karakter: {context[:100]}")

print("\n==================================================")
print("  YEREL RAG ASİSTANINA HOŞ GELDİNİZ")
print("  (Çıkmak için 'q' veya 'exit' yazabilirsiniz)")
print("==================================================\n")

# 4. Kesintisiz Soru-Cevap Döngüsü
while True:
    user_query = input("\nSoru Sorun > ")
    
    # Çıkış kontrolü
    if user_query.strip().lower() in ['q', 'exit', 'cikis']:
        print("Asistan kapatılıyor. İyi çalışmalar!")
        break
        
    if not user_query.strip():
        continue

    # RAG İstem (Prompt) Tasarımı
 # GÜNCELLENMİŞ VE SERTLEŞTİRİLMİŞ PROMPT
    prompt = f"""You are a strict technical Q&A assistant. 

CRITICAL INSTRUCTIONS:
1. Answer the question ONLY using the provided CONTEXT below.
2. RAG stands for 'Retrieval-Augmented Generation'. Do NOT translate RAG to words like 'rag', 'cloth', or 'yaprak'.
3. Respond in TURKISH language.
4. If the exact answer is NOT in the CONTEXT, reply EXACTLY with: 'Bu konu hakkında verilen belgelerde bilgi bulunmamaktadır.'

CONTEXT:
{context}

USER QUESTION:
{user_query}
"""

    messages = [{"role": "user", "content": prompt}]
    
    print("\n[Yanıt Üretiliyor...]")
    response = client.complete_chat(messages)

    print("\n--- Model Yanıtı ---")
    try:
        print(response.choices[0].message.content)
    except AttributeError:
        print(response)