from jsonschema import validate, ValidationError

def validate_data(data, contract):
    try:
        # ✅ Correct path to schemaInline
        schema = contract["properties"]["payload"]["properties"]["schema"]["properties"]["schemaInline"]

        validate(instance=data, schema=schema)

        return {
            "status": "PASS",
            "errors": []
        }

    except ValidationError as e:
        return {
            "status": "FAIL",
            "errors": [str(e)]
        }