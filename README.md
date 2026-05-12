## What does project do:
A simple URL shortner, You give it a long URL like https://google.com and it gives you back a short code like http://localhost:8000/ab12cd. Anyone who visits that short link gets redirected to the original URL. 
it also keeps track of how many times each link was clicked.



## Tools used and why:
FastAPI — builds the API. This is what lets you send requests and get responses back. 
OpenTelemetry — watches what your app is doing behind the scenes. Every time someone hits an endpoint, it prints a trace in your terminal showing exactly what ran. 
Prometheus — counts things. It keeps track of how many links were created, how many times each link was clicked, and makes that data available at /metrics. 


How to run it: 
# 1. Activate the virtual environment
venv\Scripts\activate

# 2. Start the app
uvicorn main:app --reload
