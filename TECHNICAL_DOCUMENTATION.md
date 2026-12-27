# Intelligent Lead Management & Outreach — Technical Documentation



## 1. Project Overview



Intelligent Lead Management & Outreach is an Intelligent Lead Management and Outreach System developed using Python and Streamlit.



The application helps users manage business leads, evaluate lead quality, generate AI-assisted summaries and personalised email drafts, review outreach messages, and track follow-up activities.



## 2. Technology Stack



| Technology | Purpose |

|---|---|

| Python | Core application programming |

| Streamlit | Web application interface |

| SQLite | Local database |

| Pandas | Data processing |

| OpenRouter API | AI model integration |

| OpenAI SDK | AI service communication |

| Python-dotenv | Environment variable management |



## 3. System Architecture



The application follows a modular architecture.



- **Presentation Layer:** Streamlit pages and UI components.

- **Business Logic Layer:** Lead management, lead intelligence, CSV import, AI services, follow-ups, and outreach operations.

- **Data Layer:** SQLite database for persistent storage.



## 4. Main Modules



### app.py

Main application entry point. Provides navigation and connects the different application modules.



### database.py

Initialises the SQLite database and creates the required tables and indexes.



### lead_manager.py

Handles lead creation, retrieval, searching, updating, and duplicate email validation.



### csv_importer.py

Imports leads from CSV files, validates required fields and email formats, and reports imported, duplicate, and rejected records.



### lead_intelligence.py

Calculates lead qualification scores using available lead information and status. Assigns Hot, Warm, or Cold categories and provides qualification reasons.



### ai_service.py

Connects to the OpenRouter AI service to generate lead summaries, personalised email drafts, and next-action recommendations.



### ai_history.py

Stores and retrieves AI-generated content and supports message review operations.



### follow_up.py

Schedules follow-up activities and manages Pending, Completed, and Cancelled follow-ups.



### outreach.py

Exports approved outreach emails while applying the application's email and subscription eligibility checks.



### ui.py and styles.css

Provide reusable interface components and application styling.



## 5. Database Design



The application uses SQLite for local data storage.



The database file is stored at:



`data/leadpilot.db`



Main database tables:



| Table | Purpose |

|---|---|

| leads | Stores lead information and qualification data |

| messages | Stores AI-generated outreach messages and review statuses |

| activities | Maintains activity history |

| follow_ups | Stores scheduled follow-up records |



The lead email field has duplicate protection through application validation and a database-level unique index on normalised email addresses.



## 6. Lead Qualification Process



Lead qualification is rule-based.



The system evaluates available information such as:



- Company name

- Contact name

- Phone number

- Website

- Industry

- Lead source

- Business summary

- Email validity

- Lead status



The system calculates a qualification score and assigns a category:



- Hot

- Warm

- Cold

- Do Not Contact



Unsubscribed leads are excluded from normal outreach eligibility. Invalid email formats are not treated as valid contact addresses.



## 7. AI-Assisted Workflow



The AI workflow supports:



1. Generating lead summaries.

2. Creating personalised email drafts.

3. Recommending next actions.

4. Saving AI-generated content in history.

5. Reviewing and editing generated messages.

6. Approving, rejecting, or holding messages.



AI-generated messages require human review before approval for outreach export.



## 8. Follow-up Management



Users can schedule follow-up activities for leads.



The system supports:



- Creating follow-up schedules.

- Viewing follow-up records.

- Filtering follow-up statuses.

- Identifying overdue pending follow-ups.

- Marking follow-ups as completed or cancelled.



Follow-up activities are recorded in the activity history.



## 9. Outreach Export



The Outreach Export module provides an approved email export workflow.



Only messages meeting the application's approval and eligibility checks are included in the export.



The export process does not automatically send emails or mark them as sent. It records the export activity.



## 10. Installation and Execution



### Install dependencies



```powershell

pip install -r requirements.txt

```



### Activate virtual environment



```powershell

.\\venv\\Scripts\\Activate.ps1

```



### Initialise database



```powershell

python database.py

```



### Run application



```powershell

streamlit run app.py

```



## 11. Security Considerations



- API credentials should be stored in environment variables.

- The `.env` file should not be committed to a public repository.

- The `.env.example` file can be used to document required configuration variables without exposing actual secrets.

- Human approval is required before outreach export.

- Email subscription eligibility must be respected.



## 12. Current Project Scope



The system provides lead management, CSV import, rule-based qualification, AI-assisted content generation, human message review, activity history, follow-up management, dashboard reporting, and approved outreach export.



Actual email delivery is not performed by the current export workflow.



## 13. Future Improvements



Possible future improvements include:



- Automated email delivery integration.

- Advanced analytics and reporting.

- More comprehensive automated testing.

- Additional lead enrichment integrations.

- Improved authentication and user access management.



---



**Project:** Intelligent Lead Management & Outreach  

**Category:** Intelligent Lead Management & Outreach  

**Interface:** Streamlit  

**Database:** SQLite


