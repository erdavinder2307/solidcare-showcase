<p align="center">
  <img src="docs/media/banner.jpg" alt="SolidCare: clinic operations in one web app" width="100%">
</p>

# SolidCare

<p>
  <a href="https://solidcare.org"><img alt="Website" src="https://img.shields.io/badge/Website-solidcare.org-2563EB"></a>
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white">
  <img alt="PostgreSQL" src="https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white">
  <img alt="React" src="https://img.shields.io/badge/React-20232A?logo=react&logoColor=white">
</p>

A healthcare operations platform for clinics in India: patient registration, appointments and the waiting-room queue,
the doctor's consultation, prescriptions, lab orders, GST billing and reports, in one web app with role-based access
for reception, nurses, doctors, billing staff and administrators.

Made by Solidev Electrosoft, a small product studio in India: https://solidevelectrosoft.com

> This repository is a showcase. The product code is private. Here you will find what the product does,
> how it is built, how our team works, and one small open-source sample module.

## Website

- https://solidcare.org

SolidCare runs in the browser. A mobile app is planned; it is not available yet.

## Screenshots

Screenshots from the product website, solidcare.org.

<p align="center">
  <img src="docs/media/screen-1.jpg" alt="Overview: One platform for the front desk, doctors and billing" width="100%"><br>
  <b>Overview</b>: One platform for the front desk, doctors and billing
</p>

<table>
  <tr>
    <td align="center" width="50%"><img src="docs/media/screen-2.jpg" alt="Modules: Registry, queue, consultations, e-prescriptions, billing"><br><b>Modules</b>: Registry, queue, consultations, e-prescriptions, billing</td>
    <td align="center" width="50%"><img src="docs/media/screen-3.jpg" alt="Platform: Role-based workspaces and Indian data residency"><br><b>Platform</b>: Role-based workspaces and Indian data residency</td>
  </tr>
</table>

## What it does

Based on the product source, November 2026.

**Front desk**

- **Patient registration** with a unique hospital ID (UHID) per patient, contact details, known allergies and optional
  ABHA (Ayushman Bharat Health Account) number and address fields.
- **Duplicate check before registering:** possible matches by phone, name or ABHA number are shown first.
- **Patient consent** is recorded against the patient.
- **Patient documents:** upload, list and remove files on the patient's record.
- **Appointment booking** per doctor and clinic from the doctor's weekly schedule and slot length.
- **Token numbers** issued per doctor, clinic and day, a **queue dashboard**, and a **waiting-room board** that
  refreshes itself every 30 seconds.
- **Calendar view**, **reschedule** and **status changes** (for example checked in, completed, cancelled, no-show).

**Clinical**

- **Doctor workspace:** today's list and a waiting room, opening straight into the consultation for an appointment.
- **Nurse vitals** entered before the doctor sees the patient.
- **Consultation notes (encounters)** with ICD-10 diagnosis search, previous diagnoses at a glance, and a
  complete-then-attest sign-off by the doctor.
- **Lab orders** from the consultation, result entry with an abnormal flag, and the patient's lab history.
- **Prescriptions** built from a medicines list, finalised by the doctor, printable, available as a PDF, and shareable
  through a link.
- **Patient workspace:** one page per patient with overview, timeline, appointments, encounters, prescriptions, labs,
  billing and documents tabs.

**Billing**

- **Invoices** with CGST/SGST or IGST, suggested line items taken from the consultation, a PDF copy, and cancellation.
- **Payments** recorded against an invoice, with a printable receipt.
- **Service charge master:** the clinic's own list of chargeable services and prices.

**Management**

- **Dashboard** with live figures, refreshed every minute.
- **Reports:** daily OPD, OPD volume and appointment trends, appointment types, revenue and revenue trend, collection
  per doctor, patient demographics and top diagnoses.
- **In-app notifications** with unread count and mark-as-read.
- **Users, clinics and doctors** administration; one person can belong to more than one organisation and switch between
  them.
- **Audit log** screen for administrators.

**Accounts and access**

- **Sign-in with optional two-step verification** (authenticator app), password change and reset.
- **Role-based access** for reception, nurses, doctors, billing staff and administrators.
- **A separate demo organisation** with made-up patients that can be reset, so prospects can try the product with
  example data.

**Public website**

