# Employee Wellness & HR SaaS Platform

A multi-tenant, role-based Employee Wellness and HR management SaaS platform built with **FastAPI**, **SQLAlchemy 2.0**, **Neon PostgreSQL**, **React (Vite + Tailwind CSS)**, and **Flutter**.

---

## Live Deployment & Mobile APK

- **Frontend (Vercel):** https://employee-wellness-platform-iota.vercel.app
- **Backend API (Render):** https://employee-wellness-platform-foi1.onrender.com
- **API Docs (Swagger UI):** https://employee-wellness-platform-foi1.onrender.com/docs
- **Android Release APK (Google Drive):** https://drive.google.com/file/d/15ptboUsmYE0BhuwFOr-bq0OJnQV_oVST/view?usp=sharing

> **Note:** The backend runs on Render's free tier, so the first request after inactivity may take 30–50 seconds to wake up.

---

## Screenshots

### Web Portal
| Login | Employee Dashboard |
| :---: | :---: |
| ![Login](screenshots/login.png) | ![Web Dashboard](screenshots/web_dashboard.png) |

| Web Attendance | HR Leaves |
| :---: | :---: |
| ![Web Attendance](screenshots/web_attandence.png) | ![HR Leaves](screenshots/hr_leaves.png) |

| HR Approvals | Super Admin Console |
| :---: | :---: |
| ![HR Approvals](screenshots/hr_approval.png) | ![Super Admin](screenshots/super_admin.png) |

### Mobile App (Android APK)
| Dashboard | Attendance | Awards |
| :---: | :---: | :---: |
| <img src="screenshots/dashboard.jpeg" width="240" alt="Mobile Dashboard" /> | <img src="screenshots/attandence.jpeg" width="240" alt="Mobile Attendance" /> | <img src="screenshots/awards.jpeg" width="240" alt="Mobile Awards" /> |

---

## Key Features

- **Strict Multi-Tenant Isolation:** Every database query and mutation is scoped by `company_id` extracted directly from verified JWT claims rather than client request payloads.
- **Role-Based Access Control (RBAC):** Dedicated permissions and views for `employee`, `manager`, `hr`, `company_admin`, and `super_admin`.
- **HR Operations:**
  - Leave types, yearly leave balances, and leave applications.
  - HR/Manager approval workflow (`pending` → `approved` / `rejected`) with automatic leave balance deduction.
  - Attendance logs (`check_in_at` / `check_out_at`) and short time-off permission requests.
- **Wellness Tracking & Challenges:**
  - Daily activity logging across metrics (`steps`, `sleep`, `water`, `workout`, `breakfast`, `lunch`, `dinner`).
  - Active company wellness goals and multi-day challenges with task lists, joining, and leaderboards.
- **Awards & Recognition:**
  - Configurable award tiers (`Silver`, `Gold`, `Diamond`, or custom) and JSON-based award rules.
  - HR/Manager award granting with duplicate-period protection.
- **Super Admin Console:**
  - Manage registered tenant companies and toggle statuses (`active` / `suspended`) with audit logging.
- **Flutter Mobile App:**
  - Standalone Android APK connected directly to the live Render API with JWT session persistence (`shared_preferences`).

---

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, Python 3.12, JWT Auth, PostgreSQL (Neon)
- **Frontend:** React, Vite, Tailwind CSS v4, Axios, React Router, Lucide Icons
- **Mobile App:** Flutter (built via GitHub Actions), `http`, `shared_preferences`
- **Hosting:** Render (Backend), Vercel (Frontend), Google Drive (Release APK)

---

## Project Structure

```text
employee-wellness-platform/
├── backend/
│   ├── alembic/                 # Database migrations
│   ├── app/
│   │   ├── api/v1/              # Route handlers (auth, super_admin, attendance, leaves, permissions, wellness, awards)
│   │   ├── core/                # Config, database session, JWT security & RBAC dependencies
│   │   ├── models/              # SQLAlchemy 2.0 ORM models
│   │   ├── schemas/             # Pydantic v2 request/response schemas
│   │   └── main.py              # FastAPI app entrypoint & router registration
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/client.js        # Axios instance with JWT Bearer interceptor
│   │   ├── components/          # HRPanel.jsx, SuperAdminPanel.jsx
│   │   ├── context/             # AuthContext.jsx
│   │   ├── pages/               # Login.jsx, Dashboard.jsx
│   │   ├── App.jsx
│   │   └── index.css
│   └── vite.config.js
├── mobile_app/
│   └── lib/
│       ├── api_service.dart     # HTTP client & JWT token persistence
│       └── screens/             # LoginScreen, HomeScreen
├── screenshots/                 # Web and mobile app screenshots
├── .github/workflows/
│   └── build_apk.yml            # GitHub Actions CI workflow for release APK
└── README.md
```

