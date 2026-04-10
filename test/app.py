from flask import Flask, render_template, request
import json

from graph import build_graph

app = Flask(__name__)

graph = build_graph()

# Load contract
with open("contract.json") as f:
    contract = json.load(f)


@app.route("/", methods=["GET", "POST"])
def index():
    result = None

    if request.method == "POST":
        try:
            input_data = json.loads(request.form["data"])

            state = {
                "input_data": input_data,
                "contract": contract
            }

            result = graph.invoke(state)

        except Exception as e:
            result = {"error": str(e)}

    return render_template("index.html", result=result)


if __name__ == "__main__":
    app.run(debug=True)