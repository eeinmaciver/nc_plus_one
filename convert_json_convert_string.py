def json_to_boolean(json, x, y):
    json.load(json)
    value = json + x + y
    return bool(value)

json_to_boolean({"key": "value"}, 1, 2)