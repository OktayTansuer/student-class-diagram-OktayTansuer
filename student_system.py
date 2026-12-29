from flask import Flask, request, jsonify

app = Flask(__name__)

class Course:
  def __init__(self, code, title, capacity=30):
    self.code = code
    self.title = title
    self.capacity = capacity
    self.students = []

  def add_student(self, student):
    if len(self.students) >= self.capacity:
      print(f"{self.code} is full.")
      return False
    if student not in self.students:
      self.students.append(student)
      return True
    return False

  def remove_student(self, student):
    if student in self.students:
      self.students.remove(student)
      return True
    return False

  def to_dict(self):
    return {
        "code": self.code,
        "title": self.title,
        "capacity": self.capacity,
        "enrolled": len(self.students)
    }

class Student:
  def __init__(self, name, student_id, major):
    self.name = name
    self.student_id = student_id
    self.major = major
    self.courses = []

  def enroll(self, course):
    if course.add_student(self):
      self.courses.append(course)
      print(f"{self.name} enrolled {course.code}.")
      return True
    return False

  def drop(self, course):
    if course.remove_student(self):
      self.courses.remove(course)
      print(f"{self.name} dropped {course.code}.")
      return True
    return False

  def get_courses(self):
    return [f"{c.code} - {c.title}" for c in self.courses]

  def to_dict(self):
    return {
        "student_id": self.student_id,
        "name": self.name,
        "major": self.major,
        "courses": self.get_courses()
    }

c1 = Course("CS101", "Introduction to Programming")
c2 = Course("MATH201", "Calculus II")
courses_db = [c1, c2]

s1 = Student("Ahmet Kara", 102, "Computer Engineering")
s1.enroll(c1)
students_db = [s1]

@app.route('/courses', methods=['GET'])
def get_courses():
  result = []
  for c in courses_db:
    result.append(c.to_dict())
  return jsonify(result), 200

@app.route('/students', methods=['GET'])
def get_students():
  result = []
  for s in students_db:
    result.append(s.to_dict())
  return jsonify(result), 200

@app.route('/students/<int:student_id>', methods=['GET'])
def get_student(student_id):
  for s in students_db:
    if s.student_id == student_id:
      return jsonify(s.to_dict()), 200
  return jsonify({"error": "Student not found"}), 404

@app.route('/students', methods=['POST'])
def add_student():
  data = request.get_json()
  for s in students_db:
    if s.student_id == data['student_id']:
      return jsonify({"error": "Student ID already exists"}), 400
  new_student = Student(data['name'], data['student_id'], data['major'])
  students_db.append(new_student)
  return jsonify(new_student.to_dict()), 201

@app.route('/students/<int:student_id>/enroll', methods=['POST'])
def enroll_course(student_id):
  data = request.get_json()
  course_code = data.get('course_code')

  found_student = None
  for s in students_db:
    if s.student_id == student_id:
      found_student = s
      break

  found_course = None
  for c in courses_db:
    if c.code == course_code:
      found_course = c
      break

  if found_student is None or found_course is None:
    return jsonify({"error": "Student or course not found"}), 404

  if found_student.enroll(found_course):
    return jsonify(found_student.to_dict()), 200
  else:
    return jsonify({"error": "Enrollment failed"}), 400

@app.route('/students/<int:student_id>/drop', methods=['POST'])
def drop_course(student_id):
  data = request.get_json()
  course_code = data.get('course_code')

  found_student = None
  for s in students_db:
    if s.student_id == student_id:
      found_student = s
      break

  found_course = None
  for c in courses_db:
    if c.code == course_code:
      found_course = c
      break

  if found_student is None or found_course is None:
    return jsonify({"error": "Student or course not found"}), 404

  if found_student.drop(found_course):
    return jsonify(found_student.to_dict()), 200
  else:
    return jsonify({"error": "Drop failed"}), 400

@app.route('/students/<int:student_id>', methods=['PUT'])
def update_student(student_id):
  data = request.get_json()
  for s in students_db:
    if s.student_id == student_id:
      if 'name' in data:
        s.name = data['name']
      if 'major' in data:
        s.major = data['major']
      return jsonify(s.to_dict()), 200
  return jsonify({"error": "Student not found"}), 404

@app.route('/students/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
  for s in students_db:
    if s.student_id == student_id:
      for c in s.courses[:]:
        s.drop(c)
      students_db.remove(s)
      return jsonify({"message": "Student deleted"}), 200
  return jsonify({"error": "Student not found"}), 404

if __name__ == '__main__':
  app.run(debug=True)
