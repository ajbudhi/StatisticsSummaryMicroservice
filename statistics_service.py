# statistics_service.py: Statistics/Summary microservice.
# It counts how many records have each value of a field, with percentages.


import json
import zmq

PORT = 5567


def error_reply(message):
    return {"status": "error", "message": message}


def count_values(records, field):
    """Count how many records have each value of the field, with percentages."""
    counts = {}

    for record in records:
        value = record.get(field)
        counts[value] = counts.get(value, 0) + 1

    total = len(records)
    percentages = {}
    if total > 0:
        for value in counts:
            percentages[value] = round(counts[value] / total * 100, 1)

    return {"status": "ok", "total": total, "counts": counts, "percentages": percentages}


def handle_request(request):
    """Look at one request and return the reply."""
    if not isinstance(request, dict):
        return error_reply("Request must be a JSON object")
    records = request.get("records")
    if not isinstance(records, list):
        return error_reply("Records is required and must be a list")
    field = request.get("field")
    if not isinstance(field, str) or field == "":
        return error_reply("field is required")
    action = request.get("action")
    if action == "count":
        return count_values(records, field)
    return error_reply("Unknown action: " + str(action))


def main():
    context = zmq.Context()
    socket = context.socket(zmq.REP)
    socket.bind("tcp://*:" + str(PORT))
    print("Statistics/Summary microservice is running on port " + str(PORT))
    print("Press the Control key and the C key together to stop it.")

    try:
        while True:
            if socket.poll(500) == 0:
                continue
            message = socket.recv_string()
            try:
                request = json.loads(message)
                print("Received a request: " + str(request))
                reply = handle_request(request)
            except json.JSONDecodeError:
                print("Received a request that is not valid JSON text")
                reply = error_reply("Request must be valid JSON text")
            except Exception as problem:
                reply = error_reply("Something went wrong: " + str(problem))
            socket.send_string(json.dumps(reply))
            print("Sent a reply: " + str(reply))
    except KeyboardInterrupt:
        print("Statistics/Summary microservice stopped.")
    finally:
        socket.close()
        context.term()

if __name__ == "__main__":
    main()