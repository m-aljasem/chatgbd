# ⚡ Cloud Quick Start (5 Minutes)

## 🎯 Fastest Way: Replit

### Step 1: Create Account
Go to [replit.com](https://replit.com) and sign up (free)

### Step 2: Create New Repl
- Click "Create Repl"
- Choose "Python" template
- Name it "ChatGBD"

### Step 3: Upload Files
- Click "Upload folder" in Files panel
- Upload your entire ChatGBD project

### Step 4: Install & Run
In the Shell, run:
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Step 5: Open App
- Click the preview window that appears
- Or use the generated URL

**Done!** Your app is running! 🎉

---

## 🌐 Deploy to Streamlit Cloud (Permanent URL)

### Step 1: Push to GitHub
1. Create GitHub repo
2. Push your code

### Step 2: Deploy
1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Sign in with GitHub
3. Click "New app"
4. Select your repo
5. Set main file: `app.py`
6. Click "Deploy"

**Done!** You now have a permanent URL you can share! 🚀

---

## 💡 Tips

- **API Key**: Leave empty to use rule-based mode (works without OpenAI)
- **Free Credits**: Get $5 free at [platform.openai.com](https://platform.openai.com)
- **Data**: Example dataset auto-loads, or upload your own CSV

---

## 🆘 Troubleshooting

**Port error?**
```bash
streamlit run app.py --server.port 8502
```

**Module error?**
```bash
pip install -r requirements.txt --upgrade
```

**Need help?** See `FREE_CLOUD_SETUP.md` for detailed guides.

