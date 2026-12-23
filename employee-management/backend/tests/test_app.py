from app import create_app

def test_crud_and_validation():
    app=create_app({"TESTING":True,"SQLALCHEMY_DATABASE_URI":"sqlite://"})
    with app.test_client() as c:
        assert c.get("/health").status_code == 200
        assert c.get("/ready").status_code == 200
        assert c.post("/api/employees",json={"name":"Incomplete"}).status_code == 400
        payload={"name":"Asha Rao","email":"asha@example.com","department":"Platform","role":"Engineer"}
        r=c.post("/api/employees",json=payload)
        assert r.status_code == 201
        eid=r.get_json()["id"]
        assert c.get(f"/api/employees/{eid}").status_code == 200
        assert c.put(f"/api/employees/{eid}",json={"role":"Lead"}).status_code == 200
        assert c.delete(f"/api/employees/{eid}").status_code == 204
        assert c.get(f"/api/employees/{eid}").status_code == 404