---

## Local Setup

### 1. Backend (FastAPI)

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

- API runs at: http://127.0.0.1:8000
- Interactive Swagger docs: http://127.0.0.1:8000/docs

### 2. Frontend (React + Vite)

```bash
cd frontend
npm install
npm run dev
```

- App runs at: http://localhost:5173

### 3. Mobile App (Android APK)

1. Download **`app-release.apk`** from the [Google Drive link](https://drive.google.com/file/d/15ptboUsmYE0BhuwFOr-bq0OJnQV_oVST/view?usp=sharing).
2. Transfer/open it on an Android device and allow **Install from unknown sources** if prompted.
3. Open the app and sign in using the seeded Employee credentials below (no local backend needed; it connects directly to Render).

---

## Environment Variables

**Backend (`backend/.env`):**
```env
DATABASE_URL=postgresql://<user>:<password>@<host>/<db>?sslmode=require
SECRET_KEY=<your-random-secret-key>
API_V1_STR=/api/v1
```

**Frontend (`frontend/.env` for production):**
```env
VITE_API_URL=[https://employee-wellness-platform-foi1.onrender.com/api/v1](https://employee-wellness-platform-foi1.onrender.com/api/v1)
```

---

## Core API Endpoints (`/api/v1`)

| Module | Endpoint | Description |
| :--- | :--- | :--- |
| **Auth** | `POST /auth/login` | OAuth2 login returning JWT access token |
| **Auth** | `GET /auth/me` | Current authenticated user profile |
| **Leaves** | `GET /leaves/types` | List company leave types |
| **Leaves** | `GET /leaves/balances/me` | Current employee's leave balances |
| **Leaves** | `POST /leaves/apply` | Submit a new leave request |
| **Leaves** | `GET /leaves/me` | Employee's leave request history |
| **Leaves** | `GET /leaves/company` | All company leave requests (HR/Manager) |
| **Leaves** | `PATCH /leaves/{id}/review` | Approve or reject leave & deduct balance |
| **Permissions** | `POST /permissions/apply` | Apply for short time-off permission |
| **Permissions** | `PATCH /permissions/{id}/review` | Approve or reject permission (HR/Manager) |
| **Wellness** | `GET /wellness/goals` | Active wellness goals for the company |
| **Wellness** | `POST /wellness/logs` | Log daily wellness metric |
| **Wellness** | `GET /wellness/logs/me` | Current employee's wellness logs |
| **Wellness** | `GET /wellness/challenges` | List active challenges |
| **Wellness** | `GET /wellness/challenges/{id}/tasks` | List challenge tasks |
| **Wellness** | `POST /wellness/challenges/{id}/join` | Join a challenge |
| **Wellness** | `GET /wellness/challenges/{id}/leaderboard` | Challenge leaderboard |
| **Awards** | `GET /awards/tiers` / `POST /awards/tiers` | List or create award tiers |
| **Awards** | `GET /awards/rules` / `POST /awards/rules` | List or create award rules |
| **Awards** | `GET /awards/me` | Current employee's awards |
| **Awards** | `POST /awards/grant` | Grant an award to an employee (HR/Manager) |
| **Super Admin** | `GET /super-admin/companies` | List all registered tenant companies |
| **Super Admin** | `PATCH /super-admin/companies/{id}/status` | Suspend or activate a company |

---

## Seeded Test Accounts

| Role | Email | Password |
| :--- | :--- | :--- |
| Employee | `employee@acme.com` | `Employee@123` |
| HR | `hr@acme.com` | `Hr@123` |
| Super Admin | `superadmin@platform.com` | `Admin@123` |

---

## Testing

- **Backend automated suite:** `pytest` — **15/15 tests passing** covering authentication, authorization, attendance, leaves, permissions, wellness, awards, and multi-tenant isolation.

---

## Roadmap

- [x] Multi-tenant PostgreSQL schema & Alembic migrations
- [x] JWT authentication & role-based access control
- [x] HR modules (Attendance, Leaves, Permissions)
- [x] Wellness goals, daily logs, challenges & leaderboard
- [x] Awards tiers, rules & granting
- [x] React/Vite portals for Employee, HR Approvals & Super Admin
- [x] Flutter Android release APK built via GitHub Actions
- [x] Production deployment (Backend on Render, Frontend on Vercel)
- [x] Lock down CORS origins for production domain
- [ ] Attendance check-in/out & Permission request tabs in frontend
