from fastapi import APIRouter, HTTPException, status, Depends, Query
from typing import Optional
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskListResponse
from app.auth import get_current_user
from app.database import get_db

router = APIRouter(prefix="/api/tasks", tags=["Tasks"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(task_data: TaskCreate, current_user: dict = Depends(get_current_user)):
    with get_db() as db:
        cursor = db.execute(
            """INSERT INTO tasks (user_id, title, description, status, priority)
               VALUES (?, ?, ?, ?, ?)""",
            (
                current_user["id"],
                task_data.title,
                task_data.description,
                task_data.status,
                task_data.priority,
            ),
        )
        task_id = cursor.lastrowid
        task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _task_to_response(task)


@router.get("/", response_model=TaskListResponse)
async def get_tasks(
    current_user: dict = Depends(get_current_user),
    search: Optional[str] = Query(None, description="Search in title/description"),
    status_filter: Optional[str] = Query(None, alias="status", description="Filter by status"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
):
    with get_db() as db:
        query = "SELECT * FROM tasks WHERE user_id = ?"
        count_query = "SELECT COUNT(*) FROM tasks WHERE user_id = ?"
        params: list = [current_user["id"]]
        count_params: list = [current_user["id"]]

        if search:
            query += " AND (title LIKE ? OR description LIKE ?)"
            count_query += " AND (title LIKE ? OR description LIKE ?)"
            search_term = f"%{search}%"
            params.extend([search_term, search_term])
            count_params.extend([search_term, search_term])

        if status_filter and status_filter in ("pending", "completed"):
            query += " AND status = ?"
            count_query += " AND status = ?"
            params.append(status_filter)
            count_params.append(status_filter)

        if priority and priority in ("low", "medium", "high"):
            query += " AND priority = ?"
            count_query += " AND priority = ?"
            params.append(priority)
            count_params.append(priority)

        total = db.execute(count_query, count_params).fetchone()[0]

        query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
        params.extend([limit, (page - 1) * limit])

        tasks = db.execute(query, params).fetchall()
        return TaskListResponse(
            tasks=[_task_to_response(t) for t in tasks],
            total=total,
        )


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(task_id: int, current_user: dict = Depends(get_current_user)):
    with get_db() as db:
        task = db.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, current_user["id"]),
        ).fetchone()
        if not task:
            raise HTTPException(status_code=404, detail="Task not found")
        return _task_to_response(task)


@router.put("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int, task_data: TaskUpdate, current_user: dict = Depends(get_current_user)
):
    with get_db() as db:
        existing = db.execute(
            "SELECT * FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, current_user["id"]),
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Task not found")

        updates = {}
        if task_data.title is not None:
            updates["title"] = task_data.title
        if task_data.description is not None:
            updates["description"] = task_data.description
        if task_data.status is not None:
            updates["status"] = task_data.status
        if task_data.priority is not None:
            updates["priority"] = task_data.priority

        if updates:
            set_clause = ", ".join(f"{k} = ?" for k in updates)
            values = list(updates.values())
            values.extend([task_id, current_user["id"]])
            db.execute(
                f"UPDATE tasks SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ? AND user_id = ?",
                values,
            )

        task = db.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
        return _task_to_response(task)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(task_id: int, current_user: dict = Depends(get_current_user)):
    with get_db() as db:
        existing = db.execute(
            "SELECT id FROM tasks WHERE id = ? AND user_id = ?",
            (task_id, current_user["id"]),
        ).fetchone()
        if not existing:
            raise HTTPException(status_code=404, detail="Task not found")
        db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))


def _task_to_response(task) -> TaskResponse:
    return TaskResponse(
        id=task["id"],
        user_id=task["user_id"],
        title=task["title"],
        description=task["description"],
        status=task["status"],
        priority=task["priority"],
        created_at=str(task["created_at"]),
        updated_at=str(task["updated_at"]),
    )
