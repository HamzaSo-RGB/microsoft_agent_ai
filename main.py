import sys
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

prompt = "Merhaba! Sen kimsin ve bana nasıl yardımcı olabilirsin?"
print(f"\n--- İstem: {prompt} ---\n")

# 4. Çıkarımı Doğru Formatla (Dict) Yap
messages = [{"role": "user", "content": prompt}]
response = client.complete_chat(messages)

print("--- Model Yanıtı ---")
# Yanıt OpenAI standartlarında döneceği için mesaj içeriğini alıyoruz
try:
    print(response.choices[0].message.content)
except AttributeError:
    # Eğer doğrudan string veya farklı bir nesne dönerse ham halini bas
    print(response)