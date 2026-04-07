from fastapi import FastAPI,Depends,HTTPException
from database import SessionLocal
from models import Todo
from schemas import Todo as TodoSchema,TodoCreate
from sqlalchemy.orm import Session
from database import Base,engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

#Dependency for DB session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


#POST or create the data
@app.post("/todos",response_model=TodoSchema)
def create(todo: TodoCreate,db: Session=Depends(get_db)):
    db_todo = Todo(**todo.dict())
    db.add(db_todo)
    db.commit()
    db.refresh(db_todo)
    return db_todo

#Get or List all the data
@app.get("/alltodos",response_model=list[TodoSchema])
def get_all_todos(db: Session=Depends(get_db)):
    return db.query(Todo).all()

#Get or List only single todo
@app.get("/todos/{todo_id}",response_model=TodoSchema)
def get_todo(todo_id: int,db: Session=Depends(get_db)):
    todo=db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="Todo not found")
    return todo

@app.put("/todos/{todo_id}",response_model=TodoSchema)
def update_todo(todo_id: int,todo: TodoCreate,db: Session=Depends(get_db)):
    db_todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise HTTPException(status_code=404,detail="Todo not found")
    for key,value in todo.dict().items():
        setattr(db_todo,key,value)
    db.commit()
    db.refresh(db_todo)
    return db_todo


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int,db: Session=Depends(get_db)):
    db.query(Todo).filter(Todo.id == todo_id).delete()
    db.commit()
    return {"message": "Todo deleted successfully"}