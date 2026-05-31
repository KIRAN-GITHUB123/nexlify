import mysql.connector
from mysql.connector import Error
import random
import hashlib
import time
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.prompt import Prompt, Confirm
from sklearn.linear_model import LinearRegression
import pandas as pd
import csv
import sys
import uuid
import os
from dotenv import load_dotenv

# Table definitions aligned with schema and code usage
TABLES = {
    'EMPLOYEES': (['EMPLOYEE_ID', 'USERNAME', 'DEPT_ID', 'NAME', 'GENDER', 'DESIGNATION', 'SALARY', 'DATE_OF_BIRTH', 'DATE_OF_JOIN', 'EMAIL', 'PHONE', 'ADDRESS', 'EMPLOYEE_TYPE', 'STATUS'], 'EMP'),
    'PRODUCT_CATALOGUE': (['PRODUCT_ID', 'PRODUCT_NAME', 'PRICE', 'STOCK', 'CATEGORY', 'SUPPLIER_ID', 'REORDER_LEVEL'], 'PRD'),
    'SALES_TRANSACTIONS': (['TRANSACTION_ID', 'CLIENT_ID', 'PRODUCT_ID', 'QUANTITY', 'DATE_OF_PURCHASE', 'TOTAL_AMOUNT', 'PAYMENT_METHOD', 'STATUS', 'INVOICE_NO'], 'TRN'),
    'CLIENTS': (['CLIENT_ID', 'USERNAME', 'NAME', 'COMPANY', 'EMAIL', 'PHONE', 'ADDRESS', 'CONTRACT_START_DATE', 'CONTRACT_END_DATE', 'CREDIT_LIMIT'], 'CLI'),
    'DEPARTMENTS': (['DEPT_ID', 'DEPT_NAME', 'MANAGER_ID', 'BUDGET'], 'DEP'),
    'EMPLOYEE_BENEFITS': (['EMPLOYEE_ID', 'MEDICAL_ALLOWANCE', 'TRANSPORT_ALLOWANCE', 'HOUSING_ALLOWANCE', 'EFFECTIVE_DATE'], 'BEN'),
    'DEPENDENTS': (['DEPENDENT_ID', 'EMPLOYEE_ID', 'DEPENDENT_NAME', 'RELATION', 'GENDER', 'DATE_OF_BIRTH', 'MEDICAL_COVERAGE'], 'DEP'),
    'ONBOARDING': (['EMPLOYEE_ID', 'USERNAME', 'DEPT_ID', 'NAME', 'GENDER', 'DESIGNATION', 'SALARY', 'DATE_OF_BIRTH', 'DATE_OF_JOIN', 'EMAIL', 'PHONE', 'ADDRESS', 'EMPLOYEE_TYPE', 'ONBOARDING_STATUS', 'TRAINING_SCHEDULED', 'BACKGROUND_CHECK_STATUS', 'EXPECTED_START_DATE'], 'ONB'),
    'OFFBOARDING': (['OFFBOARDING_ID', 'EMPLOYEE_ID', 'NAME', 'DEPT_ID', 'TERMINATION_DATE', 'REASON', 'EXIT_INTERVIEW_NOTES'], 'OFF'),
    'CAREERS': (['JOB_ID', 'DESIGNATION', 'REQUIRED_EXPERIENCE', 'SALARY', 'POSTED_BY', 'DEPT_ID', 'CLOSING_DATE', 'JOB_TYPE', 'STATUS'], 'JOB'),
    'APPLICATIONS': (['APPLICATION_ID', 'JOB_ID', 'APPLICANT_NAME', 'EMAIL', 'PHONE', 'YEARS_OF_EXPERIENCE', 'STATUS'], 'APP'),
    'TRAINING': (['COURSE_ID', 'TITLE', 'DEPT_ID', 'DURATION_HOURS', 'TRAINER_ID', 'COST', 'MAX_PARTICIPANTS'], 'CRS'),
    'EMPLOYEE_TRAINING': (['EMPLOYEE_ID', 'COURSE_ID', 'STATUS', 'COMPLETION_DATE'], 'ETR'),
    'PAYROLL': (['PAYROLL_ID', 'EMPLOYEE_ID', 'PAY_PERIOD_START', 'PAY_PERIOD_END', 'GROSS_SALARY', 'DEDUCTIONS', 'PAYMENT_DATE', 'PAYMENT_STATUS'], 'PAY'),
    'PERFORMANCE_REVIEWS': (['REVIEW_ID', 'EMPLOYEE_ID', 'REVIEWER_ID', 'REVIEW_DATE', 'RATING', 'COMMENTS', 'REVIEW_TYPE'], 'REV'),
    'INVENTORY': (['INVENTORY_ID', 'PRODUCT_ID', 'QUANTITY_ADDED', 'QUANTITY_REMOVED', 'TRANSACTION_DATE', 'REASON', 'WAREHOUSE_LOCATION'], 'INV'),
    'CUSTOMER_SUPPORT': (['TICKET_ID', 'CLIENT_ID', 'EMPLOYEE_ID', 'ISSUE_DESCRIPTION', 'STATUS', 'OPEN_DATE', 'PRIORITY', 'RESOLUTION_DATE'], 'TKT'),
    'ATTENDANCE': (['ATTENDANCE_ID', 'EMPLOYEE_ID', 'ATTENDANCE_DATE', 'STATUS', 'HOURS_WORKED'], 'ATT'),
    'SUPPLIERS': (['SUPPLIER_ID', 'SUPPLIER_NAME', 'CONTACT_EMAIL', 'PHONE', 'ADDRESS'], 'SUP'),
    'AUDIT_LOGS': (['LOG_ID', 'TABLE_NAME', 'RECORD_ID', 'ACTION', 'USERNAME', 'ACTION_TIMESTAMP', 'OLD_VALUE', 'NEW_VALUE', 'AUDIT_HASH', 'PREV_HASH'], 'LOG'),
    'BUDGETS': (['BUDGET_ID', 'DEPT_ID', 'PROJECT_ID', 'BUDGET_YEAR', 'ALLOCATED_AMOUNT', 'SPENT_AMOUNT'], 'BUD'),
    'CONTRACTS': (['CONTRACT_ID', 'CLIENT_ID', 'SUPPLIER_ID', 'CONTRACT_TYPE', 'START_DATE', 'END_DATE', 'TOTAL_VALUE', 'TERMS'], 'CON'),
    'ASSETS': (['ASSET_ID', 'ASSET_NAME', 'DEPT_ID', 'PURCHASE_DATE', 'PURCHASE_COST', 'CURRENT_VALUE', 'STATUS'], 'AST'),
    'PROJECTS': (['PROJECT_ID', 'PROJECT_NAME', 'PROJECT_LEAD_ID', 'DEPT_ID', 'START_DATE', 'END_DATE', 'TOTAL_COST', 'STATUS', 'PROGRESS_PERCENT'], 'PRJ'),
    'USERS': (['USERNAME', 'PASSWORD', 'ROLE', 'FIRST_NAME', 'LAST_NAME', 'EMAIL', 'PHONE', 'STATUS', 'LAST_LOGIN'], 'USR')
}

console = Console()

# Database configuration
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': os.getenv('DB_PASSWORD'),
    'database': 'nexlify'
}

# Global settings
THEMES = {'dark': 'cyan', 'light': 'blue', 'neon': 'magenta'}
CURRENT_THEME = 'dark'
NOTIFICATIONS = []
DASHBOARD_DATA = {}
LAST_AUDIT_HASH = None
REPORT_TEMPLATES = {
    'employee_summary': "SELECT EMPLOYEE_ID, NAME, DESIGNATION, SALARY, DEPT_ID FROM EMPLOYEES WHERE STATUS = 'ACTIVE'",
    'sales_report': "SELECT TRANSACTION_ID, CLIENT_ID, TOTAL_AMOUNT, DATE_OF_PURCHASE FROM SALES_TRANSACTIONS WHERE STATUS = 'DELIVERED'",
    'budget_analysis': """
        SELECT d.DEPT_NAME, b.BUDGET_YEAR, b.ALLOCATED_AMOUNT, b.SPENT_AMOUNT, 
               (b.ALLOCATED_AMOUNT - b.SPENT_AMOUNT) AS REMAINING_BUDGET
        FROM BUDGETS b
        JOIN DEPARTMENTS d ON b.DEPT_ID = d.DEPT_ID
        WHERE b.BUDGET_YEAR = YEAR(CURDATE())
    """
}

# --- Core Utilities ---
def connect_db():
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        console.print(f"[{THEMES[CURRENT_THEME]}]Connected to Nexify DBMS v1.1[/]")
        return conn
    except Error as e:
        console.print(f"[red]Connection Error: {e}[/red]")
        sys.exit(1)

