# TurmericSense — Installation & Setup Guide
**Cross-Platform Deployment Instructions (macOS Apple Silicon, Linux & Windows)**

---

## 1. System Requirements

* **Operating System:** macOS (Apple Silicon M1/M2/M3 or Intel), Linux (Ubuntu 20.04+), or Windows 10/11.
* **Python Runtime:** Python 3.10 or 3.11.
* **Memory (RAM):** 8 GB minimum (16 GB recommended).
* **Storage:** ~1.5 GB free disk space (includes dataset and trained model weights).

---

## 2. macOS (Apple Silicon / MacBook Air M1) Setup

```bash
# 1. Clone or extract the project directory
cd /path/to/TurmericSense

# 2. Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Upgrade pip and install dependencies
pip install --upgrade pip
pip install -r requirements.txt

# 4. Initialize database and verify environment
python src/database.py

# 5. Run automated test suite
python -m unittest discover tests

# 6. Launch Streamlit web dashboard
python -m streamlit run app.py
```
Open your browser at `http://localhost:8501`.

---

## 3. Linux (Ubuntu / Debian / CentOS) Setup

```bash
# 1. Install prerequisites
sudo apt-get update && sudo apt-get install -y python3.11 python3.11-venv python3-pip libgl1 libglib2.0-0

# 2. Create and activate venv
python3.11 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch web application
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

---

## 4. Windows (PowerShell / Command Prompt) Setup

```powershell
# 1. Open PowerShell inside project folder
cd C:\path\to\TurmericSense

# 2. Create virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run automated test suite
python -m unittest discover tests

# 5. Launch Streamlit
streamlit run app.py
```

---

## 5. Environment Variables & Port Configuration

| Variable | Default Value | Description |
|:---|:---|:---|
| `KERAS_HOME` | `<PROJECT_ROOT>/.keras` | Local directory for Keras caches |
| `MPLCONFIGDIR` | `/tmp/mpl` | Matplotlib cache directory |
| `PORT` | `8501` | Streamlit web server listening port |
