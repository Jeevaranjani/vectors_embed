import pandas as pd
import json
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from db_connection import get_connection


model = SentenceTransformer("all-MiniLM-L6-v2")


def classify_match(score):
    if score >= 0.85:
        return "EXISTS"
    elif score >= 0.70:
        return "PROBABLE_MATCH"
    else:
        return "NOT_FOUND"

#load embedding mysql
def load_db_embeddings():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("""
        SELECT medicine_name, embedding
        FROM medicine_embeddings
    """)
    rows = cursor.fetchall()

    cursor.close()
    conn.close()

    names = []
    vectors = []

    for row in rows:
        names.append(row["medicine_name"])
        vectors.append(json.loads(row["embedding"]))

    return names, np.array(vectors)

# Main process
def check_medicines_from_excel(input_excel, output_excel):
    df = pd.read_excel(input_excel)

    db_names, db_vectors = load_db_embeddings()

    results = []

    for medicine in df["medicine_name"]:
        query_vector = model.encode(medicine).reshape(1, -1)

        similarities = cosine_similarity(query_vector, db_vectors)[0]

        best_idx = np.argmax(similarities)
        best_score = similarities[best_idx]
        best_match = db_names[best_idx]

        decision = classify_match(best_score)

        results.append({
            "input_medicine": medicine,
            "best_match": best_match,
            "similarity_score": round(float(best_score), 3),
            "decision": decision
        })

    result_df = pd.DataFrame(results)
    result_df.to_excel(output_excel, index=False)

    print("Existence check completed. Output saved.")


if __name__ == "__main__":
    check_medicines_from_excel(
        input_excel="incoming_medicines.xlsx",
        output_excel="medicine_existence_result.xlsx"
    )