import hashlib
def login(conn, cursor):
    console.print(f"[{THEMES[CURRENT_THEME]}]=== Nexify DBMS v1.1 Login ===")
    username = Prompt.ask("Username")
    password = hashlib.sha256(Prompt.ask("Password", password=True).encode()).hexdigest()
    query = "SELECT ROLE FROM USERS WHERE USERNAME = %s AND PASSWORD = %s AND STATUS = 'ACTIVE'"
    cursor.execute(query, (username, password))
    result = cursor.fetchone()
    if result:
        role = result[0]
        cursor.execute("UPDATE USERS SET LAST_LOGIN = %s WHERE USERNAME = %s", (datetime.now(), username))
        conn.commit()
        console.print(f"[green]Login successful! Welcome, {username} ({role})[/green]")
        return username, role
    console.print("[red]Invalid username or password![/red]")
    return None

def generate_id(prefix, cursor):
    table_name = next((t for t, (_, p) in TABLES.items() if p == prefix), None)
    if not table_name:
        return f"{prefix}{random.randint(1000, 9999)}"
    id_field = TABLES[table_name][0][0]
    while True:
        record_id = f"{prefix}{random.randint(1000, 9999)}"
        sql = f"SELECT COUNT(*) FROM {table_name} WHERE {id_field} = %s"
        cursor.execute(sql, (record_id,))
        if cursor.fetchone()[0] == 0:
            return record_id

def display_table(rows, headers, title="Results"):
    table = Table(title=title, show_header=True, header_style="bold green")
    col_widths = [max(len(str(header)), max([len(str(row[i]) if row[i] is not None else "N/A") for row in rows] + [0])) for i, header in enumerate(headers)]
    for i, header in enumerate(headers):
        table.add_column(header, style="white", width=col_widths[i], overflow="fold")
    for row in rows:
        table.add_row(*[str(x) if x is not None else "N/A" for x in row])
    console.print(table)

