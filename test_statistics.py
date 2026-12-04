import zmq
import json
from datetime import date, timedelta

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5567")

def ask(request):
    print("Sending:  ", request)
    socket.send_string(json.dumps(request))
    reply = json.loads(socket.recv_string())
    print("Received: ", reply)
    return reply


# Test 1
print("Test 1: 8 known and 4 learning")
records = [{"status": "known"}] * 8 + [{"status": "learning"}] * 4
reply = ask({"action": "count", "records": records, "field": "status"})

if reply["total"] == 12 and reply["counts"] == {"known": 8, "learning": 4} and reply["percentages"] == {"known": 66.7, "learning": 33.3}:
    print("PASS")
else:
    print("FAIL")


# Test 2
print("Test 2: empty list")
records = []
reply = ask({"action": "count", "records": records, "field": "status"})

if reply["status"] == "ok" and reply["total"] == 0 and reply["counts"] == {} :
    print("PASS")
else:
    print("FAIL")