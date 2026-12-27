# Intelligent Lead Management & Outreach



## Intelligent Lead Management & Outreach System



Intelligent Lead Management & Outreach is an AI-powered lead management application developed to help businesses organise leads, evaluate their quality, generate personalised outreach messages, and manage follow-ups.



## Key Features



- Manual lead creation and management.

- CSV lead import with validation.

- Duplicate lead detection.

- Automatic lead scoring and qualification.

- AI-generated lead summaries.

- Personalised AI email drafts.

- Message review and approval workflow.

- AI activity history.

- Approved outreach email export.

- Follow-up scheduling and tracking.

- Dashboard with lead and outreach reports.



## Technologies Used



- Python

- Streamlit

- SQLite

- Pandas

- OpenRouter API

- OpenAI SDK



## Project Setup



### 1. Clone or download the project



Open the project folder in PowerShell.



### 2. Create a virtual environment



```bash

python -m venv venv

```



### 3. Activate the environment



Windows PowerShell:



```powershell

.\\venv\\Scripts\\Activate.ps1

```



### 4. Install dependencies



```bash

pip install -r requirements.txt

```



### 5. Configure environment variables

1. Copy `.env.example` and rename the copy to `.env`.
2. Open the `.env` file.
3. Add your OpenRouter API key:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=openrouter/free
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1



### 6. Initialize the database



```bash

python database.py

```



### 7. Run the application



```bash

streamlit run app.py

```



## Project Structure



- `app.py` — Main Streamlit application.

- `database.py` — Database setup and tables.

- `lead_manager.py` — Lead management operations.

- `lead_intelligence.py` — Lead scoring and qualification.

- `csv_importer.py` — CSV import and validation.

- `ai_service.py` — AI-powered services.

- `ai_history.py` — AI activity history.

- `follow_up.py` — Follow-up management.

- `outreach.py` — Approved outreach export.

- `ui.py` — User interface components.

- `styles.css` — Application styling.

- `data/` — SQLite database.

- `exports/` — Exported files.



## Project Purpose



The purpose of Intelligent Lead Management & Outreach is to simplify lead management and outreach through automation, AI-assisted communication, transparent lead qualification, and organised follow-up tracking.


