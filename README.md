# 🥀 Wingman AI

> AI-powered dating intelligence for better conversations, smarter decisions, and better next moves.

Wingman AI is a modular dating-intelligence app. It reads a conversation screenshot, pulls out the text with OCR, measures the signals in the chat (warmth, reciprocity, engagement, flirt energy, message energy), retrieves relevant guidance from a local knowledge base, and turns all of that into a clear next move.

Instead of judging a conversation from one message, Wingman looks at the **pattern** of the whole chat.

The project combines **OCR, NLP, TF-IDF retrieval, cosine similarity, decision support, reply strategies, date planning, and SQLite-based history** in one application with a Streamlit interface and a FastAPI backend.

Built collaboratively by **Aasveer Singh & Akshita Sharda**.

---

## 🏠 The Conversation Lab

Every page shares the same "lab" look: a wall background, a leather sidebar, folder cards and dark glass panels. The W logo in the sidebar always takes you back to Home.

![Wingman AI Home](docs/screens/home.png)

---

## ✨ Features

| Feature | What it does |
| --- | --- |
| 📸 **Screenshot Intelligence** | Upload a chat screenshot. OCR reads the conversation and Wingman analyses it. |
| 🧠 **Conversation DNA** | Scores warmth, reciprocity, engagement, flirt energy and message energy. |
| 🎯 **Decision Mode** | Describe a situation ("Should I text?") and get a structured call with the evidence behind it. |
| ✍️ **Reply Lab** | Reply strategies that fit the tone and context of the chat. |
| 🥂 **Date Ideas** | Date plans based on vibe, budget, activity, time and objective, with seasonal ideas. |
| 🧭 **Dating Intelligence** | Guidance and relationship advice from the local knowledge base. |
| ❤️ **Saved** and 🕘 **History** | Keep the replies you like and look back at past analyses (stored locally in SQLite). |
| ⚡ **FastAPI backend** | `/analyze` and `/analyze-screenshot` endpoints, plus `/health`. |

---

## 📸 Product Tour

### Screenshot Intelligence

Upload a conversation screenshot. Wingman crops the chat area, cleans the OCR text and analyses the interaction.

![Screenshot Intelligence](docs/screens/screenshot_intelligence.png)

After the scan you get a signal overview (confidence, decision, vibe, archetype), an executive interpretation and the Conversation DNA scores.

![Analysis result](docs/screens/analysis_result.png)

---

### Decision Mode

Turn a situation into a next step instead of just asking "what should I say?".

![Decision Mode](docs/screens/decision_mode.png)

The result shows Wingman's call, the confidence, the current vibe and the evidence stack behind the decision.

![Decision result](docs/screens/decision_result.png)

---

### Reply Lab

![Reply Lab](docs/screens/reply_lab.png)

---

### Date Ideas

![Date Ideas](docs/screens/date_ideas.png)

---

### Dating Intelligence

![Dating Intelligence](docs/screens/dating_intelligence.png)

---

### How It Works

![How It Works](docs/screens/how_it_works.png)

---

## 🧠 How Wingman Works

Wingman is built around one idea:

> **Read patterns, not single messages.**

```text
Conversation Screenshot
        ↓
       OCR
        ↓
  Text Extraction
        ↓
NLP Signal Analysis
        ↓
 Conversation DNA
        ↓
 Local Knowledge Retrieval (TF-IDF + cosine similarity)
        ↓
  Decision Analysis
        ↓
 Recommended Next Move
```

A few details worth knowing:

- **Chat-pane cropping.** For desktop screenshots (WhatsApp Web / Desktop style), Wingman finds the divider between the chat list and the conversation and reads only the conversation side.
- **Stretched words.** Words like `looove`, `youuu` and `babbbbyyyy` are normalised, so warm messages are recognised as warm.
- **Playful vs. refusal.** A playful "Nooo" is not treated as a refusal.
- **Honest limits.** Wingman cannot know another person's private thoughts, and it says so. It works from visible patterns of consistency, reciprocity and effort.

---

## 🧱 Tech Stack

- **Interface:** Streamlit
- **Backend:** FastAPI + Uvicorn
- **OCR:** Tesseract through `pytesseract` and Pillow
- **Retrieval:** TF-IDF and cosine similarity (scikit-learn), running locally
- **Storage:** SQLite
- **Tests:** pytest

---

## 🚀 Run It Locally

**Requirements:** Python 3.10+ and [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed.

```bash
# 1. create and activate a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 2. install dependencies
pip install -r requirements.txt

# 3. start the app
streamlit run app.py
```

On Windows you can also double-click `run_wingman.bat`. The app opens at http://localhost:8501.

Wingman looks for Tesseract in the default Windows install folder. If yours is elsewhere, point to it with an environment variable:

```powershell
$env:TESSERACT_CMD = "C:\Program Files\Tesseract-OCR\tesseract.exe"
```

**Optional – run the API:**

```bash
uvicorn api:app --reload
```

- `GET /health`
- `POST /analyze` (text)
- `POST /analyze-screenshot` (image upload)

---

## 🧪 Tests

```bash
pip install -r requirements-dev.txt
pytest
```

The tests cover the analysis engine, the OCR text cleaner and the edge cases (stretched words, playful refusals, and more).

---

## 🗂️ Project Structure

```text
app.py              Streamlit entry point, sidebar and navigation
api.py              FastAPI backend
pages/              Home, Screenshot, Reply Lab, Date Ideas, Dating Intelligence,
                    Decision Mode, Saved, History, Settings, How It Works
core/               Analysis (coach), OCR, RAG, date engine, safety, database, UI
assets/             Images and fonts used by the interface
docs/screens/       Screenshots used in this README
tests/              pytest suite
knowledge_base.json Local guidance used for retrieval
```

---

## 🔒 Privacy and Safety

- Analysis and retrieval run **locally**. Nothing is sent to a third-party AI service.
- History and saved replies are stored in a local SQLite file.
- Wingman gives guidance, not certainty. See [SECURITY.md](SECURITY.md) for reporting vulnerabilities.

---

## 👥 Authors

- **Aasveer Singh**: [GitHub](https://github.com/singhaasveer-lab) · [LinkedIn](https://linkedin.com/in/aasveer-singh)
- **Akshita Sharda**
