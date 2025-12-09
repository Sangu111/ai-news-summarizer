
# AI News Summarizer

AI News Summarizer is an AI-powered web application that fetches news from multiple RSS sources and produces concise, human-readable summaries using Hugging Face Transformer models. The app is built with Python and Streamlit, featuring a modern UI with estimated reading times and text-to-speech capabilities.

## ✨ Features

### Core Features
- **Multi-source RSS scraping** — Fetches articles from BBC News, India Today, NDTV, and The Hindu
- **Keyword search & filtering** — Search by keyword (matches title and content)
- **Category-based filtering** — Politics, Sports, Technology, Business, India, World
- **AI-powered summarization** — Hugging Face Transformer models (distilbart-cnn-12-6)
- **Multiple summary lengths** — Short, Medium, Long options
- **CSV export** — Download summarized results as CSV

### New Features 🎉
- **⏱️ Estimated Reading Time** — Automatically calculates reading time (in minutes) for each summary based on 200 words per minute
- **🔊 Text-to-Speech (TTS)** — "Listen to Summary" button for each article; uses Google Text-to-Speech to generate audio that plays directly in the browser

### UI/UX
- Clean card-based Streamlit interface with modern CSS styling
- WhatsApp share button for quick article distribution
- Responsive design for desktop and mobile
- Light-themed, professional appearance

## Tech Stack

- **Python 3.8+**
- **Streamlit** — Web app framework
- **feedparser** — RSS feed parsing
- **transformers** (Hugging Face) — AI summarization
- **gTTS** — Google Text-to-Speech
- **pandas** — Data handling
- **BeautifulSoup4** — HTML parsing

## Project Structure

Keep only these files and folders when pushing to GitHub:

```
ai-news-scraper/
├── app.py               # Main Streamlit app (UI + orchestration)
├── scraper.py           # RSS scraping utilities
├── ai_model.py          # Summarization model loader and helper
├── requirements.txt     # Python dependencies
├── README.md            # This file
├── data/                # (optional) output or temp data
└── logos/               # (optional) image files only
```

> Note: Virtual environments (`.venv/`), editor folders (`.vscode/`, `.idea/`), `__pycache__/`, and test scripts should be excluded from the repository.

## Installation

### 1. Clone the repository

```powershell
git clone https://github.com/Sangu111/ai-news-summarizer.git
cd ai-news-scraper
```

### 2. Create and activate a virtual environment (recommended)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1    # Windows PowerShell
# or: source .venv/bin/activate  # macOS / Linux
```

### 3. Install dependencies

```powershell
pip install -r requirements.txt
```

## Usage

### Start the app

```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8502` (or the port shown in the terminal).

### Using the app

1. **Search news** — Use the prominent search bar at the top to enter keywords (e.g., "budget", "cricket", "AI")
2. **Filters (Sidebar)**:
   - **Source**: Select a news source or "All" for all sources
   - **Category**: Filter by topic (Sports, Technology, Business, etc.)
   - **Summary Length**: Choose Short, Medium, or Long
   - **Max Articles**: Set the number of articles to fetch and summarize
3. **Summarize News** — Click the "Summarize News" button in the sidebar
4. **Read and Listen**:
   - View each summary in a card with:
     - **⏱️ Estimated Reading Time** — How long to read the summary
     - **🔊 Listen** — Click to generate and play audio of the summary
   - Click "Read full article 🔗" to open the original article
   - Click "Share" to share on WhatsApp
5. **Download** — Use the "Download CSV" button to export all summaries

### Tabs

- **Summaries** — View AI-generated summaries with cards, reading time, TTS, and sharing options
- **Original Snippets** — View original article content from RSS feeds
- **Table View** — Compact tabular view of all articles

## Screenshots

### Main App Interface

![AI News Summarizer App](screencapture-localhost-8502-2025-12-09-19_49_34.png)

*The app interface showing search bar, news cards with AI summaries, estimated reading time (⏱️), text-to-speech button (🔊), and WhatsApp share functionality.*

## Key Technologies Explained

### Estimated Reading Time
- Calculates word count of each summary
- Uses 200 words per minute as reading speed
- Displays as "< 1 min" for very short summaries, or "N min(s)"
- Helps users decide which articles to read

### Text-to-Speech (TTS)
- Powered by **Google Text-to-Speech (gTTS)**
- Click "🔊 Listen" button below any summary
- Generates MP3 audio and streams it directly in the browser
- Audio is cached per summary to avoid repeated generation
- Handles errors gracefully with user-friendly warnings

### AI Summarization
- Uses Hugging Face's **distilbart-cnn-12-6** model
- Abstractive summarization: generates new concise text rather than extracting sentences
- First run downloads model weights (~3-5 minutes); subsequent runs are faster due to caching

## Notes for Academic Submission

- **Intended Use**: This project is designed for academic demonstration and learning
- **Data Sources**: Uses public RSS feeds from major news outlets
- **Model**: Pre-trained transformer model from Hugging Face
- **Performance**: First run downloads model weights (~3-5 minutes); subsequent runs are faster
- **Internet Required**: App requires internet connection to fetch RSS feeds and generate TTS audio
- **Disclaimer**: Summarization quality depends on the AI model and input article length

## Common Issues & Troubleshooting

| Issue | Solution |
|-------|----------|
| App takes long to start | First run downloads the AI model (~3-5 min). Subsequent runs are faster. |
| TTS audio not generated | Check internet connection; gTTS requires online access. |
| No articles found | Try a broader keyword or select "All" for category and source. |
| Module not found errors | Run `pip install -r requirements.txt` in the active virtual environment. |

## Git Commands for GitHub

To push to your GitHub repository, run these commands locally:

```powershell
git status
git pull origin main
git add .
git commit -m "Update AI News Summarizer with reading time and TTS features"
git push origin main
```

## License

This project is provided for academic and educational use. See `LICENSE` for details.

---

**Created for**: Academic MCA Project  
**Last Updated**: December 2025

