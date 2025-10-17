from fastapi import FastAPI, status, HTTPException
from pydantic import BaseModel
from datetime import datetime, timezone
from typing import Dict, Optional

app = FastAPI(title="Todo List")

class TaskCreate(BaseModel):
    title:str
    description:str

class Task(TaskCreate):
    created_at:datetime
    updated_at: datetime
    is_completed: bool

class TaskUpdate(BaseModel):
    id:int
    title: Optional[str]=None
    description: Optional[str]=None


class Database:
    created_id=1
    def __init__(self):
        self._task: Dict[int, Task] = {}


    def add(self, task: Task):
        self._task[Database.created_id] = task
        Database.created_id+=1

    def get_tasks(self):
        return self._task
                
task_instance=Database()

# Endoints

@app.get("/")
def index():
    return{
        "message": "Todo App"
    } 

@app.get("/tasks")
def get_all_task():
    tasks = task_instance.get_tasks()
    return {
        "data": tasks
    }

@app.get("/tasks/completed")
def completed_tasks():
    completed={}
    for id, task in task_instance._task.items():
        if task_instance._task[id].is_completed==True:
            completed[id]=task
    return {
        "completed tasks": completed
    }

@app.get("/tasks/uncompleted")
def uncompleted_tasks():
    uncompleted={}
    for id, task in task_instance._task.items():
        if task_instance._task[id].is_completed==False:
            uncompleted[id]=task
    return {
        "Uncompleted tasks": uncompleted
    }

@app.get("/tasks/{id}")
def get_single_task(id: int):
    if id in task_instance._task:
        return {"task": task_instance._task[id]} 
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ID does not exist"
        )
    

    


@app.post("/tasks", status_code=status.HTTP_201_CREATED)
def add(task: TaskCreate):
    if not task.title or not task.description:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="All fields required"
        )

    new_task = Task(
        title=task.title,
        description=task.description,
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        is_completed=False
    )
    task_instance.add(new_task)
    task_id = Database.created_id - 1

    return {
        "success": True,
        "id": task_id,
        "data":new_task,
        "message": "Task created successfully"
    }



@app.patch("/tasks")
def partial_update(task: TaskUpdate):
    if not task.title and not task.description:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Atleast One field is required"
        )
    
    elif task.id not in task_instance._task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ID does not exist"
        )
    
    else:
        if task.title:
            task_instance._task[task.id].title= task.title
        if task.description:    
            task_instance._task[task.id].description= task.description

        task_instance._task[task.id].updated_at=datetime.now(timezone.utc)

        return {
            "message": "Task updated successfully",
            "task": task_instance._task[task.id]
        }



@app.patch("/tasks/{id}") 
def complete_task(id: int):
    if id in task_instance._task:
        task_instance._task[id].is_completed=True
        task_instance._task[id].updated_at = datetime.now(timezone.utc)
        return {
            "message": "Task marked as completed successfully",
            "task": task_instance._task[id]
        }

    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ID does not exist"
        )      
    

@app.delete("/tasks/{id}")    
def delete_task(id: int):
    if id in task_instance._task:
        del task_instance._task[id]
        return {"message": "Task deleted successfully"} 
    else:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="ID does not exist"
        )
    