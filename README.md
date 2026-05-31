# Nexify DBMS v1.1

Nexify DBMS is an enterprise-grade Relational Database Management System designed to unify human resources, sales, inventory, client relations, and performance tracking into a single, scalable framework. Built on a robust MySQL foundation and paired with a feature-rich Python application, this system successfully bridges the gap between strict database theory and practical, real-world utility.

---

## Key Features

* **Comprehensive Database Architecture:** Powered by a carefully structured 27-table MySQL database covering all critical business operations.


* **Role-Based Access Control (RBAC):** Secure and distinct interfaces tailored for Admin, Manager, Employee, Client, and Applicant roles.


* **AI-Powered Predictive Analytics:** Leverages machine learning (Linear Regression via Scikit-Learn) to automatically suggest inventory reorder levels and forecast 30-day sales trends.


* **Immutable Audit Logging:** Implements a blockchain-inspired audit trail using SHA-256 cryptographic hashing to track every database insertion, update, and deletion securely.


* **Interactive Visualizations:** Generates rich, real-time data charts including sales treemaps, budget utilization bar charts, and attendance heatmaps.


* **Workflow Automation:** Features automated task scheduling for routine operations, such as triggering low-stock alerts and scheduling monthly payrolls.


* **Dynamic Reporting & Exporting:** Supports generating and exporting complex analytical reports into PDF, CSV, and Excel formats.


* **Themed CLI Interface:** Offers a highly interactive command-line interface built with the `rich` library, supporting customizable themes (Dark, Light, Neon).

---

## Technology Stack

| Component | Technology / Library |
| --- | --- |
| **Database** | MySQL

 |
| **Backend Language** | Python 3.x

 |
| **Database Connector** | `mysql-connector-python`<br> |
| **Data Manipulation** | `pandas`, `numpy`<br> |
| **Machine Learning** | `scikit-learn`<br> |
| **Data Visualization** | `matplotlib`, `seaborn`, `plotly`<br> |
| **CLI & UI Formatting** | `rich`<br> |
| **Document Exporting** | `reportlab`, `xlsxwriter`, `csv`<br> |
| **Security** | `hashlib` (SHA-256)

 |


## Database Design Principles

The database schema prioritizes data integrity and performance through rigorous design methodologies:

* **Normalization Standard:** The vast majority of the 27 tables are normalized to the Third Normal Form (3NF) and Boyce-Codd Normal Form (BCNF) to eliminate redundancy.


* **Calculated Denormalization:** Intentional denormalization is utilized in specific scenarios—such as storing `EMPLOYEE_COUNT` in the DEPARTMENTS table or calculating `TOTAL_AMOUNT` in sales—to optimize query performance and strike a balance between clean data and speed.


* **Automated Triggers:** SQL triggers are implemented to automatically update inventory stock upon sales, change application statuses when an employee is hired, and log state changes to the audit table.


* **Strategic Indexing:** Custom indexes are applied to frequently queried columns (like Emails, Dates of Purchase, and Job IDs) to ensure efficient data retrieval.


## Installation & Setup

**1. Clone the Repository**
Download the project source files to your local machine.

**2. Configure the Database**
Execute the provided SQL script to build the schema, establish relationships, and define triggers:

> Import the schema into your MySQL instance to create the `nexlify` database.
> 
> 

**3. Set Environment Variables**
Configure your database credentials (Host, User, Password, Database) within the Python script's `DB_CONFIG` dictionary or via a `.env` file.

**4. Install Dependencies**
Ensure Python 3.x is installed, then install the required libraries:

> `pip install mysql-connector-python pandas numpy scikit-learn matplotlib seaborn plotly rich reportlab xlsxwriter python-dotenv`
> 

**5. Launch the Application**
Run the main Python file to start the interactive CLI:

> `python main.py`
