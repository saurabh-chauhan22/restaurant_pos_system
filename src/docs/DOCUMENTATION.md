# Restaurant POS System Documentation

## Overview
The Restaurant POS System is a Django-based application that centralizes day-to-day restaurant operations such as table management, order tracking, payments, reporting, and role-based access control. The project is aimed at providing a modular foundation that teams can extend with production-grade workflows, integrations, and user interfaces.

## Tech Stack
- Python 3.11+ (compatible with Django 5.x)
- Django 5.2
- Django REST Framework (installed, not yet leveraged)
- PostgreSQL / SQLite (configurable via `.conf` file)
- Bootstrap 5 via `django-bootstrap5`
- Role management via `django-role-permissions`

## Repository Layout
```
restaurant_pos_system/
+-- LICENSE
+-- README.md
+-- DOCUMENTATION.md         # this guide
+-- src/
    +-- restaurant_sys/
        +-- manage.py
        +-- requirements_dev.txt
        +-- authentication/      # custom user + role definitions
        +-- config/              # configuration loader & helpers
        +-- dashboard/           # default landing page
        +-- menu/                # menu views & models
        +-- orders/              # order, customer, inventory data models
        +-- payments/            # payment tracking
        +-- reports/             # receipt model
        +-- tables/              # dining table models
        +-- static/              # global CSS assets
        +-- templates/           # shared UI layout & role mockups
```

## Key Features
- Custom `Employee` user model with extended profile and shift management.
- Role-based permission matrix for hosts, waiters, chefs, managers, owners, and admins.
- Modular Django apps for menu items, orders, payments, tables, and reporting.
- Configurable environment, database, logging, and security settings via `.conf` files.
- Starter templates for staff-facing dashboards (host, waiter, cook) and shared styling.
- Configuration management command (`python manage.py check_config`) to audit settings.

## Getting Started
1. **Clone the repository**
   ```bash
   git clone https://github.com/saurabh-chauhan22/restaurant_pos_system.git
   cd restaurant_pos_system
   ```
2. **Create and activate a virtual environment**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate      # PowerShell/CMD
   # source .venv/bin/activate  # macOS/Linux
   ```
3. **Install dependencies**
   ```bash
   pip install -r src/restaurant_sys/requirements_dev.txt
   ```
4. **Configure django setting variables**
   ```bash
   cd src/restaurant_sys
   python -m config.setup_config      # creates config/.conf and logs/
   ```
   Update `config/.conf` with database credentials, allowed hosts, and email settings.
5. **Apply database migrations**
   ```bash
   python manage.py makemigrations
   
   python manage.py migrate
   ```
6. **Create a superuser**
   ```bash
   python manage.py createsuperuser
   ```
7. **Run the application**
   ```bash
   python manage.py runserver
   ```
   Access the dashboard at http://127.0.0.1:8000/.

## Configuration Management
- Core configuration lives in `src/restaurant_sys/config/`.
- Copy `.conf.example` to `.conf` (or run `python -m config.setup_config`).
- Key getters in `config/config_parser.py` expose typed accessors for environment, database, logging, security, and development flags.
- `settings.py` pulls from the shared parser for:
  - `DEBUG`, `ALLOWED_HOSTS`, and secret key.
  - Database connection details via `config.get_database_config()`.
  - Rotating file logging setup from `config.get_logging_config()`.
  - Session, CSRF, and password reset lifetimes through `config.get_security_config()`.
  - Optional debug toolbar and SQL logging toggles with `get_development_config()`.
- Validate configuration at any time with:
  ```bash
  python manage.py check_config [--section SECTION] [--validate]
  ```

## Django Applications
| App | Location | Purpose | Notable Models |
| --- | --- | --- | --- |
| `authentication` | `authentication/` | Custom user model, employee profiles, shifts, role definitions. | `Employee`, `EmployeeProfile`, `Shift` |
| `dashboard` | `dashboard/` | Minimal landing page wired to the root URL. | � |
| `menu` | `menu/` | Menu listing and placeholder view/template. | `MenuItems` |
| `orders` | `orders/` | Order lifecycle, customers, and inventory models. | `Order`, `Customer`, `Inventory` |
| `payments` | `payments/` | Tracks payments linked to tables and receipts. | `Payment` |
| `reports` | `reports/` | Receipt model tying together orders, payments, and staff. | `Receipt` |
| `tables` | `tables/` | Dining table definitions and status enum. | `Tables` |

## Data Model Highlights
- **Employee Domain (`authentication/models/`):**
  - `Employee` extends `AbstractUser` and adds phone number validation (`+999999999` format).
  - `EmployeeProfile` stores roles, banking, hire date, and activation flags.
  - `Shift` maps employees to dated time slots and job descriptions.
- **Menu (`menu/models/menuItems.py`):** Maintains inventory-facing details like price, category, stock, and order quantity counters.
- **Orders (`orders/models/order.py`):** Connects tables, customers, assigned employees, and menu items with status tracking (`OrderStatusEnum`).
- **Payments (`payments/models/payment.py`):** Records payment method, financial breakdown, and table association.
- **Reports (`reports/models/receipt.py`):** Aggregates customers, staff, and payments into single receipts for auditing.
- **Tables (`tables/models/tables.py`):** Enumerates table states (`Ready`, `Seated`, `Cleaned`, `Closed`) for floor management.

## Roles & Permissions
Defined in `authentication/roles.py` using `django-role-permissions`:
- **Host:**  view open tables, and update table status.
- **Waiter:** order entry, modification, refills, and payments.
- **Chef:** Kitchen views with order prioritization and completion controls.
- **Manager:** All permissions of Host, Waiter, Chef and in addition, workforce and menu management.
- **Owner:** Manager capabilities plus high-level reporting and manager administration.
- **Admin:** Full system access, including server maintenance utilities. (Superuser)

Assign roles via `rolepermissions.assign_role(user, "manager")` or the admin site once role hooks are configured.


## Management Utilities
- `python manage.py check_config` (from `management/commands/check_config.py`) surfaces configuration sections, masks sensitive values, and offers validation mode.
- `config/setup_config.py` bootstraps `.conf`, generates a secure Django secret key, and prepares logging directories.


## Known Gaps & Next Steps
- Data migrations are not present; generate initial migrations before deploying.
- Several templates and views are stub implementations and require real business logic.
- `Orders` currently links a single menu item per order; consider refactoring to support multiple line items.
- `Tables.__str__` references non-existent attributes (`self.Table_id`); update to lowercase field names before usage.
- `base.html`, management command output, and config scripts contain stray non-ASCII glyphs from copied console art; clean up for consistent rendering.
- `requirements_dev.txt` includes duplicate dependencies (e.g., `django-debug-toolbar`); deduplicate and consider a separate production requirements file.

## Additional Resources
- Django Documentation: https://docs.djangoproject.com/en/5.2/
- Django Role Permissions: https://github.com/vintasoftware/django-role-permissions
- Deployment Checklist: https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/

Use this guide as a living document and expand sections as new features and workflows are implemented.
