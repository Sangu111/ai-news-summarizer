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

```
.
├── app.py           # Streamlit app
├── scraper.py       # News scraper logic
├── ai_model.py      # AI summarizer logic
├── requirements.txt # Python dependencies
├── Output.png       # App screenshot
└── data/            # Data output/storage folder
```

---

## ⚡ Installation & Setup

Follow these steps to set up AI News Summarizer on your local machine:

1. **Clone the repository:**
   ```bash
   git clone https://github.com/Sangu111/ai-news-summarizer.git
   cd ai-news-summarizer
   ```

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**
   - On Windows:
     ```bash
     venv\Scripts\activate
     ```
   - On macOS/Linux:
     ```bash
     source venv/bin/activate
     ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Run the Streamlit app:**
   ```bash
   streamlit run app.py
   ```

---

## 📝 Example Workflow

- Open the app in your browser.
- Enter a keyword or leave blank to fetch all recent BBC News articles.
- Click to summarize and view the results.
- Download your summaries as a CSV for further use.

### 🎉 App Screenshot

![App Screenshot](Output.png)

---

## 🛠️ Tech Stack

- **Python**
- **Streamlit**
- **Hugging Face Transformers**
- **BeautifulSoup**

---

## 🤝 Contributing

Contributions are welcome! To contribute:

1. **Fork** the repository
2. Create a new **branch** for your feature or fix
3. **Commit** your changes
4. Open a **pull request**

Let's make AI News Summarizer better together!

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---