def log_audit(conn, cursor, table_name, record_id, action, username, old_value=None, new_value=None):
    global LAST_AUDIT_HASH
    log_id = generate_id("LOG", cursor)
    if LAST_AUDIT_HASH is None:
        cursor.execute("SELECT AUDIT_HASH FROM AUDIT_LOGS ORDER BY ACTION_TIMESTAMP DESC LIMIT 1")
        result = cursor.fetchone()
        LAST_AUDIT_HASH = result[0] if result else "0" * 64
    data = f"{log_id}{table_name}{record_id}{action}{username}{old_value or ''}{new_value or ''}{LAST_AUDIT_HASH}"
    audit_hash = hashlib.sha256(data.encode()).hexdigest()
    query = """
    INSERT INTO AUDIT_LOGS (LOG_ID, TABLE_NAME, RECORD_ID, ACTION, USERNAME, ACTION_TIMESTAMP, OLD_VALUE, NEW_VALUE, AUDIT_HASH, PREV_HASH)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (log_id, table_name, record_id, action, username, datetime.now(), old_value, new_value, audit_hash, LAST_AUDIT_HASH)
    try:
        cursor.execute(query, values)
        conn.commit()
        LAST_AUDIT_HASH = audit_hash
        NOTIFICATIONS.append(f"Audit logged: {action} on {table_name} ({record_id})")
    except Error as e:
        console.print(f"[red]Audit Error: {e}[/red]")

def benchmark_query(cursor, query, params=None):
    start = time.perf_counter()
    cursor.execute(query, params)
    result = cursor.fetchall()
    elapsed = time.perf_counter() - start
    console.print(f"[cyan]Query executed in {elapsed:.3f} seconds[/cyan]")
    return result

def add_generic(conn, cursor, table_name, fields, prefix, username):
    if table_name not in TABLES:
        console.print(f"[red]Table {table_name} not accessible![/red]")
        return
    record_id = generate_id(prefix, cursor)
    values = [record_id]
    for field in fields[1:]:
        default = 'ACTIVE' if 'STATUS' in field else str(datetime.now().date()) if '_DATE' in field else None
        value = Prompt.ask(f"{field}", default=default)
        values.append(value or None)
    sql = f"INSERT INTO {table_name} ({', '.join(fields)}) VALUES ({', '.join(['%s'] * len(fields))})"
    console.print(f"[cyan]SQL: {sql} with values {values}[/cyan]")
    try:
        cursor.execute(sql, values)
        conn.commit()
        log_audit(conn, cursor, table_name, record_id, "INSERT", username)
        console.print(f"[green]Added {record_id} to {table_name}[/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def view_generic(cursor, table_name, fields, username, role):
    if table_name not in TABLES:
        console.print(f"[red]Table {table_name} not accessible![/red]")
        return
    sql = f"SELECT {', '.join(fields)} FROM {table_name}"
    params = None
    if role == 'EMPLOYEE' and table_name == 'EMPLOYEES':
        sql += " WHERE USERNAME = %s"
        params = (username,)
    elif role == 'CLIENT' and table_name == 'CLIENTS':
        sql += " WHERE USERNAME = %s"
        params = (username,)
    console.print(f"[cyan]SQL: {sql} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, sql, params)
    display_table(rows, fields, f"{table_name} Records")

def update_generic(conn, cursor, table_name, fields, prefix, username, role):
    if table_name not in TABLES:
        console.print(f"[red]Table {table_name} not accessible![/red]")
        return
    id_field = fields[0]
    record_id = Prompt.ask(f"{id_field}")
    sql_select = f"SELECT {', '.join(fields)} FROM {table_name} WHERE {id_field} = %s"
    params = [record_id]
    if role == 'EMPLOYEE' and table_name == 'EMPLOYEES':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    elif role == 'CLIENT' and table_name == 'CLIENTS':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    console.print(f"[cyan]SQL: {sql_select} with {params}[/cyan]")
    cursor.execute(sql_select, params)
    old_data = cursor.fetchone()
    if not old_data:
        console.print(f"[red]{table_name} record not found![/red]")
        return
    display_table([old_data], fields, "Current Data")
    allowed_fields = fields[1:] if role == 'ADMIN' else ['NAME', 'EMAIL', 'PHONE', 'ADDRESS']
    field = Prompt.ask("Field to update", choices=[f for f in fields[1:] if f in allowed_fields])
    value = Prompt.ask(f"New {field}")
    sql_fetch = f"SELECT {field} FROM {table_name} WHERE {id_field} = %s"
    console.print(f"[cyan]SQL: {sql_fetch} with {record_id}[/cyan]")
    cursor.execute(sql_fetch, (record_id,))
    old_value = cursor.fetchone()[0]
    sql = f"UPDATE {table_name} SET {field} = %s WHERE {id_field} = %s"
    update_params = [value, record_id]
    if role == 'EMPLOYEE' and table_name == 'EMPLOYEES':
        sql += " AND USERNAME = %s"
        update_params.append(username)
    elif role == 'CLIENT' and table_name == 'CLIENTS':
        sql += " AND USERNAME = %s"
        update_params.append(username)
    console.print(f"[cyan]SQL: {sql} with {update_params}[/cyan]")
    try:
        cursor.execute(sql, update_params)
        conn.commit()
        log_audit(conn, cursor, table_name, record_id, "UPDATE", username, str(old_value), value)
        console.print(f"[green]Updated {record_id} in {table_name}[/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def delete_generic(conn, cursor, table_name, fields, prefix, username, role):
    if table_name not in TABLES:
        console.print(f"[red]Table {table_name} not accessible![/red]")
        return
    id_field = fields[0]
    record_id = Prompt.ask(f"{id_field}")
    sql_select = f"SELECT {fields[1]} FROM {table_name} WHERE {id_field} = %s"
    params = [record_id]
    if role == 'EMPLOYEE' and table_name == 'EMPLOYEES':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    elif role == 'CLIENT' and table_name == 'CLIENTS':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    console.print(f"[cyan]SQL: {sql_select} with {params}[/cyan]")
    cursor.execute(sql_select, params)
    record = cursor.fetchone()
    if not record:
        console.print(f"[red]{table_name} record not found![/red]")
        return
    if Confirm.ask(f"Delete {record[0]} ({record_id}) from {table_name}?"):
        sql = f"DELETE FROM {table_name} WHERE {id_field} = %s"
        delete_params = [record_id]
        if role == 'EMPLOYEE' and table_name == 'EMPLOYEES':
            sql += " AND USERNAME = %s"
            delete_params.append(username)
        elif role == 'CLIENT' and table_name == 'CLIENTS':
            sql += " AND USERNAME = %s"
            delete_params.append(username)
        console.print(f"[cyan]SQL: {sql} with {delete_params}[/cyan]")
        try:
            cursor.execute(sql, delete_params)
            conn.commit()
            log_audit(conn, cursor, table_name, record_id, "DELETE", username)
            console.print(f"[green]Deleted {record_id} from {table_name}[/green]")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def visualize_data(data, x_label, y_label, title, plot_type='plot'):
    plt.figure(figsize=(10, 6))
    if plot_type == 'plot':
        x = [row[0] for row in data]
        y = [row[1] for row in data]
        plt.plot(x, y, marker='o', color='blue', label=y_label)
    elif plot_type == 'bar':
        x = [row[0] for row in data]
        y = [row[1] for row in data]
        plt.bar(x, y, color='purple')
    plt.xlabel(x_label)
    plt.ylabel(y_label)
    plt.title(title)
    plt.grid(True)
    if plot_type == 'plot':
        plt.legend()
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig(f"{title.lower().replace(' ', '_')}.png")
    plt.close()

def update_dashboard(cursor, role, username):
    if role != 'ADMIN':
        console.print("[yellow]Dashboard access restricted to ADMIN![/yellow]")
        return
    DASHBOARD_DATA['active_employees'] = benchmark_query(cursor, "SELECT COUNT(*) FROM EMPLOYEES WHERE STATUS = 'ACTIVE'")[0][0]
    DASHBOARD_DATA['total_sales'] = benchmark_query(cursor, "SELECT SUM(TOTAL_AMOUNT) FROM SALES_TRANSACTIONS WHERE STATUS = 'DELIVERED'")[0][0] or 0
    DASHBOARD_DATA['open_tickets'] = benchmark_query(cursor, "SELECT COUNT(*) FROM CUSTOMER_SUPPORT WHERE STATUS = 'OPEN'")[0][0]
    table = Table(title="Dashboard", show_header=True, header_style="bold magenta")
    table.add_column("Metric"), table.add_column("Value")
    for key, value in DASHBOARD_DATA.items():
        table.add_row(key.replace('_', ' ').title(), str(value))
    console.print(table)
    NOTIFICATIONS.append("Dashboard updated")

def export_report(cursor, report_name, role):
    if role != 'ADMIN':
        console.print("[yellow]Report export restricted to ADMIN![/yellow]")
        return
    if report_name not in REPORT_TEMPLATES:
        console.print("[red]Report template not found![/red]")
        return
    rows = benchmark_query(cursor, REPORT_TEMPLATES[report_name])
    headers = [desc[0] for desc in cursor.description]
    filename = f"{report_name}_{int(time.time())}.csv"
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    console.print(f"[green]Report exported to {filename}[/green]")

# --- New Complex Query Functions ---
def department_performance_analysis(cursor, role):
    if role != 'ADMIN':
        console.print("[yellow]Department analysis restricted to ADMIN![/yellow]")
        return
    sql = """
    SELECT d.DEPT_NAME, 
           AVG(pr.RATING) AS AVG_PERFORMANCE_RATING,
           AVG(p.PROGRESS_PERCENT) AS AVG_PROJECT_PROGRESS,
           COUNT(DISTINCT e.EMPLOYEE_ID) AS EMPLOYEE_COUNT,
           SUM(b.SPENT_AMOUNT) AS TOTAL_BUDGET_SPENT
    FROM DEPARTMENTS d
    LEFT JOIN EMPLOYEES e ON d.DEPT_ID = e.DEPT_ID
    LEFT JOIN PERFORMANCE_REVIEWS pr ON e.EMPLOYEE_ID = pr.EMPLOYEE_ID
    LEFT JOIN PROJECTS p ON d.DEPT_ID = p.DEPT_ID
    LEFT JOIN BUDGETS b ON d.DEPT_ID = b.DEPT_ID
    GROUP BY d.DEPT_NAME
    HAVING EMPLOYEE_COUNT > 0
    ORDER BY AVG_PERFORMANCE_RATING DESC
    """
    console.print(f"[cyan]SQL: {sql}[/cyan]")
    rows = benchmark_query(cursor, sql)
    display_table(rows, ["Department", "Avg Rating", "Avg Project Progress", "Employee Count", "Budget Spent"], "Department Performance")
    if Confirm.ask("Visualize department performance?"):
        data = [(row[0], row[1]) for row in rows]
        visualize_data(data, "Department", "Average Rating", "Department Performance Ratings", plot_type='bar')

def employee_retention_analysis(cursor, role):
    if role != 'ADMIN':
        console.print("[yellow]Retention analysis restricted to ADMIN![/yellow]")
        return
    sql = """
    SELECT d.DEPT_NAME, 
           COUNT(e.EMPLOYEE_ID) AS TOTAL_EMPLOYEES,
           AVG(DATEDIFF(CURDATE(), e.DATE_OF_JOIN)/365.25) AS AVG_YEARS_OF_SERVICE,
           COUNT(o.EMPLOYEE_ID) AS OFFBOARDED_COUNT,
           (COUNT(o.EMPLOYEE_ID) / COUNT(e.EMPLOYEE_ID) * 100) AS TURNOVER_RATE
    FROM DEPARTMENTS d
    LEFT JOIN EMPLOYEES e ON d.DEPT_ID = e.DEPT_ID
    LEFT JOIN OFFBOARDING o ON e.EMPLOYEE_ID = o.EMPLOYEE_ID
    GROUP BY d.DEPT_NAME
    HAVING TOTAL_EMPLOYEES > 0
    ORDER BY TURNOVER_RATE DESC
    """
    console.print(f"[cyan]SQL: {sql}[/cyan]")
    rows = benchmark_query(cursor, sql)
    display_table(rows, ["Department", "Total Employees", "Avg Years of Service", "Offboarded Count", "Turnover Rate (%)"], "Employee Retention Analysis")
    if Confirm.ask("Visualize turnover rates?"):
        data = [(row[0], row[4]) for row in rows]
        visualize_data(data, "Department", "Turnover Rate (%)", "Department Turnover Rates", plot_type='bar')

def sales_performance_by_client(cursor, role, username):
    sql = """
    SELECT c.NAME, c.COMPANY, 
           COUNT(st.TRANSACTION_ID) AS TOTAL_TRANSACTIONS,
           SUM(st.TOTAL_AMOUNT) AS TOTAL_SALES,
           AVG(st.TOTAL_AMOUNT) AS AVG_SALE_AMOUNT,
           MAX(co.TOTAL_VALUE) AS CONTRACT_VALUE
    FROM CLIENTS c
    LEFT JOIN SALES_TRANSACTIONS st ON c.CLIENT_ID = st.CLIENT_ID
    LEFT JOIN CONTRACTS co ON c.CLIENT_ID = co.CLIENT_ID
    """
    params = None
    if role == 'CLIENT':
        sql += " WHERE c.USERNAME = %s"
        params = (username,)
    else:
        sql += " WHERE st.STATUS = 'DELIVERED'"
    sql += """
    GROUP BY c.CLIENT_ID, c.NAME, c.COMPANY
    HAVING TOTAL_TRANSACTIONS > 0
    ORDER BY TOTAL_SALES DESC
    """
    if role != 'CLIENT':
        sql += " LIMIT 10"
    console.print(f"[cyan]SQL: {sql} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, sql, params)
    display_table(rows, ["Client Name", "Company", "Total Transactions", "Total Sales", "Avg Sale Amount", "Contract Value"], "Client Sales Performance")
    if role == 'ADMIN' and Confirm.ask("Visualize client sales?"):
        data = [(row[0], row[3]) for row in rows]
        visualize_data(data, "Client", "Total Sales", "Top Client Sales", plot_type='bar')

def training_impact_analysis(cursor, role):
    if role not in ['ADMIN', 'EMPLOYEE']:
        console.print("[yellow]Training analysis restricted to ADMIN and EMPLOYEE![/yellow]")
        return
    sql = """
    SELECT t.TITLE, 
           COUNT(DISTINCT et.EMPLOYEE_ID) AS PARTICIPANTS,
           AVG(pr.RATING) AS AVG_POST_TRAINING_RATING,
           AVG(pr2.RATING) AS AVG_PRE_TRAINING_RATING,
           (AVG(pr.RATING) - AVG(pr2.RATING)) AS RATING_IMPROVEMENT
    FROM TRAINING t
    JOIN EMPLOYEE_TRAINING et ON t.COURSE_ID = et.COURSE_ID
    JOIN PERFORMANCE_REVIEWS pr ON et.EMPLOYEE_ID = pr.EMPLOYEE_ID
    JOIN PERFORMANCE_REVIEWS pr2 ON et.EMPLOYEE_ID = pr2.EMPLOYEE_ID
    WHERE pr.REVIEW_DATE > et.COMPLETION_DATE
    AND pr2.REVIEW_DATE < et.COMPLETION_DATE
    GROUP BY t.TITLE
    HAVING PARTICIPANTS > 0
    ORDER BY RATING_IMPROVEMENT DESC
    """
    console.print(f"[cyan]SQL: {sql}[/cyan]")
    rows = benchmark_query(cursor, sql)
    display_table(rows, ["Training Title", "Participants", "Post-Training Rating", "Pre-Training Rating", "Rating Improvement"], "Training Impact Analysis")
    if Confirm.ask("Visualize training impact?"):
        data = [(row[0], row[4]) for row in rows]
        visualize_data(data, "Training", "Rating Improvement", "Training Impact on Performance", plot_type='bar')

# --- Employee Management ---
def add_employee(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Add employee restricted to ADMIN![/yellow]")
        return
    emp_id = generate_id("EMP", cursor)
    emp_username = Prompt.ask("Username")
    dept_id = Prompt.ask("Department ID (e.g., D1)")
    name = Prompt.ask("Name")
    gender = Prompt.ask("Gender (M/F)", choices=["M", "F"])
    designation = Prompt.ask("Designation")
    salary = float(Prompt.ask("Salary"))
    dob = Prompt.ask("Date of Birth (YYYY-MM-DD)")
    doj = Prompt.ask("Expected Start Date (YYYY-MM-DD)")
    email = Prompt.ask("Email")
    phone = Prompt.ask("Phone")
    address = Prompt.ask("Address", default="N/A")
    employee_type = Prompt.ask("Employee Type", choices=['FULL_TIME', 'PART_TIME', 'CONTRACT'], default='FULL_TIME')

    sql_ai = "SELECT AVG(SALARY) FROM EMPLOYEES WHERE DESIGNATION = %s"
    console.print(f"[cyan]SQL: {sql_ai} with {designation}[/cyan]")
    cursor.execute(sql_ai, (designation,))
    avg_salary = cursor.fetchone()[0]
    if avg_salary:
        console.print(f"[yellow]AI Suggestion: Average salary for {designation} is ${avg_salary:.2f}[/]")

    onboard_query = """
    INSERT INTO ONBOARDING (EMPLOYEE_ID, USERNAME, DEPT_ID, NAME, GENDER, DESIGNATION, SALARY, DATE_OF_BIRTH, DATE_OF_JOIN, EMAIL, PHONE, ADDRESS, EMPLOYEE_TYPE, ONBOARDING_STATUS, TRAINING_SCHEDULED, BACKGROUND_CHECK_STATUS, EXPECTED_START_DATE)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'PENDING', %s, 'PENDING', %s)
    """
    values = (emp_id, emp_username, dept_id, name, gender, designation, salary, dob, doj, email, phone, address, employee_type, 1, doj)
    console.print(f"[cyan]SQL: {onboard_query} with {values}[/cyan]")
    try:
        cursor.execute(onboard_query, values)
        conn.commit()
        log_audit(conn, cursor, "ONBOARDING", emp_id, "INSERT", username)
        NOTIFICATIONS.append(f"New employee {name} added to onboarding!")
        console.print(f"[green]Employee {name} added to onboarding![/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def complete_onboarding(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Complete onboarding restricted to ADMIN![/yellow]")
        return
    emp_id = Prompt.ask("Employee ID to complete onboarding")
    sql_select = "SELECT EMPLOYEE_ID, NAME, ONBOARDING_STATUS FROM ONBOARDING WHERE EMPLOYEE_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {emp_id}[/cyan]")
    cursor.execute(sql_select, (emp_id,))
    record = cursor.fetchone()
    if not record:
        console.print(f"[red]Onboarding record not found![/red]")
        return
    display_table([record], ["EMPLOYEE_ID", "NAME", "ONBOARDING_STATUS"], "Current Onboarding Data")
    if record[2] == 'COMPLETED':
        console.print(f"[yellow]Onboarding already completed for {record[1]}![/yellow]")
        return
    training_completed = Confirm.ask("Training completed?")
    bg_check = Prompt.ask("Background check status", choices=['COMPLETED', 'FAILED'], default='COMPLETED')
    if bg_check == 'FAILED':
        status = 'REJECTED'
    else:
        status = 'COMPLETED'
    sql = "UPDATE ONBOARDING SET ONBOARDING_STATUS = %s, TRAINING_SCHEDULED = %s, BACKGROUND_CHECK_STATUS = %s WHERE EMPLOYEE_ID = %s"
    console.print(f"[cyan]SQL: {sql} with ({status}, {training_completed}, {bg_check}, {emp_id})[/cyan]")
    try:
        cursor.execute(sql, (status, training_completed, bg_check, emp_id))
        conn.commit()
        log_audit(conn, cursor, "ONBOARDING", emp_id, "UPDATE", username, "PENDING", status)
        console.print(f"[green]Onboarding {status.lower()} for {record[1]}![/green]")
        if status == 'COMPLETED':
            NOTIFICATIONS.append(f"Employee {record[1]} onboarding completed!")
        else:
            NOTIFICATIONS.append(f"Employee {record[1]} onboarding rejected!")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def update_employee(conn, cursor, username, role):
    if role not in ['ADMIN', 'EMPLOYEE']:
        console.print("[yellow]Update employee restricted to ADMIN and EMPLOYEE![/yellow]")
        return
    emp_id = Prompt.ask("Employee ID to update")
    sql_select = "SELECT EMPLOYEE_ID, NAME, DESIGNATION, DEPT_ID, SALARY, STATUS FROM EMPLOYEES WHERE EMPLOYEE_ID = %s"
    params = [emp_id]
    if role == 'EMPLOYEE':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    console.print(f"[cyan]SQL: {sql_select} with {params}[/cyan]")
    cursor.execute(sql_select, params)
    old_data = cursor.fetchone()
    if not old_data:
        console.print("[red]Employee not found![/red]")
        return
    display_table([old_data], ["EMPLOYEE_ID", "NAME", "DESIGNATION", "DEPT_ID", "SALARY", "STATUS"], "Current Data")
    allowed_fields = ['NAME', 'DESIGNATION', 'SALARY', 'DEPT_ID'] if role == 'ADMIN' else ['NAME', 'ADDRESS', 'PHONE', 'EMAIL']
    field = Prompt.ask("Field to update", choices=allowed_fields)
    value = Prompt.ask(f"New {field}")
    sql_fetch = f"SELECT {field} FROM EMPLOYEES WHERE EMPLOYEE_ID = %s"
    console.print(f"[cyan]SQL: {sql_fetch} with {emp_id}[/cyan]")
    cursor.execute(sql_fetch, (emp_id,))
    old_value = cursor.fetchone()[0]
    sql = f"UPDATE EMPLOYEES SET {field} = %s WHERE EMPLOYEE_ID = %s"
    update_params = [value, emp_id]
    if role == 'EMPLOYEE':
        sql += " AND USERNAME = %s"
        update_params.append(username)
    console.print(f"[cyan]SQL: {sql} with {update_params}[/cyan]")
    try:
        cursor.execute(sql, update_params)
        conn.commit()
        log_audit(conn, cursor, "EMPLOYEES", emp_id, "UPDATE", username, str(old_value), value)
        console.print(f"[green]Employee {emp_id} updated![/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def terminate_employee(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Terminate employee restricted to ADMIN![/yellow]")
        return
    emp_id = Prompt.ask("Employee ID to terminate")
    sql_select = "SELECT EMPLOYEE_ID, NAME, STATUS FROM EMPLOYEES WHERE EMPLOYEE_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {emp_id}[/cyan]")
    cursor.execute(sql_select, (emp_id,))
    record = cursor.fetchone()
    if not record:
        console.print("[red]Employee not found![/red]")
        return
    if record[2] == 'TERMINATED':
        console.print(f"[yellow]Employee {record[1]} already terminated![/yellow]")
        return
    display_table([record], ["EMPLOYEE_ID", "NAME", "STATUS"], "Current Data")
    reason = Prompt.ask("Termination reason", choices=['RESIGNATION', 'TERMINATION', 'RETIREMENT'])
    notes = Prompt.ask("Exit interview notes", default=None)
    if Confirm.ask(f"Terminate {record[1]} ({emp_id})?"):
        sql = "UPDATE EMPLOYEES SET STATUS = 'TERMINATED' WHERE EMPLOYEE_ID = %s"
        console.print(f"[cyan]SQL: {sql} with {emp_id}[/cyan]")
        try:
            cursor.execute(sql, (emp_id,))
            conn.commit()
            log_audit(conn, cursor, "EMPLOYEES", emp_id, "UPDATE", username, "ACTIVE", "TERMINATED")
            console.print(f"[green]Employee {emp_id} terminated![/green]")
            NOTIFICATIONS.append(f"Employee {record[1]} terminated: {reason}")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def delete_employee(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Delete employee restricted to ADMIN![/yellow]")
        return
    emp_id = Prompt.ask("Employee ID to delete")
    sql_select = "SELECT NAME FROM EMPLOYEES WHERE EMPLOYEE_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {emp_id}[/cyan]")
    cursor.execute(sql_select, (emp_id,))
    name = cursor.fetchone()
    if not name:
        console.print("[red]Employee not found![/red]")
        return
    if Confirm.ask(f"Delete {name[0]} ({emp_id})?"):
        sql = "DELETE FROM EMPLOYEES WHERE EMPLOYEE_ID = %s"
        console.print(f"[cyan]SQL: {sql} with {emp_id}[/cyan]")
        try:
            cursor.execute(sql, (emp_id,))
            conn.commit()
            log_audit(conn, cursor, "EMPLOYEES", emp_id, "DELETE", username)
            console.print(f"[green]Employee {emp_id} deleted![/green]")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def view_employees(cursor, role, username, search=None):
    query = "SELECT EMPLOYEE_ID, USERNAME, DEPT_ID, NAME, GENDER, DESIGNATION, SALARY, DATE_OF_BIRTH, DATE_OF_JOIN, EMAIL, PHONE, ADDRESS, EMPLOYEE_TYPE, STATUS FROM EMPLOYEES"
    params = None
    if role == 'EMPLOYEE':
        query += " WHERE USERNAME = %s"
        params = (username,)
    elif role == 'ADMIN' and search:
        query += " WHERE NAME LIKE %s OR EMPLOYEE_ID = %s"
        params = (f"%{search}%", search)
    console.print(f"[cyan]SQL: {query} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, query, params)
    headers = ["ID", "Username", "Dept", "Name", "Gender", "Role", "Salary", "DOB", "DOJ", "Email", "Phone", "Address", "Type", "Status"]
    display_table(rows, headers, "Employee Records")
    if role == 'ADMIN' and Confirm.ask("Visualize salary distribution?"):
        salaries = [row[6] for row in rows]
        plt.figure(figsize=(8, 6))
        plt.hist(salaries, bins=10, color='green', edgecolor='black')
        plt.title("Salary Distribution")
        plt.xlabel("Salary")
        plt.ylabel("Count")
        plt.savefig('salary_distribution.png')
        plt.close()
        
def employee_leaderboard(cursor, role):
    if role != 'ADMIN':
        console.print("[yellow]Leaderboard restricted to ADMIN![/yellow]")
        return
    rows = benchmark_query(cursor, """
    SELECT e.NAME, AVG(pr.RATING), COUNT(pr.REVIEW_ID) 
    FROM EMPLOYEES e 
    JOIN PERFORMANCE_REVIEWS pr ON e.EMPLOYEE_ID = pr.EMPLOYEE_ID 
    GROUP BY e.EMPLOYEE_ID, e.NAME 
    ORDER BY AVG(pr.RATING) DESC LIMIT 5
    """)
    display_table(rows, ["Name", "Avg Rating", "Reviews"], "Employee Leaderboard")
    if rows:
        console.print(f"[gold1]Badge Awarded: Top Performer to {rows[0][0]}![/gold1]")

def employee_menu(role, username):
    console.print(f"\n[bold yellow]Employee Operations ({role})[/]")
    options = []
    if role == 'ADMIN':
        options = [
            "1. View Employees", "2. Add Employee", "3. Complete Onboarding",
            "4. Update Employee", "5. Terminate Employee", "6. Delete Employee",
            "7. Leaderboard", "8. Retention Analysis", "9. Back"
        ]
    elif role == 'EMPLOYEE':
        options = [
            "1. View My Profile", "2. Update My Profile", "3. Back"
        ]
    else:
        console.print("[yellow]No employee operations available![/yellow]")
        return '9'
    for opt in options:
        console.print(opt)
    return Prompt.ask("Choose an action", choices=[str(i) for i in range(1, len(options) + 1)])

# --- Job Applications for Applicants ---
def view_jobs(cursor):
    query = "SELECT JOB_ID, DESIGNATION, REQUIRED_EXPERIENCE, SALARY, DEPT_ID, CLOSING_DATE, JOB_TYPE, STATUS FROM CAREERS WHERE STATUS = 'OPEN'"
    console.print(f"[cyan]SQL: {query}[/cyan]")
    rows = benchmark_query(cursor, query)
    headers = ["Job ID", "Designation", "Experience", "Salary", "Dept", "Closing Date", "Type", "Status"]
    display_table(rows, headers, "Open Job Postings")

def apply_job(conn, cursor, username):
    cursor.execute("SELECT JOB_ID, DESIGNATION FROM CAREERS WHERE STATUS = 'OPEN'")
    jobs = cursor.fetchall()
    if not jobs:
        console.print("[yellow]No open jobs available![/yellow]")
        return
    display_table(jobs, ["Job ID", "Designation"], "Open Jobs")
    job_id = Prompt.ask("Job ID to apply for")
    if not any(j[0] == job_id for j in jobs):
        console.print("[red]Invalid Job ID![/red]")
        return
    cursor.execute("SELECT FIRST_NAME, LAST_NAME, EMAIL, PHONE FROM USERS WHERE USERNAME = %s", (username,))
    user_data = cursor.fetchone()
    if not user_data:
        console.print("[red]User data not found![/red]")
        return
    name = f"{user_data[0]} {user_data[1]}"
    email = user_data[2]
    phone = user_data[3]
    years_experience = int(Prompt.ask("Years of Experience"))
    application_id = generate_id("APP", cursor)
    query = """
    INSERT INTO APPLICATIONS (APPLICATION_ID, JOB_ID, APPLICANT_NAME, EMAIL, PHONE, YEARS_OF_EXPERIENCE, STATUS)
    VALUES (%s, %s, %s, %s, %s, %s, 'PENDING')
    """
    values = (application_id, job_id, name, email, phone, years_experience)
    console.print(f"[cyan]SQL: {query} with {values}[/cyan]")
    try:
        cursor.execute(query, values)
        conn.commit()
        log_audit(conn, cursor, "APPLICATIONS", application_id, "INSERT", username)
        console.print(f"[green]Application {application_id} submitted![/green]")
        NOTIFICATIONS.append(f"New application by {name} for job {job_id}")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def view_applications(cursor, username, role):
    query = "SELECT APPLICATION_ID, JOB_ID, APPLICANT_NAME, EMAIL, YEARS_OF_EXPERIENCE, STATUS FROM APPLICATIONS"
    params = None
    if role == 'APPLICANT':
        query += " WHERE EMAIL = (SELECT EMAIL FROM USERS WHERE USERNAME = %s)"
        params = (username,)
    console.print(f"[cyan]SQL: {query} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, query, params)
    headers = ["ID", "Job ID", "Name", "Email", "Experience", "Status"]
    display_table(rows, headers, "Job Applications")

# --- Sales and Inventory Management ---
def add_product(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Add product restricted to ADMIN![/yellow]")
        return
    product_id = generate_id("PRD", cursor)
    product_name = Prompt.ask("Product Name")
    price = float(Prompt.ask("Price"))
    stock = int(Prompt.ask("Initial Stock"))
    category = Prompt.ask("Category")
    cursor.execute("SELECT SUPPLIER_ID, SUPPLIER_NAME FROM SUPPLIERS")
    suppliers = cursor.fetchall()
    display_table(suppliers, ["ID", "Name"], "Suppliers")
    supplier_id = Prompt.ask("Supplier ID")
    
    cursor.execute("SELECT STOCK, QUANTITY_ADDED FROM INVENTORY WHERE PRODUCT_ID IN (SELECT PRODUCT_ID FROM PRODUCT_CATALOGUE WHERE CATEGORY = %s)", (category,))
    data = cursor.fetchall()
    if data:
        X = np.array([row[0] for row in data]).reshape(-1, 1)
        y = np.array([row[1] for row in data])
        model = LinearRegression().fit(X, y)
        suggested_reorder = max(10, int(model.predict([[stock]])[0]))
        reorder_level = int(Prompt.ask(f"Reorder Level (suggested: {suggested_reorder})", default=str(suggested_reorder)))
    else:
        reorder_level = int(Prompt.ask("Reorder Level", default="10"))

    query = """
    INSERT INTO PRODUCT_CATALOGUE (PRODUCT_ID, PRODUCT_NAME, PRICE, STOCK, CATEGORY, SUPPLIER_ID, REORDER_LEVEL)
    VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    values = (product_id, product_name, price, stock, category, supplier_id, reorder_level)
    console.print(f"[cyan]SQL: {query} with {values}[/cyan]")
    try:
        cursor.execute(query, values)
        conn.commit()
        log_audit(conn, cursor, "PRODUCT_CATALOGUE", product_id, "INSERT", username)
        console.print(f"[green]Product {product_id} added![/green]")
        update_dashboard(cursor, role, username)
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def view_stock(cursor, role, username):
    query = "SELECT PRODUCT_ID, PRODUCT_NAME, PRICE, STOCK, CATEGORY, SUPPLIER_ID, REORDER_LEVEL FROM PRODUCT_CATALOGUE"
    console.print(f"[cyan]SQL: {query}[/cyan]")
    rows = benchmark_query(cursor, query)
    headers = ["ID", "Name", "Price", "Stock", "Category", "Supplier", "Reorder"]
    display_table(rows, headers, "Product Catalogue")
    if role == 'ADMIN' and Confirm.ask("Visualize stock levels?"):
        data = [(row[1], row[3]) for row in rows]
        visualize_data(data, "Product", "Stock", "Current Stock Levels", plot_type='bar')

