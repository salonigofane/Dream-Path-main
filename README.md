# 🚀 DreamPath — Career OS

**DreamPath** is a career development web application that helps job seekers and learners plan their career path. You tell it where you are now and where you want to go — it gives you a personalized roadmap, skill gap analysis, resume tips, and interview preparation.

---

## 📋 Table of Contents

1. [What Does This App Do?](#-what-does-this-app-do)
2. [What You Need to Install First (Prerequisites)](#-what-you-need-to-install-first-prerequisites)
3. [Step 1 — Download the Project](#-step-1--download-the-project)
4. [Step 2 — Set Up the Backend (Server)](#-step-2--set-up-the-backend-server)
5. [Step 3 — Set Up the Frontend (Website)](#-step-3--set-up-the-frontend-website)
6. [Step 4 — Run the App](#-step-4--run-the-app)
7. [Optional — Set Up MongoDB (Database)](#-optional--set-up-mongodb-database)
8. [Optional — Set Up Firebase (Google Login)](#-optional--set-up-firebase-google-login)
9. [Troubleshooting — Common Problems & Fixes](#-troubleshooting--common-problems--fixes)
10. [Project Structure Overview](#-project-structure-overview)

---

## ✨ What Does This App Do?

| Feature | What It Does |
|---|---|
| **Career Goal Analyzer** | You enter your current skills and dream job — it analyzes your profile |
| **Skill Gap Analysis** | Shows what skills you're missing for your target role |
| **Personalized Roadmap** | Creates a week-by-week learning plan to reach your goal |
| **Resume Optimizer** | Checks your resume against job keywords (ATS matching) |
| **Interview Prep** | Generates interview questions and a prep plan for your target role |
| **Learning Recommendations** | Suggests courses, certifications, and projects |
| **User Accounts** | Register and log in to save your analysis history |

---

## 🛠 What You Need to Install First (Prerequisites)

Before running this project, you need to install **4 free programs** on your computer. Follow the links and instructions below.

### 1. Python (version 3.10 or newer)

Python runs the backend (server) of this app.

- **Download:** [https://www.python.org/downloads/](https://www.python.org/downloads/)
- Click the big yellow **"Download Python"** button
- **⚠️ IMPORTANT:** During installation, check the box that says **"Add Python to PATH"** — this is critical!
- Click "Install Now"

**To verify it installed correctly**, open a terminal and type:

```
python --version
```

You should see something like `Python 3.12.x`. If you see an error, try `python3 --version` instead.

> 💡 **What is a terminal?**
> - On **Windows**: Press `Win + R`, type `cmd`, and press Enter. Or search for "Command Prompt" or "PowerShell" in the Start menu.
> - On **Mac**: Press `Cmd + Space`, type "Terminal", and press Enter.

---

### 2. Node.js (version 18 or newer)

Node.js runs the frontend (the website you see in the browser).

- **Download:** [https://nodejs.org/](https://nodejs.org/)
- Download the **LTS** (Long Term Support) version — it's the recommended one
- Run the installer and follow the on-screen prompts (just click "Next" through everything)

**To verify it installed correctly**, open a terminal and type:

```
node --version
npm --version
```

You should see version numbers for both (e.g., `v20.x.x` and `10.x.x`).

---

### 3. Git

Git lets you download the project from GitHub.

- **Download:** [https://git-scm.com/downloads](https://git-scm.com/downloads)
- Run the installer — you can accept all the default settings

**To verify it installed correctly**, open a terminal and type:

```
git --version
```

---

### 4. Ollama (AI Engine — Required)

Ollama runs the AI features of this app locally on your computer. It powers the career summaries, resume analysis, and interview preparation. **The app will not work properly without it.**

- **Download:** [https://ollama.com/download](https://ollama.com/download)
- Download and install for your operating system (Windows / Mac / Linux)
- Run the installer — just follow the on-screen prompts

> 💡 On **Windows**, Ollama starts automatically after installation. On **Mac/Linux**, you may need to start it manually (see below).

**After installing Ollama**, open a terminal and download the AI model the app uses:

```bash
ollama pull gemma4:e2b
```

> ⚠️ This downloads about **2–5 GB** of data. Make sure you have a stable internet connection. It may take several minutes depending on your speed.

**To verify Ollama is running**, open your browser and go to:

### 👉 [http://localhost:11434](http://localhost:11434)

If you see **"Ollama is running"**, you're good! If not, open a terminal and run:

```bash
ollama serve
```

Leave this terminal open — Ollama needs to be running whenever you use the app.

---

## 📥 Step 1 — Download the Project

Open your terminal and run these commands one at a time:

```bash
# Navigate to where you want to save the project (for example, your Desktop)
cd Desktop

# Download the project from GitHub
git clone https://github.com/salonigofane/Dream-Path-main

# Go into the project folder
cd Dream-Path
```

> 💡 If you already have the project folder on your computer, just open your terminal and navigate to that folder using `cd path/to/the/folder`.

---

## ⚙️ Step 2 — Set Up the Backend (Server)

The backend is the "brain" of the app — it processes your career data and returns results.

### 2.1 — Open a terminal and go to the backend folder

```bash
cd backend
```

### 2.2 — Create a virtual environment

A virtual environment keeps this project's packages separate from your other Python projects. Run:

**On Windows:**
```bash
python -m venv .venv
.venv\Scripts\activate
```

**On Mac / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

> ✅ You'll know it worked if you see `(.venv)` at the beginning of your terminal line.

### 2.3 — Install the required packages

```bash
pip install -r requirements.txt
```

This will download and install all the libraries the backend needs. **This may take a few minutes** — that's normal.

### 2.4 — Download the language model for NLP

The app uses a small English language model for text analysis. Run:

```bash
python -m spacy download en_core_web_sm
```

> 💡 If this step fails, don't worry — the app will still work without it, just with slightly simpler text analysis.

### 2.5 — Create the environment file

The backend needs a configuration file called `.env` to know how to run. A template is already provided.

**On Windows (Command Prompt):**
```bash
copy .env.example .env
```

**On Windows (PowerShell):**
```bash
Copy-Item .env.example .env
```

**On Mac / Linux:**
```bash
cp .env.example .env
```

The default settings in `.env.example` will work out of the box for most people. **You don't need to change anything** unless you want to set up MongoDB or Firebase (covered in the Optional sections below).

---

## 🌐 Step 3 — Set Up the Frontend (Website)

The frontend is the part of the app you see in your browser — the buttons, forms, and dashboard.

### 3.1 — Open a **new/second** terminal window

> ⚠️ Keep your backend terminal open! You need **two** terminal windows — one for the backend, one for the frontend.

### 3.2 — Go to the frontend folder

From the project root folder:

```bash
cd frontend
```

### 3.3 — Install the required packages

```bash
npm install
```

This downloads all the libraries the frontend needs. **This may take a minute or two.**

### 3.4 — Create the environment file

**On Windows (Command Prompt):**
```bash
copy .env.example .env
```

**On Windows (PowerShell):**
```bash
Copy-Item .env.example .env
```

**On Mac / Linux:**
```bash
cp .env.example .env
```

The default setting points to `http://localhost:5000/api`, which is correct for local development. **No changes needed.**

---

## ▶️ Step 4 — Run the App

You need to start **three things** — Ollama (AI engine), the backend server, and the frontend website.

> ⚠️ **Before starting**, make sure Ollama is running! Open your browser and check [http://localhost:11434](http://localhost:11434). If it doesn't say "Ollama is running", open a terminal and run `ollama serve` first.

### 4.1 — Start the Backend

In your **first terminal** (the one in the `backend` folder):

```bash
python app.py
```

You should see output like:
```
 * Running on http://0.0.0.0:5000
 * Debug mode: on
```

> ⚠️ You might see a warning about MongoDB being unavailable — **that's OK!** The app will still work using built-in sample data. MongoDB is optional and covered below.

### 4.2 — Start the Frontend

In your **second terminal** (the one in the `frontend` folder):

```bash
npm run dev
```

You should see output like:
```
  VITE v5.x.x  ready in xxx ms

  ➜  Local:   http://localhost:5173/
```

### 4.3 — Open the App in Your Browser

Open your web browser (Chrome, Firefox, Edge, etc.) and go to:

### 👉 **[http://localhost:5173](http://localhost:5173)**

**🎉 That's it! The app should now be running!**

---

## 🍃 Optional — Set Up MongoDB (Database)

MongoDB stores user accounts and saved career analyses. **Without it, the app still works** — it just uses temporary in-memory data and you won't be able to register/login or save your history.

### Install MongoDB

1. Go to [https://www.mongodb.com/try/download/community](https://www.mongodb.com/try/download/community)
2. Download the **Community Server** for your operating system
3. Run the installer:
   - On **Windows**: Choose "Complete" installation and check **"Install MongoDB as a Service"** — this makes it start automatically
   - On **Mac**: You can install with [Homebrew](https://brew.sh/): `brew install mongodb-community` then `brew services start mongodb-community`
4. No configuration needed — it runs on the default port `27017` which matches the app's settings

**To verify it's running**, open a terminal and type:
```bash
mongosh
```

If you see a prompt like `test>`, MongoDB is running! Type `exit` to close.

> 💡 Once MongoDB is running, just restart the backend (`python app.py`). The app will automatically detect MongoDB and use it.

---

## 🔥 Optional — Set Up Firebase (Google Login)

Firebase enables Google Sign-In for user authentication. **This is optional** — the app also has its own built-in email/password registration system.

Setting up Firebase requires a Firebase project and a service account key file. This is more advanced and typically handled by the developer. If you're a non-technical user, you can skip this section entirely.

If you do have Firebase credentials:

1. Place your Firebase service account key file (a `.json` file) in the `backend/` folder
2. Update `backend/.env`:
   ```
   FIREBASE_CREDENTIALS_PATH=your-firebase-key-filename.json
   FIREBASE_PROJECT_ID=your-project-id
   ```
3. Restart the backend

---

## 🩺 Troubleshooting — Common Problems & Fixes

### ❌ `python` is not recognized / command not found

- **Cause:** Python was not added to your system PATH during installation.
- **Fix:** Reinstall Python from [python.org](https://www.python.org/downloads/) and make sure to **check "Add Python to PATH"** on the very first screen of the installer.
- **Mac/Linux alternative:** Try using `python3` instead of `python` (and `pip3` instead of `pip`).

---

### ❌ `npm` is not recognized / command not found

- **Cause:** Node.js was not installed or not added to PATH.
- **Fix:** Reinstall Node.js from [nodejs.org](https://nodejs.org/) (use the LTS version). Close and reopen your terminal after installation.

---

### ❌ `pip install -r requirements.txt` fails with errors

- **Cause:** Some packages need a C compiler or specific system libraries.
- **Fix:**
  - On **Windows**: Install [Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) — select "C++ build tools" during setup.
  - On **Mac**: Run `xcode-select --install` in your terminal.
  - Then try `pip install -r requirements.txt` again.

---

### ❌ Ollama is not running / AI features not working

- **Cause:** Ollama is not started, or the AI model hasn't been downloaded yet.
- **Fix:**
  1. Make sure Ollama is installed from [ollama.com/download](https://ollama.com/download)
  2. Open a terminal and run `ollama serve` (leave this terminal open)
  3. Check that the model is downloaded by running `ollama list` — you should see `gemma4:e2b` in the list
  4. If the model is missing, run: `ollama pull gemma4:e2b`
  5. Verify Ollama is running by visiting [http://localhost:11434](http://localhost:11434) in your browser

---

### ❌ "Ollama client unavailable" or "Ollama generation failed" in the backend logs

- **Cause:** The backend can't connect to Ollama.
- **Fix:**
  1. Make sure Ollama is running **before** you start the backend
  2. If you started the backend first, stop it (`Ctrl + C`) and restart it after confirming Ollama is running
  3. Make sure nothing else is using port `11434`

---

### ❌ "MongoDB unavailable" warning when starting the backend

- **Cause:** MongoDB is not installed or not running.
- **This is NOT an error** — the app will still work! It just won't be able to save user accounts or analysis history. See the [MongoDB setup section](#-optional--set-up-mongodb-database) above if you want to enable this.

---

### ❌ The website loads but shows errors or won't connect to the backend

- **Cause:** The backend is not running, or it's running on a different port.
- **Fix:**
  1. Make sure the backend is running in a separate terminal (`python app.py` in the `backend` folder)
  2. Make sure the backend is running on port `5000` (check the terminal output)
  3. Make sure `frontend/.env` contains: `VITE_API_BASE_URL=http://localhost:5000/`

---

### ❌ "Port 5000 already in use"

- **Cause:** Another program is using port 5000, or the backend is already running.
- **Fix:**
  - Close any other terminals that might be running the backend
  - On **Windows**: Run `netstat -ano | findstr :5000` to find the process, then `taskkill /PID <PID> /F` to stop it
  - On **Mac/Linux**: Run `lsof -i :5000` then `kill <PID>`

---

### ❌ Virtual environment won't activate

- **Fix (Windows PowerShell):** You may need to allow script execution first:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```
  Then try activating again: `.venv\Scripts\activate`

---

## 📁 Project Structure Overview

Here's a simplified view of how the project is organized:

```
Dream-Path/
│
├── backend/                    ← The server (Python + Flask)
│   ├── app/
│   │   ├── api/                ← Legacy API endpoints
│   │   ├── data/               ← Built-in career data (roles, resources, etc.)
│   │   ├── models/             ← Data models
│   │   ├── routes/             ← API route handlers
│   │   │   ├── auth_routes.py        → Login / Register
│   │   │   ├── analysis_routes.py    → Career analysis
│   │   │   ├── roadmap_routes.py     → Roadmap generation
│   │   │   ├── resume_routes.py      → Resume optimization
│   │   │   ├── interview_routes.py   → Interview prep
│   │   │   └── ...
│   │   ├── services/           ← Business logic
│   │   │   ├── ai_provider.py        → Ollama/AI integration
│   │   │   ├── nlp_service.py        → Text analysis (spaCy + sklearn)
│   │   │   ├── firebase_service.py   → Google login support
│   │   │   └── ...
│   │   └── utils/              ← Helper functions
│   ├── app.py                  ← Start the server from here
│   ├── requirements.txt        ← List of Python packages needed
│   ├── .env.example            ← Template for configuration
│   └── .env                    ← Your actual configuration (you create this)
│
├── frontend/                   ← The website (React + Vite)
│   ├── src/
│   │   ├── components/         ← Reusable UI pieces
│   │   ├── pages/              ← Each page of the app
│   │   │   ├── DashboardPage.jsx     → Main dashboard
│   │   │   ├── GapAnalysisPage.jsx   → Skill gap analysis
│   │   │   ├── PlannerPage.jsx       → Roadmap planner
│   │   │   ├── ToolkitPage.jsx       → Resume & interview tools
│   │   │   ├── LibraryPage.jsx       → Learning resources
│   │   │   └── ...
│   │   ├── services/           ← Talks to the backend API
│   │   ├── styles/             ← CSS styling files
│   │   └── App.jsx             ← Main app component
│   ├── package.json            ← List of JavaScript packages needed
│   ├── .env.example            ← Template for configuration
│   └── .env                    ← Your actual configuration (you create this)
│
└── README.md                   ← This file!
```

---

## 📝 Quick Reference — Commands Cheat Sheet

| What | Where | Command |
|---|---|---|
| Start Ollama (if not running) | Any terminal | `ollama serve` |
| Start the backend | `backend/` folder | `python app.py` |
| Start the frontend | `frontend/` folder | `npm run dev` |
| Install backend packages | `backend/` folder | `pip install -r requirements.txt` |
| Install frontend packages | `frontend/` folder | `npm install` |
| Download AI model | Any terminal | `ollama pull gemma4:e2b` |
| Activate virtual env (Windows) | `backend/` folder | `.venv\Scripts\activate` |
| Activate virtual env (Mac/Linux) | `backend/` folder | `source .venv/bin/activate` |
| Open the app | Browser | [http://localhost:5173](http://localhost:5173) |

---

## 🛑 How to Stop the App

To stop either the backend or frontend:

1. Go to the terminal window where it's running
2. Press **`Ctrl + C`** on your keyboard
3. The server will shut down

---

## 📄 License

This project is for educational and development purposes.

---

**Made with ❤️ by the DreamPath team**
