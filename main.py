from fastapi import FastAPI, HTTPException
from fastapi.responses import RedirectResponse
from starlette.responses import Response
# OpenTelemetry - for tracing (seeing what your app is doing step by step)
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor, ConsoleSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
# Prometheus - for metrics (counting things like clicks, requests)
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

import random
import string





# SETUP OPENTELEMETRY
provider = TracerProvider()
provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter()))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(__name__)


# SETUP FASTAPI
app = FastAPI(title="URL Shortener API")
FastAPIInstrumentor.instrument_app(app) # attaches OpenTelemetry instrumentation to the FastAPI app


# SETUP PROMETHEUS METRICS
links_created = Counter(
    "links_created_total",       
    "How many short links made"  
)

link_clicked = Counter(
    "link_clicked_total",
    "How many times a short link was clicked",
    ["code"]  
)


# our data base "just a dictionary"
db = {} 





# ROUTE TO CREATE SHORT URL
@app.post("/shorten")
def shorten_url(url: str):
    
    code = "".join(random.choices(string.ascii_lowercase + string.digits, k=6)) 
    db[code] = {"url": url, "clicks": 0}
    
    
    links_created.inc() #.inc is how you increment a Prometheus counter 

    return {
        "short_code": code,
        "visit_this": f"http://localhost:8000/{code}"
    }



# ROUTE TO RETURN STATS ABOUT A SHORT URL
@app.get("/stats/{code}")
def get_stats(code: str):
    if code not in db:
        raise HTTPException(status_code=404, detail="Short code not found")
    
    return db[code]
    


# ROUTE TO GET METRICS
@app.get("/metrics")
def metrics():
    # It returns all your counters as plain text
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)




# ROUTE TO REDIRECT SHORT URL
@app.get("/{code}")
def redirect(code: str):
    
    if code not in db:
        raise HTTPException(status_code=404, detail="code not found")
    
    # update OWN dictionary to track clicks
    db[code]["clicks"] += 1
    
    # updates the Prometheus counter
    link_clicked.labels(code=code).inc() 
    
    
    with tracer.start_as_current_span("redirecting"):
        return RedirectResponse(db[code]["url"])
