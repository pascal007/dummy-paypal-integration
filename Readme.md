# Django PayPal Integration (Docker)

A simple Django project demonstrating basic PayPal payment integration.  
The application is containerized using Docker for easy setup and execution.

---

## Features

- PayPal payment flow (redirect and return handling)
- Cash payment simulation
- Simple transaction routes
- Docker-based setup

---

## Routes

- `/buy/` → Start purchase
- `/pay/cash/` → Simulate cash payment
- `/pay/paypal/` → Initiate PayPal payment
- `/paypal/return/` → Payment success
- `/paypal/cancel/` → Payment cancelled

---

## Running with Docker

### 1. Build and run

```bash
docker compose up --build
```
### 2. Access the app


### Open in browser:

http://localhost:8000/buy

## Notes
Uses Django development server
Runs inside Docker container
Auto-reloads on code changes
PayPal sandbox expected for testing

### Author
Pascal Ezeama