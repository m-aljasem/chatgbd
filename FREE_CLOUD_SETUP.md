# Free Cloud Development & Testing Guide

This guide shows you how to run ChatGBD in free online environments. **You don't need a GPU** for this project - it works perfectly on CPU!

## 🎯 Best Free Options

### Option 1: Streamlit Cloud (Recommended for Deployment) ⭐
**Best for**: Hosting and sharing your Streamlit app for free

**Steps**:
1. Push your code to GitHub (create a free account if needed)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click "New app"
5. Select your repository and set main file to `app.py`
6. Click "Deploy" - it's free and automatic!

**Pros**: 
- ✅ Free forever for public repos
- ✅ Auto-deploys on git push
- ✅ No setup needed
- ✅ Public URL you can share

**Cons**:
- ❌ Limited customization
- ❌ Public repos only (for free tier)

---

### Option 2: Replit (Best for Development) ⭐
**Best for**: Active development and testing

**Steps**:
1. Go to [replit.com](https://replit.com) and create a free account
2. Click "Create Repl"
3. Choose "Python" template
4. Upload your ChatGBD project files (drag & drop)
5. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
6. Run the app:
   ```bash
   streamlit run app.py --server.port 8501
   ```
7. Replit will show you a preview URL

**Pros**:
- ✅ Full Python environment
- ✅ Free tier available
- ✅ Browser-based IDE
- ✅ Can run Streamlit and FastAPI
- ✅ Built-in terminal

**Cons**:
- ❌ Free tier has resource limits
- ❌ Apps sleep after inactivity (can upgrade)

**Replit Configuration**: See `.replit` file in this repo

---

### Option 3: GitHub Codespaces (Best for Full IDE Experience)
**Best for**: Professional development with VS Code in browser

**Steps**:
1. Push your code to GitHub
2. Go to your repository on GitHub
3. Click "Code" → "Codespaces" → "Create codespace"
4. Wait for environment to load (VS Code in browser)
5. Open terminal and run:
   ```bash
   pip install -r requirements.txt
   streamlit run app.py
   ```
6. Forward port 8501 (Codespaces will auto-detect)

**Pros**:
- ✅ Full VS Code experience
- ✅ Free tier: 60 hours/month
- ✅ Professional development environment
- ✅ Terminal, Git, extensions all work

**Cons**:
- ❌ Requires GitHub account
- ❌ Monthly hour limit

**GitHub Codespaces Config**: See `.devcontainer/devcontainer.json`

---

### Option 4: Google Colab (For Notebook-style Testing)
**Best for**: Quick testing and experimentation

**Steps**:
1. Go to [colab.research.google.com](https://colab.research.google.com)
2. Create a new notebook
3. Install and run:
   ```python
   !pip install streamlit pandas numpy langchain openai plotly
   !streamlit run app.py --server.headless true --server.port 8501
   ```
4. Use `ngrok` or Colab's built-in tunneling

**Pros**:
- ✅ Free GPU/TPU available (though not needed here)
- ✅ Good for experimentation

**Cons**:
- ❌ Not ideal for Streamlit apps
- ❌ Sessions timeout after inactivity

---

### Option 5: HuggingFace Spaces (Great for AI Projects) ⭐
**Best for**: Hosting AI/ML applications, free GPU available

**Steps**:
1. Go to [huggingface.co](https://huggingface.co) and create account
2. Create a new Space
3. Choose "Streamlit" SDK
4. Upload your code
5. HF Spaces will auto-deploy

**Pros**:
- ✅ Free GPU available (if you need it later)
- ✅ Great for AI/ML projects
- ✅ Auto-deploys
- ✅ Public sharing

**Cons**:
- ❌ Limited to specific SDKs (but Streamlit is supported!)

---

### Option 6: PythonAnywhere (Simple Web Hosting)
**Best for**: Simple deployment

**Steps**:
1. Sign up at [pythonanywhere.com](https://www.pythonanywhere.com)
2. Free tier gives you a web app
3. Upload files via web interface
4. Configure WSGI for FastAPI or use their console

**Pros**:
- ✅ Simple interface
- ✅ Free tier available

**Cons**:
- ❌ Limited features on free tier
- ❌ Less ideal for Streamlit

---

## 🚀 Quick Start: Replit (Recommended for You)

Since you want to test and develop, here's the Replit setup:

### Setup Instructions:

1. **Create Replit Account**: [replit.com/signup](https://replit.com/signup)

2. **Import Project**:
   - Create new Python Repl
   - In Files panel, click "Upload folder"
   - Upload your ChatGBD project

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Streamlit**:
   ```bash
   streamlit run app.py --server.port 8501 --server.address 0.0.0.0
   ```

5. **Access Your App**:
   - Replit will show a preview window
   - Or use the generated URL

### Replit Tips:
- Free tier allows unlimited public repls
- Use `.replit` config file for auto-setup
- Environment variables: Tools → Secrets (for API keys)

---

## 🔑 Handling API Keys (OpenAI)

Since you might not have an OpenAI API key:

1. **Option 1**: Use rule-based mode (works without API key)
   - ChatGBD falls back to rule-based methods
   - Still works, just less "intelligent"

2. **Option 2**: Get free OpenAI credits
   - Sign up at [platform.openai.com](https://platform.openai.com)
   - Free tier gives $5 credit
   - Use environment variables in cloud platform

3. **Option 3**: Use free LLM alternatives
   - HuggingFace Inference API (free tier)
   - Local models via Ollama (if supported in cloud)

---

## 📝 Platform Comparison

| Platform | Free Tier | Best For | Setup Time |
|----------|-----------|----------|------------|
| **Streamlit Cloud** | ✅ Unlimited | Deployment | 2 minutes |
| **Replit** | ✅ Good | Development | 5 minutes |
| **Codespaces** | ✅ 60h/month | Professional dev | 3 minutes |
| **HuggingFace Spaces** | ✅ Unlimited | AI/ML hosting | 5 minutes |
| **Colab** | ✅ Limited | Experimentation | 2 minutes |
| **PythonAnywhere** | ✅ Limited | Simple hosting | 10 minutes |

---

## 🎯 Recommended Workflow

1. **Development & Testing**: Use **Replit** (free, easy, fast)
2. **Final Deployment**: Use **Streamlit Cloud** (best for Streamlit apps)
3. **Alternative**: **HuggingFace Spaces** (if you want GPU later)

---

## 🔧 Configuration Files Included

This repo includes:
- `.replit` - Auto-configuration for Replit
- `.devcontainer/` - VS Code/Codespaces configuration
- `requirements.txt` - All dependencies

---

## ❓ Troubleshooting

**Issue**: Port already in use
- **Fix**: Change port in command: `--server.port 8502`

**Issue**: Module not found
- **Fix**: Run `pip install -r requirements.txt` again

**Issue**: API key errors
- **Fix**: Use rule-based mode (leave API key empty)

**Issue**: App times out
- **Fix**: Use Streamlit Cloud or HuggingFace Spaces (they keep apps alive)

---

## 📚 Next Steps

1. Choose your platform (I recommend **Replit** for development)
2. Upload your code
3. Install dependencies
4. Run and test!

**Questions?** Check the main README.md or open an issue on GitHub.

