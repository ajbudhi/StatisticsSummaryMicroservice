# StatisticsSummaryMicroservice

## What this microservice does

The Statistics/Summary microservice receives a list of records and the name of a field, then counts how many records have each value of that field and what percentage of the total each value is. It does not know anything about your program, so it works for any kind of record, such as flashcards with a status, tasks marked done or to do, or characters with a race.

It can do one thing:

* **count**: for one field, return the total number of records, the count for each value, and each value's percentage of the total (rounded to one decimal place).

The microservice uses ZeroMQ with the Request Reply pattern and listens on port 5567. All messages are JSON text.

## How to run it

1. Install the ZeroMQ library for Python: `pip install pyzmq`
2. Start the microservice and leave it running: `python3 statistics_service.py`
3. To stop it, press the Control key and the C key together.

## How to REQUEST data from the microservice

Connect a ZeroMQ REQ socket to `tcp://localhost:5567`, turn your request into JSON text, and send it. Send one request at a time. The microservice sends back exactly one reply for each request.

Request parameters:

* **action** (required): `"count"`
* **records** (required): a list of records, where each record is a JSON object (a Python dictionary)
* **field** (required): the name of the field to count, such as `"status"`

Example request call (Python with pyzmq):

```python
import zmq
import json

context = zmq.Context()
socket = context.socket(zmq.REQ)
socket.connect("tcp://localhost:5567")

request = {
    "action": "count",
    "records": [
        {"status": "known"},
        {"status": "known"},
        {"status": "learning"}
    ],
    "field": "status"
}
socket.send_string(json.dumps(request))
```

## How to RECEIVE data from the microservice

After you send a request, wait for the reply on the same socket. The reply is JSON text, so turn it back into a Python dictionary with `json.loads`.

If the request worked, the reply looks like this:

```python
{"status": "ok", "total": 3, "counts": {"known": 2, "learning": 1},
 "percentages": {"known": 66.7, "learning": 33.3}}
```

* **total** is the number of records you sent.
* **counts** has one entry for each value of the field.
* **percentages** has the same values, each as a percentage for the total, rounded to one decimal place.
* An empty list of records gives back a total of 0 and empty counts and percentages, not an error.

If something is wrong with the request, the reply looks like this, and the microservice keeps running so it can answer your next request:

```python
{"status": "error", "message": "...what went wrong..."}
```

Possible error messages:
* `Request must be a JSON object`
* `Records is required and must be a list`
* `field is required`
* `Unknown action: <the action you sent>`

Example receive call (Python with pyzmq), which continues from the request above:

```python
reply = json.loads(socket.recv_string())

if reply["status"] == "ok":
    print(reply["counts"], reply["percentages"])
else:
    print(reply["message"])
```

## How to test it

1. Start the microservice: `python3 statistics_service.py`
2. Open a second terminal in the same folder and run the test program: `python3 test_statistics.py`
3. The test program prints each request, each reply, and PASS or FAIL for each test.