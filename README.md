# NetFix

NetFix is a role-aware marketplace that connects households with vetted home-service companies. Built on Django 4.2, the platform supports tailored onboarding for customers and providers, smooth service publishing, booking flows with fixed pricing, and a review engine that keeps company reputations transparent.

## Highlights
- Dual-account model (Customer & Company) with custom onboarding, profiles, and permissions
- Guided service publishing with curated field taxonomy and pricing per hour
- Paginated discovery: full catalog, category landing pages, search with suggestions, and "most requested" insights
- Booking workflow that captures addresses, planned hours, and locks in total cost at confirmation time
- Post-service rating system that feeds company and service averages in real time
- Storytelling module that turns standout reviews into feature-worthy success stories

## Architecture & Tech Stack
- **Framework**: Django 4.2 (compatible with Python 3.10+; tested on Python 3.12)
- **Database**: SQLite for development (swap `DATABASES` in `settings.py` for production engines)
- **Frontend**: Django templates, Bootstrap 5, custom static assets under `static/`
- **Apps**: `users`, `services`, `main` (marketing + stories)
- **Key Entities**:
  - `users.User`: custom auth class with role flags and unique email login
  - `users.Customer`, `users.Company`: profile extensions (DOB, field of work, reputation)
  - `services.Service`: inventory of offerings per company, tied to taxonomy
  - `services.ServiceRequest`: customer bookings with computed total price and optional rating
  - `main.Story`: long-form highlights generated from premium reviews

## Prerequisites
- Python 3.10 or newer (3.12 preferred)
- pip / virtualenv tooling
- SQLite (bundled with Python) or alternative database driver if you switch engines

## Quick Start
```bash
# Clone & enter the project directory
git clone <repository-url>
cd netfix

# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# (Optional) Load initial data or create a superuser
python manage.py createsuperuser

# Launch the dev server
python manage.py runserver
```
Visit `http://127.0.0.1:8000/` to access the landing page.

### One-Command Bootstrap
Prefer a scripted setup? Run `./dev.sh` (or `bash dev.sh`) from the repository root. The helper script will create the `.venv`, upgrade pip, install Django and project requirements, run migrations, seed demo content via `seed_demo`, and finally launch the development server on the configured port (defaults to `8000`). Set environment variables such as `PYTHON_BIN`, `DJANGO_VERSION_SPEC`, `PORT`, or `PURGE=1` to tweak its behavior.

## Demo Data & Credentials
The `seed_demo` management command (invoked automatically by `dev.sh`) provisions a rich sandbox:

| Role | Username | Password | Notes |
| --- | --- | --- | --- |
| Company (All in One) | `allinone` | `aio12345` | Publishes across every field with 5+ services per category |
| Company (Electricity) | `electro_co` | `electro123` | Dedicated provider for electricity scenarios |
| Customers | `alice` / `bob` / `carol` / `dave` / `olivia` | `alicepass`, `bobpass`, ... | Each has historical bookings with ratings and comments |

Additional goodies from the seed:
- 5 or more services in every field (`Air Conditioner`, `Painting`, `Plumbing`, etc.) with hourly pricing between 10€ and 20€
- Dozens of `ServiceRequest` records with computed totals (hours × price) and realistic review snippets
- Featured stories that immediately populate the home page carousel

## Usage Guide
### Registering Users
- Navigate to `/register/` and choose **Customer** or **Company**.
- Customer signup gathers username, email, password, and date of birth.
- Company signup gathers username, email, password, and field of work selected from the approved taxonomy. “All in One” providers can publish across all fields.

### Publishing Services (Company accounts)
1. Log in as a company and open `/services/create/`.
2. Provide service name, description, hourly price, and select an allowed field.
3. After creation, services appear on your company profile and the public catalog.

### Booking Services (Customer accounts)
1. Browse `/services/`, `/services/most/`, or any category page.
2. Open a service detail page to view pricing, provider email, and related offers.
3. Click **Request this service**, supply address and expected hours, and confirm.
4. The customer profile page lists all past requests with locked-in totals and rating options when applicable.

### Reviews & Stories
- Customers can rate completed requests from their profile; scores propagate to both the service and company rating.
- High-quality feedback automatically drafts a story entry under the **Stories** tab for featured marketing content.

## Management Command Cheat Sheet
- `python manage.py seed_demo`: Populate the database with demo accounts, services, requests, and feature stories.
- `python manage.py seed_bulk --count=<n>`: Bulk-create additional services for load-testing catalog pages.
- `python manage.py clearsessions`: Prune expired session rows when running continuously.

Combine these with `PURGE=1 ./dev.sh` to reset the SQLite database and reseed from scratch in a single command.

## Project Structure
```
netfix/
├── main/         # Marketing site, stories, and landing page dashboards
├── services/     # Service catalog, booking flows, search, ratings
├── users/        # Custom auth model, registration, and profile views
├── static/       # Global styles, imagery, and icon assets
├── templates/    # Shared templates (wired via each app)
├── manage.py
└── requirements.txt
```

## Testing & Quality
- `python manage.py check --deploy` highlights configuration gaps (allowed hosts, SSL headers) before shipping.
- Ratings and pricing operations employ `Decimal` to avoid floating-point drift, and multi-model writes live inside `transaction.atomic` blocks.
- For smoke checks, hit `/services/most/` to confirm analytics counts and `/services/search/?q=electric` to verify the live search recommender.

## Deployment Notes
- Configure `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and database credentials through environment variables or a `.env` file (tracked in `.gitignore`).
- Collect static assets with `python manage.py collectstatic` before pushing to production or container images.
- Swap SQLite for Postgres/MySQL by editing `DATABASES` in `settings.py` and installing the appropriate driver (`psycopg[binary]`, `mysqlclient`, etc.).
- Add a reverse proxy (Nginx, Caddy) to serve static files and terminate TLS in production deployments.

## Roadmap Ideas
- Offer company availability calendars and time-slot selection during booking.
- Launch an API (REST or GraphQL) for mobile clients and third-party integrations.
- Integrate payments so customers can authorize charges based on approved work orders.
- Add role-based analytics dashboards with service performance, revenue estimates, and rating trends.
