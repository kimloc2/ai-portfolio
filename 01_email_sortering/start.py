import os
import psycopg2
from dotenv import load_dotenv
from google import genai

load_dotenv()
ai_klient = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

db_forbindelse = psycopg2.connect(
    host="localhost", port="5433", database="postgres",
    user="postgres", password="1234"
)
db_markoer = db_forbindelse.cursor()

db_markoer.execute("""
    CREATE TABLE IF NOT EXISTS sorterede_mails (
        id SERIAL PRIMARY KEY,
        mail_tekst TEXT,
        kategori VARCHAR(50)
    )
""")

test_mail = "Emne: Din ordre #1402943 er på vej. Vi har pakket din pakke."
instruks = f"Kategoriser denne mail med ét ord (Ordre, Job eller Aftale): {test_mail}"
ai_svar = ai_klient.models.generate_content(model="gemini-2.5-flash", contents=instruks)
fundet_kategori = ai_svar.text.strip()

db_markoer.execute(
    "INSERT INTO sorterede_mails (mail_tekst, kategori) VALUES (%s, %s)",
    (test_mail, fundet_kategori)
)
db_forbindelse.commit()
db_markoer.close()
db_forbindelse.close()

print("Succes! Mailen blev kategoriseret som:", fundet_kategori)
