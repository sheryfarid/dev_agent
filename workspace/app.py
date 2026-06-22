from flask import Flask, jsonify, request

app = Flask(__name__)

@app.route("/")
def home():
    return jsonify({"message": "Hello, World!"})

@app.route("/health")
def health():
    return jsonify({"status": "ok"})

@app.route("/divide")
def divide():
    a = request.args.get("a")
    b = request.args.get("b")
    
    if a is None or b is None:
        return jsonify({"error": "Both 'a' and 'b' parameters are required."}), 400

    try:
        a_float = float(a)
        b_float = float(b)
    except ValueError:
        return jsonify({"error": "Parameters 'a' and 'b' must be numbers."}), 400

    if b_float == 0:
        return jsonify({"error": "Division by zero is not allowed."}), 400

    result = a_float / b_float
    
    return jsonify({"result": result})

@app.route("/multiply")
def multiply():
    a = request.args.get("a")
    b = request.args.get("b")
    
    if a is None or b is None:
        return jsonify({"error": "Both 'a' and 'b' parameters are required."}), 400

    try:
        a_float = float(a)
        b_float = float(b)
    except ValueError:
        return jsonify({"error": "Parameters 'a' and 'b' must be numbers."}), 400

    result = a_float * b_float
    
    return jsonify({"result": result})

if __name__ == "__main__":
    app.run(debug=True)