# AWKUM Timergara Campus AI Chatbot

A Streamlit web chatbot powered by **Google Gemini** that answers student and visitor questions strictly from the AWKUM Timergara Campus Excel knowledge base (`data/High_Quality_IF_THEN_Rules.xlsx`).

## Project Structure

```text
awkum-timergara-chatbot/
├── app.py                              # Main Streamlit chatbot application
├── requirements.txt                    # Python dependencies for Streamlit Cloud
├── .gitignore                          # Prevents secrets and cache files from being pushed
├── .streamlit/
│   └── secrets.toml.example            # Template for local API key setup
└── data/
    └── High_Quality_IF_THEN_Rules.xlsx # 499-rule AWKUM Timergara Q&A knowledge base
```

## Run Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and paste your Gemini API key from Google AI Studio:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   ```
3. Launch the app:
   ```bash
   streamlit run app.py
   ```

## Deploy on Streamlit Community Cloud

1. Push all files in this folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io) and click **Create app**.
3. Select your GitHub repository, branch (`main`), and main file path (`app.py`).
4. Click **Advanced settings**, paste your API key into the **Secrets** box:
   ```toml
   GEMINI_API_KEY = "AIzaSy..."
   ```
5. Click **Deploy**.
