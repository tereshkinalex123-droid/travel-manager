# VIDEO REVIEW

https://drive.google.com/file/d/1DWdbvCiarj279HNkW_FIth67RKp333Ik/view?usp=sharing

# TRAVEL TASK MANAGER

Asynchronous web application for planning travel tasks with real-time weather data integration.



## TECH STACK

**Backend:** Python, FastAPI, SQLAlchemy, Pydantic, Alembic  
**Database & Cache:** PostgreSQL, Redis  
**Asynchronous Tasks:** Celery, Celery Beat, Flower  
**Tools & Frontend:** WebSockets, Jinja2 Templates, Bootstrap, Docker

## WHAT WAS DONE

- **Backend architecture development:** Designed and developed an asynchronous web application on FastAPI with WebSocket connection support for instant updates. Configured integration with an external API (WeatherAPI).

- **Data management and migrations:** Configured asynchronous interaction with PostgreSQL via SQLAlchemy. Implemented automatic migration execution using Alembic.

- **Task queues and background processes:** Implemented background weather data updates and periodic tasks using Celery + Redis.

- **Security:** Implemented user authentication using JWT tokens and HttpOnly cookies. Configured dynamic rate-limiting tied to user IDs to protect the API from overloads.

- **Deployment:** Fully containerized the stack of 6 interconnected services (FastAPI, Postgres, Redis, Celery Worker, Celery Beat, Flower) using Docker and Docker Compose. Deployed the application to production on a Linux server.
