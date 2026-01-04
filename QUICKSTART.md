# 🚀 QUICK START GUIDE

## Get Started in 5 Minutes!

### Step 1: Open Terminal in VS Code
Press `` Ctrl + ` `` (backtick) or go to View > Terminal

### Step 2: Create Virtual Environment
```powershell
python -m venv venv
venv\Scripts\activate
```
You should see `(venv)` in your terminal

### Step 3: Install Dependencies
```powershell
pip install -r requirements.txt
```
This takes 2-3 minutes

### Step 4: Configure API Key
```powershell
# Copy the example file
copy .env.example .env

# Open .env in VS Code and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

### Step 5: Run the App!
```powershell
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

---

## First Test

1. Go to **"Upload & Analyze"** tab
2. Choose **"Paste Text"** for both Resume and JD
3. Paste sample text:

**Resume:**
```
John Doe - Senior Python Developer
5 years experience in Python, AWS, Docker
Master's degree in Computer Science
AWS Certified Solutions Architect
```

**JD:**
```
Senior Python Developer needed
4+ years Python, AWS experience required
Bachelor's degree in CS
```

4. Click **"🚀 Analyze"**
5. View results in **"Results"** tab!

---

## Troubleshooting

**If you see "Module not found":**
```powershell
pip install -r requirements.txt
```

**If you see "OPENAI_API_KEY not set":**
- Make sure `.env` file exists
- Add your API key: `OPENAI_API_KEY=sk-...`
- Restart Streamlit

**If port 8501 is busy:**
```powershell
streamlit run app.py --server.port 8502
```

---

## Project Structure

```
Resume _JD_Analyzer_Agent/
├── app.py              ← Main Streamlit app
├── config.py           ← Settings
├── requirements.txt    ← Dependencies
├── .env               ← Your API key (create this!)
│
├── agent/             ← LangGraph backend
│   ├── state.py       ← State definitions
│   ├── nodes.py       ← 6 processing nodes
│   └── graph.py       ← Workflow orchestration
│
├── ui/                ← Streamlit UI
│   ├── visualizations.py ← Charts
│   └── components.py  ← UI elements
│
└── utils/             ← Helper functions
    ├── document_parser.py ← PDF/DOCX parsing
    └── text_processor.py  ← Text analysis
```

---

## What This Does

✅ **Analyzes** resumes against job descriptions  
✅ **Scores** across 5 weighted criteria (40% skills, 25% experience, etc.)  
✅ **Classifies** as Strong Fit / Partial Fit / Weak Fit  
✅ **Suggests** specific improvements  
✅ **Visualizes** with interactive charts  
✅ **Exports** reports as JSON or text  

---

## Technologies Used

- **LangGraph** - Stateful AI agent workflows
- **OpenAI GPT** - Intelligent analysis
- **Streamlit** - Interactive dashboard
- **Plotly** - Beautiful visualizations
- **Python 3.9+** - Modern Python

---

## Need Help?

1. Check [SETUP.md](SETUP.md) for detailed instructions
2. Read [README.md](README.md) for full documentation
3. Run `example.py` to test the backend directly

---

**🎉 You're all set! Happy analyzing! 🎉**
