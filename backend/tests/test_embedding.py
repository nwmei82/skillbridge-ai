
from app.services.embedding_service import generate_embedding


text = "Backend API Development using Node.js and Express"

embedding = generate_embedding(text)

print("Embedding generated successfully!")
print("Vector dimensions:", len(embedding))
print("First 5 values:", embedding[:5])
