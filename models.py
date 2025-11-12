from datetime import datetime
from flask_login import UserMixin
from extensions import db


class User(UserMixin, db.Model):
    """Application user model.

    Fields:
    - username: unique login name
    - password_hash: hashed password
    - role: 'teacher' or 'student'
    """

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), nullable=False, default="student")

    def __repr__(self):
        return f"<User {self.username} ({self.role})>"


class Result(db.Model):
    """Stores evaluation results per student submission.

    Fields:
    - student_id: foreign key to User(id)
    - score: numeric score computed from OCR vs answer key
    - pass_fail: 'PASS' or 'FAIL'
    - subject_code: short subject or paper code (e.g., CCS345)
    - image_path: local path of uploaded answer sheet image
    - ocr_text: raw extracted OCR text for auditing
    - created_at: timestamp of evaluation
    """

    id = db.Column(db.Integer, primary_key=True)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    score = db.Column(db.Float, nullable=False)
    pass_fail = db.Column(db.String(10), nullable=False)
    subject_code = db.Column(db.String(80), nullable=True)
    image_path = db.Column(db.String(255), nullable=True)
    ocr_text = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    student = db.relationship("User", backref=db.backref("results", lazy=True))

    def __repr__(self):
        return f"<Result student={self.student_id} score={self.score} {self.pass_fail}>"


class RevaluationRequest(db.Model):
    """Links a student result to a revaluation workflow.

    Fields:
    - result_id: target result to re-evaluate
    - student_id: requester (must match Result.student_id)
    - status: 'pending' or 'completed'
    - teacher_notes: optional notes added by teacher
    - created_at / updated_at: timestamps
    """

    id = db.Column(db.Integer, primary_key=True)
    result_id = db.Column(db.Integer, db.ForeignKey("result.id"), nullable=False)
    student_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    status = db.Column(db.String(20), default="pending")
    teacher_notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    result = db.relationship("Result", backref=db.backref("revaluation_requests", lazy=True))
    student = db.relationship("User")

    def __repr__(self):
        return f"<RevaluationRequest result={self.result_id} status={self.status}>"