def add_client(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Add client restricted to ADMIN![/yellow]")
        return
    client_id = generate_id("CLI", cursor)
    client_username = Prompt.ask("Username")
    name = Prompt.ask("Client Name")
    company = Prompt.ask("Company")
    email = Prompt.ask("Email")
    phone = Prompt.ask("Phone")
    address = Prompt.ask("Address")
    start_date = Prompt.ask("Contract Start Date (YYYY-MM-DD)")
    end_date = Prompt.ask("Contract End Date (YYYY-MM-DD)")
    credit_limit = float(Prompt.ask("Credit Limit", default="0"))

    query = """
    INSERT INTO CLIENTS (CLIENT_ID, USERNAME, NAME, COMPANY, EMAIL, PHONE, ADDRESS, CONTRACT_START_DATE, CONTRACT_END_DATE, CREDIT_LIMIT)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    values = (client_id, client_username, name, company, email, phone, address, start_date, end_date, credit_limit)
    console.print(f"[cyan]SQL: {query} with {values}[/cyan]")
    try:
        cursor.execute(query, values)
        conn.commit()
        log_audit(conn, cursor, "CLIENTS", client_id, "INSERT", username)
        console.print(f"[green]Client {client_id} added![/green]")
        update_dashboard(cursor, role, username)
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def record_sale(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Record sale restricted to ADMIN![/yellow]")
        return
    cursor.execute("SELECT CLIENT_ID, NAME, COMPANY, EMAIL, PHONE, ADDRESS, CONTRACT_START_DATE, CONTRACT_END_DATE, CREDIT_LIMIT FROM CLIENTS WHERE CONTRACT_END_DATE >= CURDATE()")
    clients = cursor.fetchall()
    display_table(clients, ["ID", "Name", "Company", "Email", "Phone", "Address", "Start", "End", "Credit"], "Active Clients")
    client_id = Prompt.ask("Client ID")
    client = next((c for c in clients if c[0] == client_id), None)
    if not client:
        console.print("[red]Invalid Client![/red]")
        return

    cursor.execute("SELECT PRODUCT_ID, PRODUCT_NAME, PRICE, STOCK, CATEGORY, SUPPLIER_ID, REORDER_LEVEL FROM PRODUCT_CATALOGUE WHERE STOCK > 0")
    products = cursor.fetchall()
    display_table(products, ["ID", "Name", "Price", "Stock", "Category", "Supplier", "Reorder"], "Available Products")
    product_id = Prompt.ask("Product ID")
    product = next((p for p in products if p[0] == product_id), None)
    if not product:
        console.print("[red]Invalid Product![/red]")
        return
    _, product_name, price, stock, _, _, reorder_level = product

    quantity = int(Prompt.ask(f"Quantity (max {stock})", choices=[str(i) for i in range(1, stock + 1)]))
    total = price * quantity
    if total > client[8]:
        console.print("[red]Exceeds credit limit![/red]")
        return
    trans_id = generate_id("TRN", cursor)
    date = Prompt.ask("Date (YYYY-MM-DD)", default=datetime.now().strftime("%Y-%m-%d"))
    payment_method = Prompt.ask("Payment Method", choices=['CASH', 'CREDIT', 'ONLINE'])
    invoice = f"INV_{int(time.time())}"

    query = """
    INSERT INTO SALES_TRANSACTIONS (TRANSACTION_ID, CLIENT_ID, PRODUCT_ID, QUANTITY, DATE_OF_PURCHASE, TOTAL_AMOUNT,
                                   PAYMENT_METHOD, STATUS, INVOICE_NO)
    VALUES (%s, %s, %s, %s, %s, %s, %s, 'ORDER_PLACED', %s)
    """
    values = (trans_id, client_id, product_id, quantity, date, total, payment_method, invoice)
    console.print(f"[cyan]SQL: {query} with {values}[/cyan]")
    try:
        cursor.execute(query, values)
        conn.commit()
        log_audit(conn, cursor, "SALES_TRANSACTIONS", trans_id, "INSERT", username)
        console.print(f"[green]Sale {trans_id} recorded for {product_name}![/green]")
        if stock - quantity <= reorder_level:
            NOTIFICATIONS.append(f"Low stock alert: {product_name} (Stock: {stock - quantity})")
        update_dashboard(cursor, role, username)
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def sales_trends(cursor, role):
    if role != 'ADMIN':
        console.print("[yellow]Sales trends restricted to ADMIN![/yellow]")
        return
    rows = benchmark_query(cursor, "SELECT DATE_OF_PURCHASE, TOTAL_AMOUNT FROM SALES_TRANSACTIONS WHERE STATUS = 'DELIVERED' ORDER BY DATE_OF_PURCHASE")
    if not rows:
        console.print("[yellow]No sales data available.[/yellow]")
        return
    dates = [datetime.strptime(str(row[0]), '%Y-%m-%d').toordinal() for row in rows]
    amounts = [row[1] for row in rows]
    X = np.array(dates).reshape(-1, 1)
    y = np.array(amounts)
    model = LinearRegression().fit(X, y)
    future_dates = [max(dates) + i for i in range(1, 31)]
    predictions = model.predict(np.array(future_dates).reshape(-1, 1))
    data = list(zip([datetime.fromordinal(d).strftime('%Y-%m-%d') for d in dates + future_dates], amounts + list(predictions)))
    visualize_data(data, "Date", "Sales Amount", "Sales Trend and 30-Day Forecast")

def update_sale(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Update sale restricted to ADMIN![/yellow]")
        return
    trans_id = Prompt.ask("Transaction ID")
    sql_select = "SELECT TRANSACTION_ID, CLIENT_ID, PRODUCT_ID, QUANTITY, TOTAL_AMOUNT, STATUS FROM SALES_TRANSACTIONS WHERE TRANSACTION_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {trans_id}[/cyan]")
    cursor.execute(sql_select, (trans_id,))
    old_data = cursor.fetchone()
    if not old_data:
        console.print("[red]Sale not found![/red]")
        return
    display_table([old_data], ["ID", "Client", "Product", "Qty", "Amount", "Status"], "Current Data")
    field = Prompt.ask("Field to update", choices=['QUANTITY', 'TOTAL_AMOUNT', 'STATUS'])
    value = Prompt.ask(f"New {field}")
    sql_fetch = f"SELECT {field} FROM SALES_TRANSACTIONS WHERE TRANSACTION_ID = %s"
    console.print(f"[cyan]SQL: {sql_fetch} with {trans_id}[/cyan]")
    cursor.execute(sql_fetch, (trans_id,))
    old_value = cursor.fetchone()[0]
    sql = f"UPDATE SALES_TRANSACTIONS SET {field} = %s WHERE TRANSACTION_ID = %s"
    console.print(f"[cyan]SQL: {sql} with ({value}, {trans_id})[/cyan]")
    try:
        cursor.execute(sql, (value, trans_id))
        conn.commit()
        log_audit(conn, cursor, "SALES_TRANSACTIONS", trans_id, "UPDATE", username, str(old_value), value)
        console.print(f"[green]Sale {trans_id} updated![/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def delete_sale(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Delete sale restricted to ADMIN![/yellow]")
        return
    trans_id = Prompt.ask("Transaction ID")
    sql_select = "SELECT CLIENT_ID FROM SALES_TRANSACTIONS WHERE TRANSACTION_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {trans_id}[/cyan]")
    cursor.execute(sql_select, (trans_id,))
    client = cursor.fetchone()
    if not client:
        console.print("[red]Sale not found![/red]")
        return
    if Confirm.ask(f"Delete sale {trans_id} for client {client[0]}?"):
        sql = "DELETE FROM SALES_TRANSACTIONS WHERE TRANSACTION_ID = %s"
        console.print(f"[cyan]SQL: {sql} with {trans_id}[/cyan]")
        try:
            cursor.execute(sql, (trans_id))
            conn.commit()
            log_audit(conn, cursor, "SALES_TRANSACTIONS", trans_id, "DELETE", username)
            console.print(f"[green]Sale {trans_id} deleted![/green]")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def update_product(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Update product restricted to ADMIN![/yellow]")
        return
    prod_id = Prompt.ask("Product ID")
    sql_select = "SELECT PRODUCT_ID, PRODUCT_NAME, PRICE, STOCK, REORDER_LEVEL FROM PRODUCT_CATALOGUE WHERE PRODUCT_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {prod_id}[/cyan]")
    cursor.execute(sql_select, (prod_id,))
    old_data = cursor.fetchone()
    if not old_data:
        console.print("[red]Product not found![/red]")
        return
    display_table([old_data], ["ID", "Name", "Price", "Stock", "Reorder"], "Current Data")
    field = Prompt.ask("Field to update", choices=['PRODUCT_NAME', 'PRICE', 'STOCK', 'REORDER_LEVEL'])
    value = Prompt.ask(f"New {field}")
    sql_fetch = f"SELECT {field} FROM PRODUCT_CATALOGUE WHERE PRODUCT_ID = %s"
    console.print(f"[cyan]SQL: {sql_fetch} with {prod_id}[/cyan]")
    cursor.execute(sql_fetch, (prod_id,))
    old_value = cursor.fetchone()[0]
    sql = f"UPDATE PRODUCT_CATALOGUE SET {field} = %s WHERE PRODUCT_ID = %s"
    console.print(f"[cyan]SQL: {sql} with ({value}, {prod_id})[/cyan]")
    try:
        cursor.execute(sql, (value, prod_id))
        conn.commit()
        log_audit(conn, cursor, "PRODUCT_CATALOGUE", prod_id, "UPDATE", username, str(old_value), value)
        console.print(f"[green]Product {prod_id} updated![/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def delete_product(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Delete product restricted to ADMIN![/yellow]")
        return
    prod_id = Prompt.ask("Product ID")
    sql_select = "SELECT PRODUCT_NAME FROM PRODUCT_CATALOGUE WHERE PRODUCT_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {prod_id}[/cyan]")
    cursor.execute(sql_select, (prod_id,))
    name = cursor.fetchone()
    if not name:
        console.print("[red]Product not found![/red]")
        return
    if Confirm.ask(f"Delete product {name[0]} ({prod_id})?"):
        sql = "DELETE FROM PRODUCT_CATALOGUE WHERE PRODUCT_ID = %s"
        console.print(f"[cyan]SQL: {sql} with {prod_id}[/cyan]")
        try:
            cursor.execute(sql, (prod_id))
            conn.commit()
            log_audit(conn, cursor, "PRODUCT_CATALOGUE", prod_id, "DELETE", username)
            console.print(f"[green]Product {prod_id} deleted![/green]")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def view_clients(cursor, role, username):
    query = "SELECT CLIENT_ID, NAME, COMPANY, EMAIL, PHONE, CONTRACT_END_DATE FROM CLIENTS WHERE CONTRACT_END_DATE >= CURDATE()"
    params = None
    if role == 'CLIENT':
        query += " AND USERNAME = %s"
        params = (username,)
    console.print(f"[cyan]SQL: {query} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, query, params)
    display_table(rows, ["ID", "Name", "Company", "Email", "Phone", "Contract End"], "Active Clients")

def update_client(conn, cursor, username, role):
    if role not in ['ADMIN', 'CLIENT']:
        console.print("[yellow]Update client restricted to ADMIN and CLIENT![/yellow]")
        return
    client_id = Prompt.ask("Client ID")
    sql_select = "SELECT CLIENT_ID, NAME, EMAIL, PHONE, CREDIT_LIMIT FROM CLIENTS WHERE CLIENT_ID = %s"
    params = [client_id]
    if role == 'CLIENT':
        sql_select += " AND USERNAME = %s"
        params.append(username)
    console.print(f"[cyan]SQL: {sql_select} with {params}[/cyan]")
    cursor.execute(sql_select, params)
    old_data = cursor.fetchone()
    if not old_data:
        console.print("[red]Client not found![/red]")
        return
    display_table([old_data], ["ID", "Name", "Email", "Phone", "Credit"], "Current Data")
    allowed_fields = ['NAME', 'EMAIL', 'PHONE', 'CREDIT_LIMIT'] if role == 'ADMIN' else ['NAME', 'EMAIL', 'PHONE']
    field = Prompt.ask("Field to update", choices=allowed_fields)
    value = Prompt.ask(f"New {field}")
    sql_fetch = f"SELECT {field} FROM CLIENTS WHERE CLIENT_ID = %s"
    console.print(f"[cyan]SQL: {sql_fetch} with {client_id}[/cyan]")
    cursor.execute(sql_fetch, (client_id,))
    old_value = cursor.fetchone()[0]
    sql = f"UPDATE CLIENTS SET {field} = %s WHERE CLIENT_ID = %s"
    update_params = [value, client_id]
    if role == 'CLIENT':
        sql += " AND USERNAME = %s"
        update_params.append(username)
    console.print(f"[cyan]SQL: {sql} with {update_params}[/cyan]")
    try:
        cursor.execute(sql, update_params)
        conn.commit()
        log_audit(conn, cursor, "CLIENTS", client_id, "UPDATE", username, str(old_value), value)
        console.print(f"[green]Client {client_id} updated![/green]")
    except Error as e:
        console.print(f"[red]Error: {e}[/red]")

def delete_client(conn, cursor, username, role):
    if role != 'ADMIN':
        console.print("[yellow]Delete client restricted to ADMIN![/yellow]")
        return
    client_id = Prompt.ask("Client ID")
    sql_select = "SELECT NAME FROM CLIENTS WHERE CLIENT_ID = %s"
    console.print(f"[cyan]SQL: {sql_select} with {client_id}[/cyan]")
    cursor.execute(sql_select, (client_id,))
    name = cursor.fetchone()
    if not name:
        console.print("[red]Client not found![/red]")
        return
    if Confirm.ask(f"Delete client {name[0]} ({client_id})?"):
        sql = "DELETE FROM CLIENTS WHERE CLIENT_ID = %s"
        console.print(f"[cyan]SQL: {sql} with {client_id}[/cyan]")
        try:
            cursor.execute(sql, (client_id))
            conn.commit()
            log_audit(conn, cursor, "CLIENTS", client_id, "DELETE", username)
            console.print(f"[green]Client {client_id} deleted![/green]")
        except Error as e:
            console.print(f"[red]Error: {e}[/red]")

def view_supplier_performance(cursor, role):
    if role not in ['ADMIN', 'EMPLOYEE']:
        console.print("[yellow]Supplier performance restricted to ADMIN and EMPLOYEE![/yellow]")
        return
    sql = """
    SELECT s.SUPPLIER_ID, s.SUPPLIER_NAME, COUNT(pc.PRODUCT_ID) AS PRODUCTS_SUPPLIED, 
           SUM(st.QUANTITY * pc.PRICE) AS TOTAL_REVENUE
    FROM SUPPLIERS s
    LEFT JOIN PRODUCT_CATALOGUE pc ON s.SUPPLIER_ID = pc.SUPPLIER_ID
    LEFT JOIN SALES_TRANSACTIONS st ON pc.PRODUCT_ID = st.PRODUCT_ID
    GROUP BY s.SUPPLIER_ID, s.SUPPLIER_NAME
    HAVING TOTAL_REVENUE > 0
    ORDER BY TOTAL_REVENUE DESC
    """
    console.print(f"[cyan]SQL: {sql}[/cyan]")
    rows = benchmark_query(cursor, sql)
    display_table(rows, ["ID", "Name", "Products Supplied", "Total Revenue"], "Supplier Performance")
    if role == 'ADMIN' and Confirm.ask("Visualize supplier revenue?"):
        data = [(row[1], row[3]) for row in rows]
        visualize_data(data, "Supplier", "Revenue", "Supplier Revenue Contribution", plot_type='bar')

def view_sales(cursor, role, username):
    query = "SELECT TRANSACTION_ID, CLIENT_ID, PRODUCT_ID, QUANTITY, TOTAL_AMOUNT, DATE_OF_PURCHASE, STATUS FROM SALES_TRANSACTIONS"
    params = None
    if role == 'CLIENT':
        query += " WHERE CLIENT_ID = (SELECT CLIENT_ID FROM CLIENTS WHERE USERNAME = %s)"
        params = (username,)
    console.print(f"[cyan]SQL: {query} {'with ' + str(params) if params else ''}[/cyan]")
    rows = benchmark_query(cursor, query, params)
    display_table(rows, ["ID", "Client", "Product", "Qty", "Amount", "Date", "Status"], "Sales Transactions")

def view_tickets(cursor, role, username):
    if role != 'CLIENT':
        console.print("[yellow]View tickets restricted to CLIENT![/yellow]")
        return
    query = """
    SELECT TICKET_ID, CLIENT_ID, ISSUE_DESCRIPTION, STATUS, OPEN_DATE, PRIORITY, RESOLUTION_DATE 
    FROM CUSTOMER_SUPPORT 
    WHERE CLIENT_ID = (SELECT CLIENT_ID FROM CLIENTS WHERE USERNAME = %s)
    """
    console.print(f"[cyan]SQL: {query} with {username}[/cyan]")
    rows = benchmark_query(cursor, query, (username,))
    headers = ["Ticket ID", "Client ID", "Issue", "Status", "Open Date", "Priority", "Resolution Date"]
    display_table(rows, headers, "Customer Support Tickets")

def sales_menu(role, username):
    console.print(f"\n[bold yellow]Sales & Inventory Command ({role})[/]")
    options = []
    if role == 'ADMIN':
        options = [
            "1. View Stock", "2. Add Product", "3. Update Product", "4. Delete Product",
            "5. Record Sale", "6. View Sales", "7. Update Sale", "8. Delete Sale",
            "9. Add Client", "10. View Clients", "11. Update Client", "12. Delete Client",
            "13. Supplier Performance", "14. Sales Trends", "15. Client Sales Analysis",
            "16. Back"
        ]
    elif role == 'EMPLOYEE':
        options = [
            "1. View Stock", "2. View Sales", "3. View Clients",
            "4. Supplier Performance", "5. Back"
        ]
    elif role == 'CLIENT':
        options = [
            "1. View Stock", "2. View My Sales", "3. View My Profile",
            "4. Update My Profile", "5. View Tickets", "6. Back"
        ]
    else:
        console.print("[yellow]No sales operations available![/yellow]")
        return '16' if role == 'ADMIN' else '6'
    for opt in options:
        console.print(opt)
    return Prompt.ask("Choose an action", choices=[str(i) for i in range(1, len(options) + 1)])

# --- Automation Engine ---
def automate_tasks(conn, cursor, username):
    cursor.execute("SELECT PRODUCT_ID, PRODUCT_NAME, STOCK, REORDER_LEVEL FROM PRODUCT_CATALOGUE WHERE STOCK <= REORDER_LEVEL")
    low_stock = cursor.fetchall()
    for item in low_stock:
        NOTIFICATIONS.append(f"Auto-restock triggered for {item[1]} (Stock: {item[2]})")
    if datetime.now().day == 1:
        cursor.execute("INSERT INTO PAYROLL (PAYROLL_ID, EMPLOYEE_ID, PAY_PERIOD_START, PAY_PERIOD_END, GROSS_SALARY, PAYMENT_DATE, PAYMENT_STATUS) "
                       "SELECT %s, EMPLOYEE_ID, DATE_SUB(CURDATE(), INTERVAL 1 MONTH), CURDATE(), SALARY, CURDATE(), 'PENDING' FROM EMPLOYEES WHERE STATUS = 'ACTIVE'",
                       (generate_id("PAY", cursor),))
        conn.commit()
        NOTIFICATIONS.append("Payroll run scheduled")

# --- Main Loop ---
def display_menu(role, username):
    console.print(f"\n[bold {THEMES[CURRENT_THEME]}]=== Nexify DBMS v1.1 ({role}: {username}) ===[/]")
    options = []
    if role == 'ADMIN':
        options = [
            "1. Employee Ops", "2. Sales & Inventory", "3. Generic Table Ops",
            "4. Reports", "5. Dashboard", "6. Department Analysis", "7. Training Impact",
            "8. Settings", "9. Exit"
        ]
    elif role == 'EMPLOYEE':
        options = [
            "1. Employee Ops", "2. Sales & Inventory", "3. Training Impact",
            "4. Settings", "5. Exit"
        ]
    elif role == 'CLIENT':
        options = [
            "1. Sales & Inventory", "2. Settings", "3. Exit"
        ]
    elif role == 'APPLICANT':
        options = [
            "1. View Jobs", "2. Apply for Job", "3. View Applications",
            "4. Settings", "5. Exit"
        ]
    table = Table(show_header=True)
    table.add_column("Option"), table.add_column("Function")
    for opt in options:
        num, desc = opt.split(". ", 1)
        table.add_row(num, desc)
    console.print(table)
    if NOTIFICATIONS:
        console.print("[yellow]Notifications:[/yellow]")
        for n in NOTIFICATIONS[-3:]:
            console.print(f"  - {n}")
    return Prompt.ask("Enter choice", choices=[str(i) for i in range(1, len(options) + 1)])

def generic_menu(role):
    console.print(f"\n[bold yellow]Generic Table Operations ({role})[/]")
    allowed_tables = list(TABLES.keys()) if role == 'ADMIN' else []
    if not allowed_tables:
        console.print("[yellow]No generic table operations available![/yellow]")
        return '5', None
    table_name = Prompt.ask("Table name", choices=allowed_tables)
    options = [
        f"1. View {table_name}", f"2. Add to {table_name}", f"3. Update {table_name}",
        f"4. Delete from {table_name}", "5. Back"
    ]
    for opt in options:
        console.print(opt)
    return Prompt.ask("Choose an action", choices=[str(i) for i in range(1, 6)]), table_name

def main():
    conn = connect_db()
    if not conn:
        return
    cursor = conn.cursor()

    # Require login
    login_attempts = 0
    max_attempts = 3
    while login_attempts < max_attempts:
        credentials = login(conn, cursor)
        if credentials:
            username, role = credentials
            break
        login_attempts += 1
        console.print(f"[red]{max_attempts - login_attempts} attempts remaining![/red]")
    else:
        console.print("[red]Max login attempts exceeded. Exiting.[/red]")
        cursor.close()
        conn.close()
        return

    while True:
        choice = display_menu(role, username)
        if choice == '1':
            if role in ['ADMIN', 'EMPLOYEE']:
                while True:
                    sub_choice = employee_menu(role, username)
                    if role == 'ADMIN':
                        if sub_choice == '1':
                            view_employees(cursor, role, username)
                        elif sub_choice == '2':
                            add_employee(conn, cursor, username, role)
                        elif sub_choice == '3':
                            complete_onboarding(conn, cursor, username, role)
                        elif sub_choice == '4':
                            update_employee(conn, cursor, username, role)
                        elif sub_choice == '5':
                            terminate_employee(conn, cursor, username, role)
                        elif sub_choice == '6':
                            delete_employee(conn, cursor, username, role)
                        elif sub_choice == '7':
                            employee_leaderboard(cursor, role)
                        elif sub_choice == '8':
                            employee_retention_analysis(cursor, role)
                        elif sub_choice == '9':
                            break
                    elif role == 'EMPLOYEE':
                        if sub_choice == '1':
                            view_employees(cursor, role, username)
                        elif sub_choice == '2':
                            update_employee(conn, cursor, username, role)
                        elif sub_choice == '3':
                            break

        elif choice == '2' and role in ['ADMIN', 'EMPLOYEE', 'CLIENT']:
            while True:
                sub_choice = sales_menu(role, username)
                if role == 'ADMIN':
                    if sub_choice == '1':
                        view_stock(cursor, role, username)
                    elif sub_choice == '2':
                        add_product(conn, cursor, username, role)
                    elif sub_choice == '3':
                        update_product(conn, cursor, username, role)
                    elif sub_choice == '4':
                        delete_product(conn, cursor, username, role)
                    elif sub_choice == '5':
                        record_sale(conn, cursor, username, role)
                    elif sub_choice == '6':
                        view_sales(cursor, role, username)
                    elif sub_choice == '7':
                        update_sale(conn, cursor, username, role)
                    elif sub_choice == '8':
                        delete_sale(conn, cursor, username, role)
                    elif sub_choice == '9':
                        add_client(conn, cursor, username, role)
                    elif sub_choice == '10':
                        view_clients(cursor, role, username)
                    elif sub_choice == '11':
                        update_client(conn, cursor, username, role)
                    elif sub_choice == '12':
                        delete_client(conn, cursor, username, role)
                    elif sub_choice == '13':
                        view_supplier_performance(cursor, role)
                    elif sub_choice == '14':
                        sales_trends(cursor, role)
                    elif sub_choice == '15':
                        sales_performance_by_client(cursor, role, username)
                    elif sub_choice == '16':
                        break
                elif role == 'EMPLOYEE':
                    if sub_choice == '1':
                        view_stock(cursor, role, username)
                    elif sub_choice == '2':
                        view_sales(cursor, role, username)
                    elif sub_choice == '3':
                        view_clients(cursor, role, username)
                    elif sub_choice == '4':
                        view_supplier_performance(cursor, role)
                    elif sub_choice == '5':
                        break
                elif role == 'CLIENT':
                    if sub_choice == '1':
                        view_stock(cursor, role, username)
                    elif sub_choice == '2':
                        view_sales(cursor, role, username)
                    elif sub_choice == '3':
                        view_clients(cursor, role, username)
                    elif sub_choice == '4':
                        update_client(conn, cursor, username, role)
                    elif sub_choice == '5':
                        view_tickets(cursor, role, username)
                    elif sub_choice == '6':
                        break

        elif choice == '3' and role == 'ADMIN':
            while True:
                sub_choice, table_name = generic_menu(role)
                if table_name:
                    fields, prefix = TABLES[table_name]
                    if sub_choice == '1':
                        view_generic(cursor, table_name, fields, username, role)
                    elif sub_choice == '2':
                        add_generic(conn, cursor, table_name, fields, prefix, username)
                    elif sub_choice == '3':
                        update_generic(conn, cursor, table_name, fields, prefix, username, role)
                    elif sub_choice == '4':
                        delete_generic(conn, cursor, table_name, fields, prefix, username, role)
                    elif sub_choice == '5':
                        break

        elif choice == '4' and role == 'ADMIN':
            report = Prompt.ask("Report name", choices=list(REPORT_TEMPLATES.keys()))
            export_report(cursor, report, role)
        elif choice == '5' and role == 'ADMIN':
            update_dashboard(cursor, role, username)
        elif choice == '6' and role == 'ADMIN':
            department_performance_analysis(cursor, role)
        elif choice == '7' and role in ['ADMIN', 'EMPLOYEE']:
            training_impact_analysis(cursor, role)
        elif choice == '8' and role in ['ADMIN', 'EMPLOYEE', 'CLIENT']:
            global CURRENT_THEME
            CURRENT_THEME = Prompt.ask("Theme", choices=list(THEMES.keys()), default=CURRENT_THEME)
            if Confirm.ask("Run tutorial?"):
                console.print("[cyan]Welcome to Nexify! Use numbers to navigate.[/cyan]")
        elif choice == '9' and role in ['ADMIN', 'EMPLOYEE', 'CLIENT']:
            console.print(f"[{THEMES[CURRENT_THEME]}]Exiting Nexify DBMS v1.1[/]")
            break

        elif choice == '1' and role == 'APPLICANT':
            view_jobs(cursor)
        elif choice == '2' and role == 'APPLICANT':
            apply_job(conn, cursor, username)
        elif choice == '3' and role == 'APPLICANT':
            view_applications(cursor, username, role)
        elif choice == '4' and role == 'APPLICANT':
            global CURRENT_THEME_1
            CURRENT_THEME = Prompt.ask("Theme", choices=list(THEMES.keys()), default=CURRENT_THEME)
            if Confirm.ask("Run tutorial?"):
                console.print("[cyan]Welcome to Nexify! Use numbers to navigate.[/cyan]")
        elif choice == '5' and role == 'APPLICANT':
            console.print(f"[{THEMES[CURRENT_THEME]}]Exiting Nexify DBMS v1.1[/]")
            break

        automate_tasks(conn, cursor, username)

    cursor.close()
    conn.close()

if __name__ == "__main__":
    main()