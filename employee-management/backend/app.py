import os, time
from flask import Flask, jsonify, request, Response
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST

db = SQLAlchemy()
REQUESTS = Counter("http_requests_total", "HTTP requests", ["method","endpoint","status"])
LATENCY = Histogram("http_request_duration_seconds", "Request latency", ["endpoint"])

class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(255), unique=True, nullable=False)
    department = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(120), nullable=False)
    def to_dict(self):
        return {k:getattr(self,k) for k in ("id","name","email","department","role")}

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(SQLALCHEMY_DATABASE_URI=os.getenv("DATABASE_URL","sqlite:///employees.db"),
                      SQLALCHEMY_TRACK_MODIFICATIONS=False)
    if test_config: app.config.update(test_config)
    db.init_app(app)
    CORS(app, origins=os.getenv("CORS_ORIGINS","*").split(","))
    # Convenience for this learning project; use Alembic migrations in production.
    with app.app_context(): db.create_all()

    @app.before_request
    def begin(): request.started_at = time.perf_counter()

    @app.after_request
    def metrics(response):
        if request.path != "/metrics":
            REQUESTS.labels(request.method,request.path,str(response.status_code)).inc()
            LATENCY.labels(request.path).observe(time.perf_counter()-request.started_at)
        return response

    @app.get("/health")
    def health(): return jsonify(status="ok")

    @app.get("/ready")
    def ready():
        try:
            db.session.execute(db.text("SELECT 1"))
            return jsonify(status="ready")
        except Exception:
            db.session.rollback()
            return jsonify(status="not_ready"),503

    @app.get("/metrics")
    def metrics_endpoint():
        return Response(generate_latest(),mimetype=CONTENT_TYPE_LATEST)

    @app.get("/api/employees")
    def list_employees():
        return jsonify([e.to_dict() for e in Employee.query.order_by(Employee.id.desc()).all()])

    @app.post("/api/employees")
    def create_employee():
        data=request.get_json(silent=True) or {}
        keys=("name","email","department","role")
        missing=[k for k in keys if not str(data.get(k,"")).strip()]
        if missing: return jsonify(error="Missing required fields",fields=missing),400
        employee=Employee(**{k:str(data[k]).strip() for k in keys})
        db.session.add(employee)
        try: db.session.commit()
        except Exception:
            db.session.rollback()
            return jsonify(error="Email already exists or database constraint failed"),409
        return jsonify(employee.to_dict()),201

    @app.get("/api/employees/<int:employee_id>")
    def get_employee(employee_id):
        employee=db.session.get(Employee,employee_id)
        if not employee: return jsonify(error="Employee not found"),404
        return jsonify(employee.to_dict())

    @app.put("/api/employees/<int:employee_id>")
    def update_employee(employee_id):
        employee=db.session.get(Employee,employee_id)
        if not employee: return jsonify(error="Employee not found"),404
        data=request.get_json(silent=True) or {}
        for key in ("name","email","department","role"):
            if key in data:
                value=str(data[key]).strip()
                if not value: return jsonify(error=key+" cannot be empty"),400
                setattr(employee,key,value)
        try: db.session.commit()
        except Exception:
            db.session.rollback()
            return jsonify(error="Email already exists or database constraint failed"),409
        return jsonify(employee.to_dict())

    @app.delete("/api/employees/<int:employee_id>")
    def delete_employee(employee_id):
        employee=db.session.get(Employee,employee_id)
        if not employee: return jsonify(error="Employee not found"),404
        db.session.delete(employee)
        db.session.commit()
        return "",204
    return app
