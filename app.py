from flask import Flask, request, jsonify
from pymongo import MongoClient
from bson import ObjectId
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)

client = MongoClient(os.getenv("MONGODB_URI"))
db = client[os.getenv("DB_NAME")]

employees = db["employees"]


# CREATE - Add Employee
@app.route("/employees", methods=["POST"])
def add_employee():

    data = request.get_json()

    required = ["name", "email", "role", "salary", "department"]

    if not data or not all(field in data for field in required):
        return jsonify({"error": "Missing required fields"}), 400

    employee = {
        "name": data["name"],
        "email": data["email"],
        "role": data["role"],
        "salary": data["salary"],
        "department": data["department"]
    }

    result = employees.insert_one(employee)

    return jsonify({
        "message": "Employee added successfully",
        "id": str(result.inserted_id)
    }), 201


# READ - Get All Employees
@app.route("/employees", methods=["GET"])
def get_employees():

    result = []

    for employee in employees.find():
        employee["_id"] = str(employee["_id"])
        result.append(employee)

    return jsonify(result)


# READ - Get Employee By ID
@app.route("/employees/<id>", methods=["GET"])
def get_employee(id):

    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    employee = employees.find_one({
        "_id": ObjectId(id)
    })

    if employee:
        employee["_id"] = str(employee["_id"])
        return jsonify(employee)

    return jsonify({"error": "Employee not found"}), 404


# UPDATE - Update Employee
@app.route("/employees/<id>", methods=["PUT"])
def update_employee(id):

    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    data = request.get_json()

    allowed_fields = ["name", "email", "role", "salary", "department"]

    update_data = {
        key: data[key]
        for key in allowed_fields
        if key in data
    }

    if not update_data:
        return jsonify({"error": "No valid data to update"}), 400

    result = employees.update_one(
        {"_id": ObjectId(id)},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        return jsonify({"error": "Employee not found"}), 404

    return jsonify({
        "message": "Employee updated successfully"
    })


# DELETE - Delete Employee
@app.route("/employees/<id>", methods=["DELETE"])
def delete_employee(id):

    if not ObjectId.is_valid(id):
        return jsonify({"error": "Invalid ID"}), 400

    result = employees.delete_one({
        "_id": ObjectId(id)
    })

    if result.deleted_count == 0:
        return jsonify({"error": "Employee not found"}), 404

    return jsonify({
        "message": "Employee deleted successfully"
    })


if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)