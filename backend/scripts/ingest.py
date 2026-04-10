import os
import json
import sys
import requests
import time
from tqdm import tqdm
from openai import OpenAI
from google import genai

# Fix path to allow importing from backend/
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pinecone_utils import get_index

# Config
STATE_FILE = "ingest_progress.json"
# Using OpenBible's structured KJV
BIBLE_URL = (
    "https://raw.githubusercontent.com/churchstudio-org/openbible/main/KJV/bible.json"
)
BATCH_SIZE = 15

# Standard Bible Books Mapping (Required for the 3D array format)
BIBLE_BOOKS = [
    "Genesis",
    "Exodus",
    "Leviticus",
    "Numbers",
    "Deuteronomy",
    "Joshua",
    "Judges",
    "Ruth",
    "1 Samuel",
    "2 Samuel",
    "1 Kings",
    "2 Kings",
    "1 Chronicles",
    "2 Chronicles",
    "Ezra",
    "Nehemiah",
    "Esther",
    "Job",
    "Psalms",
    "Proverbs",
    "Ecclesiastes",
    "Song of Solomon",
    "Isaiah",
    "Jeremiah",
    "Lamentations",
    "Ezekiel",
    "Daniel",
    "Hosea",
    "Joel",
    "Amos",
    "Obadiah",
    "Jonah",
    "Micah",
    "Nahum",
    "Habakkuk",
    "Zephaniah",
    "Haggai",
    "Zechariah",
    "Malachi",
    "Matthew",
    "Mark",
    "Luke",
    "John",
    "Acts",
    "Romans",
    "1 Corinthians",
    "2 Corinthians",
    "Galatians",
    "Ephesians",
    "Philippians",
    "Colossians",
    "1 Thessalonians",
    "2 Thessalonians",
    "1 Timothy",
    "2 Timothy",
    "Titus",
    "Philemon",
    "Hebrews",
    "James",
    "1 Peter",
    "2 Peter",
    "1 John",
    "2 John",
    "3 John",
    "Jude",
    "Revelation",
]

client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))
genai_client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))
index = get_index()


def get_batch_embeddings(texts):
    res = client.embeddings.create(input=texts, model="text-embedding-3-small")
    return [d.embedding for d in res.data]


def get_batch_keywords(texts):
    prompt = (
        "Act as a biblical scholar and plain-language communicator. For each verse below, "
        "provide exactly 3 specific thematic keywords that a normal person would understand. \n"
        "RULES:\n"
        "1. Avoid jargon: Use 'The Future' (not 'Eschatology'), 'Sacrifice' (not 'Propitiation'), 'Guidance' (not 'Providence').\n"
        "2. Avoid generic filler: No 'God', 'Bible', 'Verse', or 'Lord'.\n"
        "3. Focus on high-impact, relatable concepts: e.g., 'Forgiveness', 'New Beginnings', 'Inner Peace', 'Anxiety'.\n"
        "4. Format: Numbered list matching the input.\n\n"
        "EXAMPLE:\n"
        "Input: 'The LORD is my shepherd; I shall not want.'\n"
        "Output: Protection, Contentment, God's Care\n\n"
        "VERSES TO PROCESS:\n"
        + "\n".join([f"{i + 1}. {t}" for i, t in enumerate(texts)])
    )
    try:
        # Standard OpenAI SDK call for GPT-5.4-nano
        response = client.chat.completions.create(
            model="gpt-5.4-nano",
            messages=[{"role": "user", "content": prompt}],
            temperature=0
        )
        content = response.choices[0].message.content.strip()
        lines = [
            line.split(". ", 1)[-1] if ". " in line else line
            for line in content.split("\n")
            if line.strip()
        ]
        return [l.split(",") for l in lines][:len(texts)]
    except Exception as e:
        tqdm.write(f"OpenAI Error: {e}")
        return [["theology"]] * len(texts)

def ingest():
    tqdm.write(f"Fetching Bible from {BIBLE_URL}...")
    response = requests.get(BIBLE_URL)
    response.raise_for_status()
    bible_data = response.json()  # Structure: [book][chapter][verse]

    # Flatten for easier batching and resume
    all_verses = []
    for b_idx, book in enumerate(bible_data):
        book_name = (
            BIBLE_BOOKS[b_idx] if b_idx < len(BIBLE_BOOKS) else f"Book_{b_idx + 1}"
        )
        for c_idx, chapter in enumerate(book):
            for v_idx, verse_text in enumerate(chapter):
                all_verses.append(
                    {
                        "id": f"KJV-{book_name}-{c_idx + 1}-{v_idx + 1}",
                        "book": book_name,
                        "chapter": c_idx + 1,
                        "verse": v_idx + 1,
                        "text": verse_text,
                    }
                )

    start_idx = 0
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r") as f:
            start_idx = json.load(f).get("index", 0)

    for i in tqdm(range(start_idx, len(all_verses), BATCH_SIZE), desc="Ingesting"):
        time.sleep(0.5)
        batch = all_verses[i : i + BATCH_SIZE]
        texts = [v["text"] for v in batch]

        tqdm.write(f"--- Batch {i // BATCH_SIZE + 1} ({i}-{i + len(batch)}) ---")
        keywords_list = get_batch_keywords(texts)
        embeddings = get_batch_embeddings(texts)

        vectors = []
        for idx, item in enumerate(batch):
            k_list = keywords_list[idx] if idx < len(keywords_list) else ["scripture"]
            vectors.append(
                {
                    "id": item["id"],
                    "values": embeddings[idx],
                    "metadata": {**item, "keywords": [k.strip() for k in k_list]},
                }
            )

        index.upsert(vectors=vectors)
        with open(STATE_FILE, "w") as f:
            json.dump({"index": i + BATCH_SIZE}, f)

    if os.path.exists(STATE_FILE):
        os.remove(STATE_FILE)
    tqdm.write("Ingestion complete.")


if __name__ == "__main__":
    ingest()
