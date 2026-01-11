import pandas as pd
from db_connection import get_connection

# Read Excel file
df = pd.read_excel("medicine_master_200.xlsx")

print("Total rows in Excel:", len(df))


conn = get_connection()
cursor = conn.cursor()

insert_query = """
INSERT INTO medicines (medicine_id, medicine_name, salt_name)
VALUES (%s, %s, %s)
"""

for _, row in df.iterrows():
    cursor.execute(
        insert_query,
        (
            int(row["medicine_id"]),
            row["medicine_name"],
            row["salt_name"]
        )
    )

conn.commit()
cursor.close()
conn.close()

print("Medicines inserted successfully")



