
from app.services.semantic_matching import (
    cosine_similarity,
    compare_texts,
)


# Test 1: Test cosine similarity directly
vector_a = [1.0, 0.0, 0.0]
vector_b = [1.0, 0.0, 0.0]

score = cosine_similarity(vector_a, vector_b)

print("========== COSINE SIMILARITY TEST ==========")
print("Identical vectors:", score)


# Test 2: Test semantic similarity using Gemini
text_a = "Backend API Development using Node.js"
text_b = "Building server-side applications with JavaScript"

score = compare_texts(text_a, text_b)

print("\n========== SEMANTIC MATCHING TEST ==========")
print("Text A:", text_a)
print("Text B:", text_b)
print(f"Similarity Score: {score:.4f}")
print(f"Similarity Percentage: {score * 100:.2f}%")
