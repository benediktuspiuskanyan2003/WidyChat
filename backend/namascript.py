import chromadb

client = chromadb.HttpClient(
    ssl=True,
    host='api.trychroma.com',
    tenant='83bf0cde-24c7-4057-984a-9caaf9ddc481',
    database='widychatbot_collection',
    headers={
        'x-chroma-token': 'ck-9XsppFjgfWhcUAGUP65Hk85uXEHm4ySg3SC7mwCBXGrg'
    }
)

collection = client.get_or_create_collection(name='widychatbot_collection')
collection.add(
    documents=["dummy document"],
    metadatas=[{"source": "dummy"}],
    ids=["dummy1"]
)
print("Berhasil upload data dummy ke Chroma Cloud!")