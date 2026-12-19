# Employee Wellness & HR SaaS Platform

A multi-tenant, role-based Employee Wellness and HR management SaaS platform built with **FastAPI**, **SQLAlchemy 2.0**, **Neon PostgreSQL**, and **React (Vite + Tailwind CSS)**.

---

## Live Deployment

- **Frontend (Vercel):** https://employee-wellness-platform-iota.vercel.app
- **Backend API (Render):** https://employee-wellness-platform-foi1.onrender.com
- **API Docs (Swagger UI):** https://employee-wellness-platform-foi1.onrender.com/docs

> **Note:** The backend runs on Render's free tier, so the first request after inactivity may take 30–50 seconds to wake up.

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

---

## Tech Stack

- **Backend:** FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2, Python 3.12, JWT Auth, PostgreSQL (Neon)
- **Frontend:** React, Vite, Tailwind CSS v4, Axios, React Router, Lucide Icons
- **Hosting:** Render (Backend), Vercel (Frontend)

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

## Roadmap

- [x] Multi-tenant PostgreSQL schema & Alembic migrations
- [x] JWT authentication & role-based access control
- [x] HR modules (Attendance, Leaves, Permissions)
- [x] Wellness goals, daily logs, challenges & leaderboard
- [x] Awards tiers, rules & granting
- [x] React/Vite portals for Employee, HR Approvals & Super Admin
- [x] Production deployment (Backend on Render, Frontend on Vercel)
- [x] Lock down CORS origins for production domain
- [ ] Attendance check-in/out & Permission request tabs in frontend
