from foundry_local_sdk import Configuration, FoundryLocalManager

config = Configuration(app_name="MicrosoftApp")
FoundryLocalManager.initialize(config)
manager = FoundryLocalManager.instance

model_id = "Phi-3.5-mini-instruct-generic-cpu:2"
target_model = next((m for m in manager.catalog.list_models() if m.id == model_id), None)

if not target_model.is_loaded:
    target_model.load()

embed_client = target_model.get_embedding_client()
print("EmbeddingClient Metotları:")
print([m for m in dir(embed_client) if not m.startswith("_")])