- Marketing pages for clinics, hospitals and chains, platform and features, pricing, contact, and the legal pages
  (privacy, terms, cookies, disclaimer).

## Architecture

```mermaid
flowchart LR
    subgraph Users["People"]
        STAFF["Clinic staff<br/>reception, nurse, doctor,<br/>billing, admin"]
        VISITOR["Website visitor"]
        PATIENT["Patient<br/>(shared prescription link)"]
    end

    subgraph Web["Web app (single-page app)"]
        SITE["Public website"]
        APP["Clinic app<br/>role-based screens"]
    end

    subgraph API["Backend API (modular monolith)"]
        AUTH["Auth, 2-step verification,<br/>roles and permissions"]
        MODS["Modules: patients, doctors,<br/>appointments, clinical, prescriptions,<br/>billing, reports, notifications"]
        AUDIT["Audit log writer"]
        PDF["PDF generator<br/>prescriptions, invoices"]
    end

    DB[("Relational database")]
    CACHE[("Cache and job queue")]
    WORKER["Background worker"]
    FILES["File storage<br/>documents, PDFs"]

    VISITOR --> SITE
    STAFF --> APP
    APP -- "HTTPS, JSON" --> AUTH
    APP --> MODS
    PATIENT -- "shared link" --> MODS
    AUTH --> DB
    MODS --> DB
    MODS --> AUDIT --> DB
    MODS --> PDF --> FILES
    MODS --> FILES
    MODS --> CACHE
    CACHE --> WORKER
    WORKER --> DB
```

Design rules that run through the code:

- **One backend, clear modules.** Each area (patients, appointments, clinical, billing and so on) has its own router,
  service, repository, models and schemas, so a module can be understood and tested on its own.
- **Organisation-aware.** Every request carries the active organisation, so one person can work for more than one
  clinic and switch between them.
- **Background work runs off the request path.** Slow jobs go to a queue and a separate worker.
- **Schema changes are versioned** migrations that can be rolled forward and back.

## Tech stack

| Layer | Technology |
|---|---|
| Backend | Python |
| Backend | FastAPI, Uvicorn |
| Backend | SQLAlchemy (async) with asyncpg, Alembic migrations |
| Backend | Pydantic, pydantic-settings |
| Backend | Celery background jobs, Redis client |
| Backend | pyotp (two-step codes), passlib with bcrypt (passwords) |
| Backend | ReportLab (PDFs) |
| Data | PostgreSQL; Redis for cache and job queue |
| Web | React, TypeScript, Vite |
| Web | Material UI |
| Web | TanStack Query, React Router, Zustand |
| Web | React Hook Form with Zod validation, Axios |
| Web | Recharts (reports), date-fns, Day.js |
| Mobile (planned) | Flutter |
| Tests | pytest with pytest-asyncio (API); Vitest and Playwright end-to-end (web) |
| CI | GitHub Actions |
| Local dev | Docker Compose |

## How we build

SolidCare is built by Solidev Electrosoft with an AI-assisted team. Each team member is an AI with one role:

- **Asha**, AI project manager
- **Arjun**, AI developer: picks up a ticket and opens a draft pull request
- **Kabir**, AI pull request reviewer
- **Meera**, AI tester
- **Naina**, AI growth lead

A person, Davinder, approves and merges every change. Nothing reaches production without that approval.

Team activity: https://github.com/erdavinder2307/ai-team-stats

## Sample module

[`sample/`](sample/) holds one small, self-contained Python module: an **appointment slot generator**. Give it a
doctor's working hours for a day, the slot length, any breaks and the existing bookings, and it returns the free slots
in order. Slots after a break start when the break ends, a slot is only offered if it fits completely, bookings of any
length block every slot they overlap (a booking that ends at 10:15 does not block the 10:15 slot), and slots that have
started or are too soon can be hidden with a lead time. It also finds the first free slot across several days. It is a
pure function of its inputs, with no clock, storage or network, and it refuses bad input with a clear error.
34 unit tests. Written fresh for this showcase; it is generic and is not product code.

```bash
python -m pip install pytest
python -m pytest sample -q
```

## License

The code in `sample/` is released under the [MIT License](LICENSE).
SolidCare itself, its name, design and source code, is proprietary to Solidev Electrosoft and is not covered by this
license.
