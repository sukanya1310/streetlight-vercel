# 💡 Streetlight Hub

### Brighter Streets, Safer Communities

<p align="center">
  A Smart Streetlight Fault Reporting and Tracking Platform
</p>

---

## 📌 About the Project

Streetlight Hub is a web-based application developed as part of the Social and Community Responsibility (SCR) project.

It provides a platform for citizens to report faulty streetlights and track the progress of their complaints.

The system connects users and administrators through a simple reporting process, helping improve streetlight maintenance and public safety.

## 🎯 Project Objectives

- Make streetlight fault reporting easier.
- Help users track complaint status.
- Improve communication between users and administrators.
- Encourage community participation.
- Support safer public spaces.

---

## 🚨 Problem Statement

Streetlights play an important role in maintaining safety in public areas. However, faulty or non-working streetlights can create problems for pedestrians and vehicle users.

People may face difficulties reporting these faults and following up on maintenance progress.

Streetlight Hub aims to solve this problem by providing a common online platform where users can report streetlight faults and track their complaint status.

---

## ✨ Key Features

### 👤 User Module
- User registration and login.
- Submit streetlight fault reports.
- Enter location and fault details.
- View submitted reports.
- Track complaint status.

### 🛠️ Admin Module
- Secure admin access.
- View reports submitted by all users.
- Search reports by location, report ID or fault type.
- Filter reports based on status.
- Update maintenance status.

### 📊 Dashboard
- Display report summary cards.
- View recent fault reports.
- View fault locations on the illustrative map.
- Monitor reported, in-progress and resolved complaints.

### 📌 Complaint Status
- **Reported** – New complaint submitted.
- **In Progress** – Maintenance work is ongoing.
- **Resolved** – Reported issue has been handled.

---

## 🛠️ Technology Stack

The Streetlight Hub website is developed using the following technologies:

| Technology | Purpose |
|---|---|
| HTML | Website structure |
| CSS | Website styling and design |
| JavaScript | Frontend functionality |
| Python | Backend programming |
| Flask | Backend framework and API |
| PostgreSQL | Database management |
| Neon | Cloud database hosting |
| Vercel | Website deployment |

### ⚙️ System Architecture

```text
       USER / ADMIN
            |
            v
       WEB BROWSER
     (HTML, CSS, JS)
            |
            v
        FLASK API
         (Python)
            |
            v
       POSTGRESQL
          (Neon)
            |
            v
      STORED DATA
```

---

## 🔄 How the System Works

Streetlight Hub follows a simple reporting and maintenance process.

### 👤 User Workflow

1. User opens the Streetlight Hub website.
2. User registers or logs into the account.
3. User submits a streetlight fault report.
4. User enters location, fault type, priority and notes.
5. User views the submitted report.
6. User tracks the complaint status.

### 🛠️ Admin Workflow

1. Admin logs into the admin account.
2. Admin views all submitted reports.
3. Admin searches or filters reports.
4. Admin reviews the fault details.
5. Admin updates the complaint status.
6. User can view the updated status.

### 📌 Complaint Lifecycle

```text
   Report Submitted
          |
          v
       REPORTED
          |
          v
     IN PROGRESS
          |
          v
       RESOLVED
```

---

## 🌐 Live Website

[Visit Streetlight Hub](https://streetlight-vercel-ag.vercel.app/)

---

## ⚙️ Installation and Setup

Follow these steps to run Streetlight Hub locally.

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the Project Folder

```bash
cd streetlight-hub
```

### 3. Install Required Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file and configure the required database connection and application settings.

### 5. Run the Application

```bash
python app.py
```

### 6. Open in Browser

Visit:

```text
http://127.0.0.1:5000
```

---

## 📂 Project Structure

The main application files include:

```text
Streetlight-Hub/
│
├── app.py
├── app.js
├── README.md
└── requirements.txt
```

### File Description

- **app.py** – Handles the Python Flask backend and API.
- **app.js** – Handles frontend JavaScript functionality.
- **README.md** – Contains project documentation.
- **requirements.txt** – Lists Python dependencies.

---

## 🚀 Future Enhancements

The following features can be added to improve Streetlight Hub in the future:

- **Live GPS Map:** Show the exact location of faulty streetlights.
- **Photo Upload:** Allow users to upload pictures of damaged streetlights.
- **Notifications:** Notify users when complaint status changes.
- **Mobile Application:** Develop an Android and iOS application.
- **Analytics:** Generate reports about streetlight faults and maintenance activities.

---

## 🌍 Social and Community Impact

Streetlight Hub aims to create a positive impact on society by:

- Encouraging people to take part in community development.
- Helping identify faulty streetlights.
- Supporting safer roads and public spaces.
- Improving communication between citizens and administrators.
- Promoting social responsibility through technology.
