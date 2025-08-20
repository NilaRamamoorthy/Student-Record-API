from flask import Flask, request, jsonify, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_restful import Resource, Api
from flask_cors import CORS

app = Flask(__name__)
CORS(app)
api = Api(app)

# ---------------- DB Setup ----------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///students.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ---------------- Models ----------------
class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    roll = db.Column(db.String(50), nullable=False, unique=True)
    grade = db.Column(db.String(2), nullable=False)

    def as_dict(self):
        return {"id": self.id, "name": self.name, "roll": self.roll, "grade": self.grade}

# ---------------- Initialize DB ----------------
with app.app_context():
    db.create_all()

# ---------------- Helper ----------------
def validate_grade(grade):
    return grade in ["A", "B", "C", "D"]

# ---------------- API Resources ----------------
class StudentListResource(Resource):
    def get(self):
        students = Student.query.all()
        return [s.as_dict() for s in students]

    def post(self):
        data = request.get_json()
        if not data or not data.get("name") or not data.get("roll") or not data.get("grade"):
            return {"error": "Name, roll, and grade required"}, 400
        if not validate_grade(data["grade"]):
            return {"error": "Grade must be A, B, C, or D"}, 400
        if Student.query.filter_by(roll=data["roll"]).first():
            return {"error": "Roll number already exists"}, 400
        student = Student(name=data["name"], roll=data["roll"], grade=data["grade"])
        db.session.add(student)
        db.session.commit()
        return student.as_dict(), 201

class StudentResource(Resource):
    def get(self, student_id):
        student = Student.query.get_or_404(student_id)
        return student.as_dict()

    def put(self, student_id):
        student = Student.query.get_or_404(student_id)
        data = request.get_json()
        if "name" in data:
            student.name = data["name"]
        if "roll" in data:
            student.roll = data["roll"]
        if "grade" in data:
            if not validate_grade(data["grade"]):
                return {"error": "Grade must be A, B, C, or D"}, 400
            student.grade = data["grade"]
        db.session.commit()
        return student.as_dict()

    def delete(self, student_id):
        student = Student.query.get_or_404(student_id)
        db.session.delete(student)
        db.session.commit()
        return {"message": "Student deleted"}

# ---------------- Add Resources ----------------
api.add_resource(StudentListResource, "/students")
api.add_resource(StudentResource, "/students/<int:student_id>")

# ---------------- Frontend ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- Run App ----------------
if __name__ == "__main__":
    app.run(debug=False)
