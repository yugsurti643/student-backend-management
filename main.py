from fastapi import FastAPI, HTTPException
import psycopg2
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

connection = psycopg2.connect(os.getenv('POSTGRES_URL'))
   


# connection = psycopg2.connect(
#     host = 'localhost',
#     port = '5433',
#     database = 'postgres',
#     user = 'postgres',
#     password = 'postgres'
# )

class Student(BaseModel):
    id: int = None
    name: str = None
    course: str = None


# Get All Students
@app.get('/students')
def get_all_students():
    cursor = connection.cursor()
    cursor.execute('SELECT * FROM students')
    rows = cursor.fetchall() 
    print(rows)  # [(102, 'Elon', 'React), (101, 'Steve Jobs', 'AI')]
    result = []
    for row in rows:     # row --> (102, 'Elon', 'React')
        result.append({
            'id':row[0],
            'name':row[1],
            'course':row[2]
        })
    cursor.close()
    return result
    #[{'id':102, 'name':'Elon', 'course':'React'},{}]

@app.get('/students/{id}')
def get_single_student(id: int):
    try:
        cursor = connection.cursor()
        cursor.execute('SELECT * FROM students WHERE id=%s', (id,))
        row = cursor.fetchone()
        cursor.close()
        return {
            'id' : row[0],
            'name' : row[1],
            'course' : row[2]
        } 
    except:
        raise HTTPException(status_code=404, detail='ID Not Found')

# Create Student Record
@app.post('/students')
def create_student_record(student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('INSERT INTO students VALUES(%s, %s, %s)', (student.id, student.name, student.course))
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=201, detail='Student Record Successfully Created')
    except psycopg2.IntegrityError:
        connection.rollback()
        cursor.close()
        raise HTTPException(status_code=400, detail='ID Already Exists')

# Update Student Record
@app.put('/students/{id}')
def update_student_record(id: int, student: Student):
    try:
        cursor = connection.cursor()
        cursor.execute('UPDATE students SET id=%s, name=%s, course=%s WHERE id=%s', (student.id, student.name, student.course, id))
        if(cursor.rowcount == 0):
            cursor.close()
            raise HTTPException(status_code=404, detail='Invalid ID')
        connection.commit()
        cursor.close()
        raise HTTPException(status_code=200, detail='Record Updated Successfully!')
    except psycopg2.IntegrityError:
        raise HTTPException(status_code=400, detail='New ID already exists')


# Partial Update
@app.patch('/students/{id}')
def partial_update(id: int, student: Student):
    cursor = connection.cursor()
    if(student.id != None):
        cursor.execute('UPDATE students SET id=%s WHERE id=%s', (student.id, id))
    if(student.name != None):
        cursor.execute('UPDATE students SET name=%s WHERE id=%s', (student.name, id))
    if(student.course != None):
        cursor.execute('UPDATE students SET course=%s WHERE id=%s', (student.course, id))
    if(cursor.rowcount == 0):
        cursor.close()
        raise HTTPException(status_code=404, detail='Invalid ID')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record Partially Updated')

#delete
@app.delete('/students/{id}')
def delete_student(id: int):
    cursor = connection.cursor()
    cursor.execute('DELETE FROM students WHERE id=%s', (id,))
    if cursor.rowcount == 0:
        cursor.close()
        raise HTTPException(status_code=404, detail='Invalid ID')
    connection.commit()
    cursor.close()
    raise HTTPException(status_code=200, detail='Record Successfully Deleted')