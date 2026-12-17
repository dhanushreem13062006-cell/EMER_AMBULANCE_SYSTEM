# 🚑 EMER AMBULANCE SYSTEM
### Smart Emergency Ambulance Management System

A web-based ambulance coordination prototype built with **Python, Flask, and SQLite**. The application lets a user submit an emergency request, allows a dispatcher to review and prioritize requests, manages ambulance records, and assigns the nearest available ambulance using GPS coordinates and a Haversine distance calculation.

> **Project status:** Academic/prototype project. It is not a certified emergency dispatch service and must not be used as a replacement for official emergency services.

---

## Table of Contents

- [Overview](#overview)
- [Problem Statement](#problem-statement)
- [Objectives](#objectives)
- [Implemented Features](#implemented-features)
- [Technology Stack](#technology-stack)
- [How the System Works](#how-the-system-works)
- [Project Structure](#project-structure)
- [Database Design](#database-design)
- [Application Routes and API](#application-routes-and-api)
- [Installation and Setup](#installation-and-setup)
- [Running the Application](#running-the-application)
- [Current Limitations](#current-limitations)
- [Future Enhancements](#future-enhancements)
- [Safety and Privacy](#safety-and-privacy)
- [Contributing](#contributing)
- [License](#license)

---

## Overview

EMER AMBULANCE is designed to demonstrate how a centralized web application can support emergency request handling and ambulance coordination. Patients can submit their details and emergency information through a web form. Dispatchers can view submitted requests, update their priority, and allocate an available ambulance based on the shortest calculated straight-line distance between the emergency location and registered ambulance coordinates.

The project uses Flask for the web application, SQLite for persistent data storage, and a simple HTML/CSS interface.

## Problem Statement

During an emergency, delays in collecting incident details and coordinating available ambulances can affect response efficiency. A centralized system can help organize patient requests, ambulance information, and dispatcher actions in one place.

This project demonstrates a software-based approach to recording emergency requests and supporting ambulance allocation.

## Objectives

- Provide a simple interface for submitting emergency requests.
- Store patient, ambulance, hospital, and emergency records in a database.
- Give dispatchers a consolidated view of incoming requests.
- Allow dispatchers to assign and update emergency priority.
- Register ambulances with driver and GPS coordinate details.
- Identify the nearest available ambulance using GPS coordinates.
- Expose basic JSON endpoints for system, ambulance, and hospital information.

## Implemented Features

| Module | Functionality |
|---|---|
| Home page | Introduces the system and provides navigation to the main modules. |
| Emergency request | Collects patient name, phone number, age, address, emergency type, and symptom description. |
| Dispatcher dashboard | Lists emergency requests and displays patient and assigned ambulance information. |
| Priority management | Allows a dispatcher to set a request to Critical, High, Medium, or Low. |
| Ambulance management | Registers ambulances with vehicle number, driver details, phone number, and GPS coordinates. |
| Nearest ambulance allocation | Calculates straight-line distance to available ambulances and assigns the closest one with valid coordinates. |
| Database initialization | Creates the patient, ambulance, hospital, and emergency tables when the application starts. |
| JSON endpoints | Provides system counts and ambulance/hospital records through API routes. |

**Important implementation note:** The interface mentions AI-based priority prediction, but the current Python code does not execute a trained machine-learning model. Priority is currently selected by the dispatcher. The current ambulance allocation uses a Haversine distance calculation; it does not calculate live road routes or traffic-aware ETAs.

## Technology Stack

- **Language:** Python
- **Web framework:** Flask
- **Frontend:** HTML5, CSS3, Jinja templates
- **Database:** SQLite
- **Distance calculation:** Python `math` module and the Haversine formula
- **Machine-learning package:** scikit-learn is imported in the current application code, but an ML prediction workflow is not yet implemented.
- **Development tools:** Visual Studio Code, Git, GitHub

## How the System Works

1. A user opens the web application and submits an emergency request.
2. The application validates the submitted patient details and stores the patient and emergency records in SQLite.
3. A dispatcher opens the dispatcher dashboard to review pending requests.
4. The dispatcher can update the priority of a request.
5. Ambulances can be registered with their vehicle, driver, and GPS details.
6. For an emergency record containing valid coordinates, the dispatcher can request ambulance allocation.
7. The application compares the emergency coordinates with available ambulance coordinates and assigns the nearest ambulance based on straight-line distance.
8. The emergency and ambulance statuses are updated in the database.

### Distance calculation

The allocation logic uses the Haversine formula to estimate the great-circle distance between two latitude/longitude points. This is a straight-line geographic estimate, not a road distance.

## Project Structure

```text
EMER_AMBULANCE_SYSTEM/
│
├── app.py                  # Flask application, routes, database logic
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── LICENSE                 # Project license
├── .gitignore              # Files excluded from Git
│
├── database/
│   └── emer_ambulance.db   # SQLite database
│
├── static/
│   └── style.css           # Application styles
│
└── templates/
    ├── index.html          # Home page
    ├── emergency.html      # Emergency request form
    ├── dispatcher.html     # Dispatcher dashboard
    ├── ambulances.html     # Ambulance registration and listing
    └── analytics.html      # Placeholder template
```

## Database Design

The application initializes the following SQLite tables:

| Table | Purpose | Main fields |
|---|---|---|
| `patients` | Stores patient details | id, name, phone, age, address |
| `ambulances` | Stores ambulance and driver details | id, vehicle_number, driver_name, phone, latitude, longitude, status |
| `hospitals` | Stores hospital information | id, name, address, latitude, longitude, available_beds, hospital_type |
| `emergencies` | Stores emergency requests and allocation details | id, patient_id, symptoms, latitude, longitude, priority, ambulance_id, hospital_id, status, created_at |

The database file is located at `database/emer_ambulance.db`. The application creates the tables on startup if they do not already exist.

## Application Routes and API

| Method | Route | Description |
|---|---|---|
| GET | `/` | Displays the home page. |
| GET | `/emergency` | Displays the emergency request form. |
| POST | `/emergency` | Validates and stores a patient and emergency request. |
| GET | `/dispatcher` | Displays emergency requests for the dispatcher. |
| POST | `/dispatcher/update/<emergency_id>` | Updates the priority of an emergency. |
| GET, POST | `/ambulances` | Displays registered ambulances and handles ambulance registration. |
| POST | `/dispatcher/allocate/<emergency_id>` | Allocates the nearest available ambulance when valid emergency coordinates exist. |
| GET | `/api/status` | Returns counts of patients, ambulances, hospitals, and emergencies. |
| GET | `/api/ambulances` | Returns ambulance records as JSON. |
| GET | `/api/hospitals` | Returns hospital records as JSON. |

## Installation and Setup

### Prerequisites

- Python 3.10 or later
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/dhanushreem13062006-cell/EMER_AMBULANCE_SYSTEM.git
cd EMER_AMBULANCE_SYSTEM
```

### 2. Create a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks script activation, allow it only for the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start the application

```bash
python app.py
```

When the server starts, open the local address shown in the terminal. With the current Flask configuration, the default address is:

**http://127.0.0.1:5000/**

To stop the development server, press `Ctrl + C` in the terminal.

## Running the Application

- **Home:** `http://127.0.0.1:5000/`
- **Emergency request:** `http://127.0.0.1:5000/emergency`
- **Dispatcher dashboard:** `http://127.0.0.1:5000/dispatcher`
- **Ambulance management:** `http://127.0.0.1:5000/ambulances`
- **System status API:** `http://127.0.0.1:5000/api/status`
- **Ambulances API:** `http://127.0.0.1:5000/api/ambulances`
- **Hospitals API:** `http://127.0.0.1:5000/api/hospitals`

For ambulance allocation to work, the emergency record must contain valid latitude and longitude values, and at least one available ambulance must have valid coordinates. The current emergency form/backend flow should be enhanced to capture and persist emergency coordinates before this workflow can be used end-to-end.

## Current Limitations

The following items should be addressed before considering this a production-ready application:

- Emergency latitude and longitude are read by the backend but are not currently saved when a request is created through the supplied form.
- The emergency form's coordinate inputs are currently outside the form element, so they are not submitted with the request.
- The dispatcher template contains a location table cell outside the emergency loop; the location display needs correction.
- The hospital table and JSON endpoint exist, but hospital registration, selection, and automatic hospital allocation are not implemented.
- The imported scikit-learn model class is not used for prediction; priority is manually set by the dispatcher.
- There is no live GPS device integration, road-network routing, traffic-aware ETA, authentication, or role-based access control.
- The Flask development server is configured with debug mode and must not be exposed publicly as a production server.

## Future Enhancements

- Implement and validate a machine-learning model for emergency severity support, with dispatcher oversight.
- Capture and persist emergency GPS coordinates reliably, with user consent and input validation.
- Integrate live ambulance location updates from authorized GPS devices.
- Add road-network routing and estimated arrival times using a suitable mapping service.
- Add hospital registration, capacity updates, and hospital selection workflows.
- Implement secure authentication and role-based access for dispatchers and administrators.
- Add request history, audit logs, notifications, and operational reports.
- Add automated tests, deployment configuration, and production-grade security controls.

## Safety and Privacy

This repository is an educational software prototype. It has not been validated for real emergency response, clinical triage, or production dispatch. Do not enter real patient information into a public or unsecured deployment. Use test data during development, protect database files, and obtain appropriate authorization before handling personal or location data.

**For an immediate emergency in India, call 112.** Do not rely on this prototype to request real-world emergency assistance.

## Contributing

Contributions and suggestions are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Commit your changes: `git commit -m "Add your feature"`.
4. Push the branch: `git push origin feature/your-feature`.
5. Open a Pull Request describing the change.

Please avoid committing personal data, local environment folders, credentials, or database files containing real records.

## License

This project is distributed under the license included in the [LICENSE](LICENSE) file. Review that file for the applicable terms.
