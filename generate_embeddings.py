from sentence_transformers import SentenceTransformer
import json
from db_connection import get_connection


model = SentenceTransformer("all-MiniLM-L6-v2")


conn = get_connection()
cursor = conn.cursor(dictionary=True)


cursor.execute("SELECT medicine_id, medicine_name FROM medicines")
rows = cursor.fetchall()

print("Total medicines:", len(rows))

insert_query = """
INSERT INTO medicine_embeddings (medicine_id, medicine_name, embedding)
VALUES (%s, %s, %s)
"""

for row in rows:
    vector = model.encode(row["medicine_name"]).tolist()

    cursor.execute(
        insert_query,
        (
            row["medicine_id"],
            row["medicine_name"],
            json.dumps(vector)
        )
    )

conn.commit()
cursor.close()
conn.close()

print("Embeddings generated and stored successfully")













