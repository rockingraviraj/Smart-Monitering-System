# API Reference

All endpoints return JSON with a `success` boolean and a `message`. Authenticated endpoints use the Flask session cookie created by login or registration.

## Authentication

### POST `/api/auth/register`

Body:

```json
{
  "name": "Demo User",
  "email": "demo@example.com",
  "password": "password123"
}
```

### POST `/api/auth/login`

Body:

```json
{
  "email": "demo@example.com",
  "password": "password123"
}
```

### POST `/api/auth/logout`

Clears the current session.

### GET `/api/auth/me`

Returns the current logged-in user or `null`.

## Tasks

### GET `/api/tasks`

Optional query parameters:

- `search`
- `status`: `pending`, `in_progress`, `completed`
- `priority`: `low`, `medium`, `high`, `urgent`
- `sort`: `newest`, `oldest`, `priority`

### POST `/api/tasks`

Body:

```json
{
  "title": "Prepare demo",
  "description": "Record the project walkthrough",
  "priority": "high",
  "status": "pending"
}
```

### PUT `/api/tasks/<task_id>`

Accepts any editable task fields: `title`, `description`, `priority`, `status`.

### DELETE `/api/tasks/<task_id>`

Deletes the selected task for the logged-in user.

## Analytics

### GET `/api/analytics`

Returns totals generated through Pandas and NumPy:

```json
{
  "analytics": {
    "total_tasks": 3,
    "completed_tasks": 1,
    "pending_tasks": 2,
    "completion_percentage": 33.33,
    "status_counts": {
      "pending": 1,
      "in_progress": 1,
      "completed": 1
    },
    "priority_counts": {
      "low": 0,
      "medium": 1,
      "high": 1,
      "urgent": 1
    }
  }
}
```
