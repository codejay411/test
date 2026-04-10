from flask import Flask, render_template, request, jsonify
import json
import pandas as pd

from core.graph import build_graph
from services.contract_loader import load_contract
from llm.llm_model import call_llm

app = Flask(__name__)

graph = build_graph()
contract = load_contract()

batch_results = []
selected_row_data = None


@app.route("/", methods=["GET", "POST"])
def dashboard():
    global batch_results

    if request.method == "POST":
        batch_results = []

        try:
            # JSON input
            if "data" in request.form and request.form["data"]:
                input_data = json.loads(request.form["data"])
                
                print(input_data)  # Debugging line

                # 🔥 FIX: convert single object → list
                if isinstance(input_data, dict):
                    input_data = [input_data]

                for idx, row in enumerate(input_data):
                    print("Processing row:", row)

                    state = {
                        "input_data": row,
                        "contract": contract,
                        "status": "PASS",
                        "errors": [],
                        "semantic_issues": []
                    }

                    result = graph.invoke(state)

                    batch_results.append({
                        "row_id": idx,
                        "input": row,
                        "result": result
                    })

            # CSV input
            elif "file" in request.files:
                df = pd.read_csv(request.files["file"])

                for idx, row in df.iterrows():
                    row_dict = row.to_dict()

                    state = {"input_data": row_dict, "contract": contract}
                    result = graph.invoke(state)

                    batch_results.append({
                        "row_id": idx,
                        "input": row_dict,
                        "result": result
                    })

        except Exception as e:
            return f"Error: {str(e)}"

    return render_template("dashboard.html", batch_results=batch_results)


# 🔥 Select row
@app.route("/row/<int:row_id>")
def get_row(row_id):
    global selected_row_data

    for row in batch_results:
        if row["row_id"] == row_id:
            selected_row_data = row
            return jsonify(row)

    return jsonify({"error": "Not found"})


# 🔥 Chat (context-aware)
@app.route("/chat", methods=["POST"])
def chat():
    global selected_row_data

    query = request.form["query"]

    if not selected_row_data:
        return {"response": "Please select a row first."}

    row_input = selected_row_data["input"]
    result = selected_row_data["result"]

    prompt = f"""
    You are a strict data debugging assistant.

    IMPORTANT RULES:
    - Answer ONLY based on the provided row data
    - DO NOT hallucinate or assume anything
    - If information is missing, say "Not available in this row"
    - Be precise and technical

    ---------------------
    ROW INPUT DATA:
    {json.dumps(row_input, indent=2)}

    VALIDATION STATUS:
    {result.get('status')}

    ERRORS:
    {result.get('errors')}


    USER QUESTION:
    {query}

    ANSWER (strictly based on row data):
    """

    response = call_llm(prompt)

    return {"response": response}


if __name__ == "__main__":
    app.run(debug=True)