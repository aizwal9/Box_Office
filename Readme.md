# Box Office API

This is a simple box office API built with FastAPI that allows you to manage events, hold seats, and book them.

## Features

*   Create new events with a specific number of seats.
*   Check the status of an event (total, available, held, and booked seats).
*   Hold seats for an event for a limited time.
*   Book the held seats.
*   A background job to automatically expire holds that are not booked in time.

## API Endpoints

| Method | Path                | Description                                     |
|--------|---------------------|-------------------------------------------------|
| POST   | /events             | Creates a new event.                            |
| GET    | /events/{event_id}  | Retrieves the status of a specific event.       |
| POST   | /holds              | Creates a hold for a specific number of seats.  |
| POST   | /book               | Books the seats that are currently in a hold.   |

## Getting Started

### Prerequisites

*   Python 3.9+
*   Docker (optional)

### Installation

1.  **Clone the repository:**
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Install the dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

### Running the Application

#### Without Docker

You can run the application directly using `uvicorn`:

```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

#### With Docker

You can also run the application using Docker and Docker Compose:

```bash
docker-compose up
```

The API will be available at `http://127.0.0.1:8000`.

## Data Models

*   **Event**: Represents an event with a name and total number of seats.
*   **Hold**: Represents a hold on a certain number of seats for an event. Each hold has a unique ID, an expiration time, and a payment token.
*   **Booking**: Represents a confirmed booking of seats.

## Background Jobs

There is a background job that runs every 10 seconds to check for expired holds. If a hold has expired and has not been booked, the held seats are released and become available again.