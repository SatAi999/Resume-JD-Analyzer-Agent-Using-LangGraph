# Setup Guide

## Installation Steps

### 1. Prerequisites
- Python 3.9 or higher
- OpenAI API key
- 2GB+ disk space

### 2. Environment Setup

```bash
# Navigate to project folder
cd "d:\Resume _JD_Analyzer_Agent"

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configuration

```bash
# Copy environment template
copy .env.example .env

# Edit .env file and add your API key:
# OPENAI_API_KEY=sk-your-actual-key-here
```

### 4. Run Application

```bash
streamlit run app.py
```

Application will open at `http://localhost:8501`

---

## Testing

Paste sample data in the app:

**Sample Resume:**
```
John Doe
Senior Software Engineer

5 years of Python, AWS, Docker experience
Master's in Computer Science
AWS Certified Solutions Architect
```

**Sample JD:**
```
Senior Engineer needed
4+ years Python, AWS, cloud experience
Bachelor's degree required
```

---

## Troubleshooting

### "Module not found"
```bash
# Ensure venv is activated (look for (venv) in prompt)
# Reinstall dependencies
pip install -r requirements.txt
```

### "API key not set"
- Check `.env` file exists
- Verify `OPENAI_API_KEY=sk-...` is set
- Restart Streamlit

### "Port already in use"
```bash
# Use different port
streamlit run app.py --server.port 8502
```

---

## Configuration

Edit `config.py` to adjust:
- Criteria weights
- Classification thresholds
- LLM temperature settings

---

## Production Deployment

### Streamlit Cloud
1. Push to GitHub
2. Go to share.streamlit.io
3. Connect repo
4. Add OPENAI_API_KEY in secrets
5. Deploy

---

**Need Help?** Open an issue on GitHub
