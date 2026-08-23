import json
from fastapi import FastAPI, Request, Form
from fastapi.responses import RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from services.alarm_service import get_all_alarms
from services.production_service import get_production_summary
from fastapi.responses import JSONResponse
from services.demo.demo_engine import get_factory_data

from services.machine_service import (
    get_all_machines,
    add_machine,
    get_cycle_chart_data,
    get_machine_by_id,
    update_machine,
    delete_machine,
    get_dashboard_stats,
    search_machines
)
app = FastAPI(title="FactoryVista AI")

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


# -----------------------------
# Dashboard
# -----------------------------
@app.get("/")
def home(
    
    request: Request,
    search: str = ""
):

    machines = search_machines(search) if search else get_all_machines()

    stats = get_dashboard_stats()
    production = get_production_summary()
    chart = get_cycle_chart_data()
    alarms = get_all_alarms()
    print("Chart Data:", chart)
    print("Chart Data:")
    print(chart)

    print("Stats:", stats)

    
    print("\n===== Machine Status =====")
    for m in machines:
        print(f"{m['line']} | {m['op_no']} | {m['station_name']} --> {m['status']}")
    print("==========================")
    print("Dashboard Stats:", stats)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
    "machines": machines,
    "stats": stats,
    "chart": chart,
    "production": production,
    "alarms": alarms,
    "search": search
}
    )

# -----------------------------
# Show Add Machine Page
# -----------------------------
@app.get("/add-machine")
def add_machine_page(request: Request):

    return templates.TemplateResponse(
        request=request,
        name="add_machine.html"
    )

@app.get("/edit-machine/{machine_id}")
def edit_machine(request: Request, machine_id: int):

    machine = get_machine_by_id(machine_id)

    return templates.TemplateResponse(
        request=request,
        name="edit_machine.html",
        context={
            "machine": machine
        }
    )
    


@app.get("/alarms")
def alarms_page(request: Request):

    alarms = get_all_alarms()

    return templates.TemplateResponse(
        request=request,
        name="alarms.html",
        context={
            "alarms": alarms
        }
    )
    
# -----------------------------
# Save Machine
# -----------------------------
@app.post("/add-machine")
def save_machine(
    line: str = Form(...),
    op_no: str = Form(...),
    station_name: str = Form(...),
    status: str = Form(...),
    cycle_time: int = Form(...),
    alarm: str = Form(...),
    production_count: int = Form(...)
):

    add_machine(
        line,
        op_no,
        station_name,
        status,
        cycle_time,
        alarm,
        production_count
    )

    return RedirectResponse(
        url="/",
        status_code=303
    )

    
    
    
    
@app.post("/edit-machine/{machine_id}")
def save_machine_update(
    machine_id: int,
    status: str = Form(...),
    cycle_time: int = Form(...),
    machine_name: str = Form(...),
    alarm: str = Form(...)
):

    update_machine(
        machine_id,
        machine_name,
        status,
        cycle_time,
        alarm
    )

    return RedirectResponse(
        url="/",
        status_code=303
    )
    
    
@app.post("/delete-machine/{machine_id}")
def delete_machine_route(machine_id: int):

    delete_machine(machine_id)

    return RedirectResponse(
        url="/",
        status_code=303
    )
    


@app.get("/api/dashboard")
def dashboard_api():

    machines = get_all_machines()

    stats = get_dashboard_stats()

    production = get_production_summary()

    chart = [
    {
        "line": m["line"],
        "op_no": m["op_no"],
        "station_name": m["station_name"],
        "cycle_time": m["cycle_time"],
        "status": m["status"],
        "alarm": m["alarm"]
    }
    for m in machines
]

    return JSONResponse({
        "stats": stats,
        "production": production,
        "machines": machines,
        "chart": chart
    })    
    
@app.get("/api/demo/live")
def demo_live():

    return get_factory_data()
   
   
# ==========================================
# Read Live Demo Data
# ==========================================

def read_demo_data():

    with open("factory_state.json", "r") as file:

        return json.load(file)
    
# ==========================================
# Demo Live API
# ==========================================

@app.get("/api/demo/live")

def demo_live():

    return read_demo_data()