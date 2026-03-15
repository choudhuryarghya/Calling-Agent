# Frostrek AI Calling Agent — Nova

Nova is a full-stack AI front desk sales representative for Frostrek LLP. It handles inbound and outbound calls using Vapi.ai for voice/telephony and LangChain/LangGraph for conversation logic.

## 🚀 Quick Start

### 1. Prerequisites
- **Python 3.9+**
- **Node.js 18+**
- **Ngrok** (for local webhook testing)
- **Vapi.ai Account** ([dashboard.vapi.ai](https://dashboard.vapi.ai))
- **Google Gemini API Key** ([aistudio.google.com](https://aistudio.google.com))

### 2. Configuration
The `.env` file is already partially configured with your keys. 

1. **Install Backend Dependencies:**
   ```bash
   cd backend
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

2. **Initialize Nova Assistant:**
   Run the setup script to create the assistant on Vapi:
   ```bash
   python init_assistant.py
   ```
   Copy the `VAPI_ASSISTANT_ID` from the output and update it in `.env`.

3. **Setup Webhooks:**
   - Start ngrok: `ngrok http 8000`
   - Copy the `https` URL and update `BASE_URL` in `.env`.
   - In Vapi Dashboard → Phone Number → Set **Server URL** to `https://your-ngrok-url/webhook/vapi`.

### 3. Run the Application

**Start Backend:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Start Frontend:**
```bash
cd frontend
npm install
npm run dev
```
The dashboard will be available at `http://localhost:3000`.

## 📁 Project Structure

- `backend/`: FastAPI server with LangGraph agent.
  - `graph/`: Conversation logic (StateGraph + Nodes).
  - `routes/`: Vapi webhooks and Dashboard APIs.
- `frontend/`: React + Tailwind CSS dashboard.
  - `src/pages/`: Dashboard, Outbound, Logs, Callbacks, Settings.

## 🛠 Tech Stack
- **Voice/Telephony:** Vapi.ai
- **AI Logic:** LangChain + LangGraph
- **LLM:** Google Gemini 1.5 Flash
- **Backend:** Python (FastAPI)
- **Database:** SQLite (SQLAlchemy)
- **Frontend:** React.js + Tailwind CSS
