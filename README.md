# 🤖 AI News Summarizer

AI News Summarizer is an AI-powered Python tool that automatically scrapes the latest news articles from BBC News via RSS feed and generates concise summaries using Hugging Face Transformers. With a sleek Streamlit interface, you can search articles by keyword and download your results as a CSV file.

---

## 🚀 Features

- 🔎 **Scrape BBC News Automatically:** Fetches the latest articles using BBC's RSS feed.  
- ✂️ **AI-Powered Summarization:** Summarizes long articles into short, easy-to-read summaries.  
- 🗝️ **Keyword Search:** Filter news by keyword to find what matters to you.  
- 📥 **Download as CSV:** Export your selected news and summaries as a CSV file.  
- 💡 **Simple UI:** Intuitive Streamlit frontend for seamless interaction.  

---

## 🗂️ Project Structure

├── app.py # Streamlit app
├── scraper.py # News scraper logic
├── ai_model.py # AI summarizer logic
├── requirements.txt # Python dependencies
├── Result.png # Updated app screenshot
└── data/ # Data output/storage folder


---

## ⚡ Installation & Setup

Follow these steps to set up AI News Summarizer on your local machine:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sangu111/ai-news-summarizer.git
   cd ai-news-summarizer

2. **Create a virtual environment:**
    python -m venv venv

3. **Activate the virtual environment:**
On Windows:
    venv\Scripts\activate
On macOS/Linux:
   source venv/bin/activate

4. **Install dependencies:**
   pip install -r requirements.txt

5. **Run the Streamlit app:**
    streamlit run app.py


---

## 🧩 Example Workflow
```markdown
## 📝 Example Workflow

# 🤖 AI News Summarizer

A clean, easy-to-use Streamlit app that automatically scrapes the latest BBC News articles (via RSS), summarizes them with a Hugging Face DistilBART model, and lets users search, view, and download summarized results.

---

## 🚀 Features

- 🔎 Scrapes the latest BBC News articles automatically using RSS feeds
- ✂️ Generates concise, human-readable summaries with a DistilBART transformer
- 🗝️ Keyword search to filter articles of interest
- 📥 Export summarized results as a CSV file
- 🖥️ Streamlit UI for quick browsing and interaction

---

## 🗂️ Project structure

Top-level files and folders you'll interact with:

- `app.py` — Streamlit application (UI + interaction)
- `scraper.py` — BBC RSS scraping and article fetching logic
- `ai_model.py` — Hugging Face model loading and summarization utilities
- `requirements.txt` — Python dependencies used by the project
- `Result.png` — Screenshot of the app UI (updated)
- `data/` — CSV output and any persisted data (e.g., `news.csv`)

---

## ⚡ Installation & setup

Follow these steps to get the app running locally. Commands are shown in bash-style code blocks.

1. Clone the repository and change into the project directory

```bash
git clone https://github.com/Sangu111/ai-news-summarizer.git
cd ai-news-summarizer
```

2. Create a virtual environment

```bash
python -m venv venv
```

3. Activate the virtual environment

On Windows (PowerShell):

```bash
.\venv\Scripts\Activate.ps1
```

On Windows (CMD):

```bash
venv\Scripts\activate
```

On macOS / Linux:

```bash
source venv/bin/activate
```

4. Install dependencies

```bash
pip install -r requirements.txt
```

5. Run the Streamlit app

```bash
streamlit run app.py
```

Notes:

- If you see errors loading the Hugging Face model, make sure you have a working internet connection and sufficient disk space for model weights.
- For reproducible environments, pin versions in `requirements.txt` (this repo already includes a `requirements.txt`).

---

## 🧭 Example workflow (how to use the app)

1. Start the app with `streamlit run app.py` and open the provided localhost URL in your browser.
2. Optionally enter a keyword to filter articles (e.g., "climate", "economy"). Leave blank to fetch all recent items.
3. Click "Fetch" (or the app's button) to retrieve the latest BBC RSS items. The app will display titles, source links, and model-generated summaries.
4. Review summaries in the UI. Use pagination or scrolling to browse results.
5. To save results, click the "Download CSV" button. The CSV will be saved to your local machine and/or `data/news.csv` depending on the app settings.

---

## 🖼️ Screenshot

Updated UI screenshot:

![App screenshot](Result.png)

---

## 🧰 Tech stack

- Python 3.10+ (or 3.8+)
- Streamlit — UI
- Requests / feedparser — RSS scraping (see `scraper.py`)
- Hugging Face Transformers — DistilBART summarization model (via `ai_model.py`)
- Pandas — CSV handling and data frames

---

## 🤝 Contributing

Contributions are welcome — thank you! Suggested flow:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-improvement`
3. Make changes and add tests where appropriate
4. Commit and push: `git push origin feature/my-improvement`
5. Open a Pull Request describing the change

Please keep changes small and focused. If you plan a larger change, open an issue first to discuss.

---

## 📄 License

This project is released under the MIT License — see the `LICENSE` file for details.

Copyright (c) 2025 Sangamesh Pattanashetti

---

## ✨ Final note

This project demonstrates how modern NLP and summarization techniques can help reduce information overload by turning long-form news into concise, actionable summaries.
