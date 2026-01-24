from flask import Flask

app = Flask(__name__)

@app.route('/')
def test():
    return "Flask is working!"

@app.route('/test')
def test_route():
    return "Test route is working!"

if __name__ == '__main__':
    print("Starting test Flask app...")
    app.run(debug=True, host='0.0.0.0', port=5001)