# Nexlify DBMS

> **Enterprise Relational Database System | Integrity Controls, RBAC & Predictive BI**
> *A 27-table 3NF/BCNF MySQL architecture paired with a Python CLI featuring SHA-256 tamper-evident audit logging, role-based access control, and Scikit-Learn forecasting.*

## Overview

**Nexlify DBMS** is an enterprise-grade Relational Database Management System designed to unify human resources, sales, inventory, client relations, and performance tracking into a single, scalable framework. Built on a normalized **MySQL** foundation and paired with an interactive **Python** application, the system bridges strict relational database theory with practical operational controls, automated reporting, and predictive analytics.

## System Architecture & Integrity Flow

```text
┌─────────────────────────┐     ┌─────────────────────────┐     ┌─────────────────────────┐
│  Themed Python CLI      │ ──► │  RBAC Gatekeeper        │ ──► │  MySQL Core (27 Tables) │
│  (rich: Dark/Light/Neon)│     │  (5 Operational Roles)  │     │  3NF/BCNF + SQL Triggers│
└─────────────────────────┘     └─────────────────────────┘     └─────────────────────────┘
                                                                             │
┌─────────────────────────┐     ┌─────────────────────────┐                  │
│  PDF / Excel / CSV      │ ◄── │  Scikit-Learn Forecast  │ ◄────────────────┤
│  Reports & Charts       │     │  & Real-Time Analytics  │                  │
└─────────────────────────┘     └─────────────────────────┘                  ▼
                                                                ┌─────────────────────────┐
                                                                │  SHA-256 Tamper-Evident │
                                                                │  Immutable Audit Trail  │
                                                                └─────────────────────────┘
```

## Key Features

- **Comprehensive 27-Table Architecture:** Structured MySQL schema unifying HR, sales, inventory, client relations, and performance tracking.
- **Role-Based Access Control (RBAC):** Enforces least-privilege separation across five distinct user interfaces: **Admin**, **Manager**, **Employee**, **Client**, and **Applicant**.
- **Tamper-Evident Audit Logging:** Implements a blockchain-inspired audit trail using **SHA-256 cryptographic hashing** (`hashlib`) to record every `INSERT`, `UPDATE`, and `DELETE` operation.
- **Predictive Analytics:** Uses **Linear Regression** (`scikit-learn`) to recommend inventory reorder thresholds and forecast 30-day sales trends.
- **Interactive Visualizations:** Generates real-time operational charts, including sales treemaps, budget utilization bar charts, and attendance heatmaps.
- **Workflow Automation:** Automates routine operational tasks such as low-stock alerts and monthly payroll scheduling.
- **Dynamic Reporting & Export:** Compiles and exports structured analytical and audit reports to **PDF** (`reportlab`), **Excel** (`xlsxwriter`), and **CSV**.
- **Themed CLI Interface:** Interactive terminal interface powered by `rich` with customizable themes (**Dark**, **Light**, **Neon**).

## Database Design Principles

The schema balances strict relational integrity with production query performance:

- **Normalization Standard:** Normalized to **Third Normal Form (3NF)** and **Boyce-Codd Normal Form (BCNF)** across the core 27 tables to eliminate update anomalies and redundancy.
- **Calculated Denormalization:** Applies controlled denormalization in targeted read-heavy paths—such as storing `EMPLOYEE_COUNT` in `DEPARTMENTS` and pre-calculating `TOTAL_AMOUNT` in sales—to optimize query latency.
- **Automated SQL Triggers:** Enforces referential and business-logic integrity directly at the database layer—automatically adjusting inventory upon sales, updating applicant status on hire, and writing state transitions to the audit log.
- **Strategic Indexing:** Applies targeted indexes on high-frequency lookup columns (e.g., `Email`, `Date of Purchase`, `Job ID`) to accelerate retrieval.

## Security, DFIR & GRC Alignment

Beyond standard CRUD functionality, Nexlify embeds core security and auditability controls:

- **Forensic Log Integrity (DFIR / ISO 27001 `A.8.15`):** Hashing every state mutation with SHA-256 creates a tamper-evident audit trail, supporting post-incident reconstruction and unauthorized-modification detection.
- **Least-Privilege Access Control (NIST CSF 2.0 `PROTECT` / ISO 27001 `A.5.15`):** Five-tier RBAC isolates administrative, managerial, employee, and external client/applicant actions to minimize privilege abuse.
- **Automated Compliance Evidence:** Native SQL triggers paired with one-click PDF/Excel/CSV report exports ensure consistent, verifiable records for operational and financial audits.

## Technology Stack

| Component | Technology / Library |
| :--- | :--- |
| **Database** | MySQL |
| **Backend Language** | Python 3.x |
| **Database Connector** | `mysql-connector-python` |
| **Data Manipulation** | `pandas`, `numpy` |
| **Machine Learning** | `scikit-learn` |
| **Data Visualization** | `matplotlib`, `seaborn`, `plotly` |
| **CLI & UI Formatting** | `rich` |
| **Document Exporting** | `reportlab`, `xlsxwriter`, `csv` |
| **Security & Integrity** | `hashlib` (SHA-256), MySQL Triggers, RBAC |

## Installation & Setup

### 1. Clone the Repository

```bash
git clone [https://github.com/KIRAN-GITHUB123/nexlify.git](https://github.com/KIRAN-GITHUB123/nexlify.git)
cd nexlify
```

### 2. Configure the Database

Import the provided SQL schema into your MySQL instance to create the `nexlify` database, table relationships, indexes, and triggers:

```bash
mysql -u <username> -p < schema.sql
```

### 3. Set Environment Variables

Configure your MySQL credentials (`HOST`, `USER`, `PASSWORD`, `DATABASE`) in a `.env` file or inside the `DB_CONFIG` dictionary in `Nexlify.py`.

### 4. Install Dependencies

Ensure Python 3.x is installed, then install the required packages:

```bash
pip install mysql-connector-python pandas numpy scikit-learn matplotlib seaborn plotly rich reportlab xlsxwriter python-dotenv
```

### 5. Launch the Application

```bash
python Nexlify.py
```
