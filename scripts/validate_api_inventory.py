"""Fail CI when documented API operations drift from the live OpenAPI schema."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import app  # noqa: E402

EXPECTED = {
    ("GET", "/api/v1/cities"),
    ("GET", "/api/v1/hotel-categories"),
    ("GET", "/api/v1/currencies"),
    ("GET", "/api/v1/hotels/{hotel_id}/availability"),
    ("POST", "/api/v1/clients/from-person/{person_id}"),
    ("GET", "/api/v1/people"),
    ("POST", "/api/v1/people"),
    ("GET", "/api/v1/people/{person_id}"),
    ("PATCH", "/api/v1/people/{person_id}"),
    ("PATCH", "/api/v1/reservations/{reservation_id}"),
    ("POST", "/api/v1/reservations/{reservation_id}/rooms"),
    ("DELETE", "/api/v1/reservations/{reservation_id}/rooms/{room_id}"),
    ("POST", "/api/v1/reservations/{reservation_id}/guests"),
    ("PATCH", "/api/v1/reservations/{reservation_id}/guests/{person_id}"),
    ("DELETE", "/api/v1/reservations/{reservation_id}/guests/{person_id}"),
    ("PUT", "/api/v1/reservations/{reservation_id}/assignments"),
    ("PATCH", "/api/v1/reservations/{reservation_id}/status"),
    ("POST", "/api/v1/hotels"),
    ("PATCH", "/api/v1/hotels/{hotel_id}"),
    ("GET", "/api/v1/room-types"),
    ("POST", "/api/v1/room-types"),
    ("GET", "/api/v1/room-types/{type_id}"),
    ("PATCH", "/api/v1/room-types/{type_id}"),
    ("DELETE", "/api/v1/room-types/{type_id}"),
    ("POST", "/api/v1/hotels/{hotel_id}/rooms"),
    ("PATCH", "/api/v1/hotels/{hotel_id}/rooms/{room_id}"),
    ("POST", "/api/v1/hotels/{hotel_id}/currencies"),
    ("PATCH", "/api/v1/hotels/{hotel_id}/currencies/{currency_id}"),
    ("DELETE", "/api/v1/hotels/{hotel_id}/currencies/{currency_id}"),
    ("PATCH", "/api/v1/hotels/{hotel_id}/room-rates/{rate_id}"),
    ("GET", "/api/v1/service-categories"),
    ("POST", "/api/v1/service-categories"),
    ("GET", "/api/v1/service-categories/{category_id}"),
    ("PATCH", "/api/v1/service-categories/{category_id}"),
    ("DELETE", "/api/v1/service-categories/{category_id}"),
    ("GET", "/api/v1/services"),
    ("POST", "/api/v1/services"),
    ("GET", "/api/v1/services/{service_id}"),
    ("PATCH", "/api/v1/services/{service_id}"),
    ("DELETE", "/api/v1/services/{service_id}"),
    ("GET", "/api/v1/hotels/{hotel_id}/services"),
    ("POST", "/api/v1/hotels/{hotel_id}/services"),
    ("GET", "/api/v1/hotels/{hotel_id}/services/{service_id}"),
    ("PATCH", "/api/v1/hotels/{hotel_id}/services/{service_id}"),
    ("DELETE", "/api/v1/hotels/{hotel_id}/services/{service_id}"),
    ("GET", "/api/v1/hotels/{hotel_id}/service-rates"),
    ("POST", "/api/v1/hotels/{hotel_id}/service-rates"),
    ("GET", "/api/v1/service-requests"),
    ("POST", "/api/v1/service-requests"),
    ("GET", "/api/v1/service-requests/{request_id}"),
    ("PATCH", "/api/v1/service-requests/{request_id}"),
    ("GET", "/api/v1/health"),
    ("GET", "/api/v1/hotels"),
    ("GET", "/api/v1/hotels/{hotel_id}"),
    ("GET", "/api/v1/hotels/{hotel_id}/rooms"),
    ("GET", "/api/v1/hotels/{hotel_id}/currencies"),
    ("GET", "/api/v1/hotels/{hotel_id}/room-rates"),
    ("POST", "/api/v1/hotels/{hotel_id}/room-rates"),
    ("GET", "/api/v1/reservations"),
    ("GET", "/api/v1/reservations/{reservation_id}"),
    ("POST", "/api/v1/reservations"),
    ("GET", "/api/v1/clients"),
    ("GET", "/api/v1/clients/{client_id}"),
    ("POST", "/api/v1/clients"),
    ("GET", "/api/v1/departments"),
    ("POST", "/api/v1/departments"),
    ("GET", "/api/v1/departments/{department_id}"),
    ("PATCH", "/api/v1/departments/{department_id}"),
    ("DELETE", "/api/v1/departments/{department_id}"),
    ("GET", "/api/v1/positions"),
    ("POST", "/api/v1/positions"),
    ("GET", "/api/v1/positions/{position_id}"),
    ("PATCH", "/api/v1/positions/{position_id}"),
    ("DELETE", "/api/v1/positions/{position_id}"),
    ("GET", "/api/v1/employees"),
    ("POST", "/api/v1/employees"),
    ("GET", "/api/v1/employees/{employee_id}"),
    ("PATCH", "/api/v1/employees/{employee_id}"),
    ("DELETE", "/api/v1/employees/{employee_id}"),
    ("GET", "/api/v1/employee-schedules"),
    ("POST", "/api/v1/employee-schedules"),
    ("GET", "/api/v1/employee-schedules/{schedule_id}"),
    ("PATCH", "/api/v1/employee-schedules/{schedule_id}"),
    ("DELETE", "/api/v1/employee-schedules/{schedule_id}"),
    ("GET", "/api/v1/facilities/types"),
    ("POST", "/api/v1/facilities/types"),
    ("GET", "/api/v1/facilities/types/{facility_type_id}"),
    ("PATCH", "/api/v1/facilities/types/{facility_type_id}"),
    ("DELETE", "/api/v1/facilities/types/{facility_type_id}"),
    ("GET", "/api/v1/facilities"),
    ("POST", "/api/v1/facilities"),
    ("GET", "/api/v1/facilities/{facility_id}"),
    ("PATCH", "/api/v1/facilities/{facility_id}"),
    ("DELETE", "/api/v1/facilities/{facility_id}"),
    ("GET", "/api/v1/equipment/types"),
    ("POST", "/api/v1/equipment/types"),
    ("GET", "/api/v1/equipment/types/{equipment_type_id}"),
    ("PATCH", "/api/v1/equipment/types/{equipment_type_id}"),
    ("DELETE", "/api/v1/equipment/types/{equipment_type_id}"),
    ("GET", "/api/v1/equipment"),
    ("POST", "/api/v1/equipment"),
    ("GET", "/api/v1/equipment/{equipment_id}"),
    ("PATCH", "/api/v1/equipment/{equipment_id}"),
    ("DELETE", "/api/v1/equipment/{equipment_id}"),
    ("GET", "/api/v1/incidents"),
    ("POST", "/api/v1/incidents"),
    ("GET", "/api/v1/incidents/{incident_id}"),
    ("PATCH", "/api/v1/incidents/{incident_id}"),
    ("DELETE", "/api/v1/incidents/{incident_id}"),
    ("GET", "/api/v1/maintenance-interventions"),
    ("POST", "/api/v1/maintenance-interventions"),
    ("GET", "/api/v1/maintenance-interventions/{intervention_id}"),
    ("GET", "/api/v1/invoices"),
    ("GET", "/api/v1/invoices/{invoice_id}"),
    ("GET", "/api/v1/payment-methods"),
    ("GET", "/api/v1/dashboard/summary"),
    ("POST", "/api/v1/auth/login"),
    ("GET", "/api/v1/auth/me"),
    ("POST", "/api/v1/auth/logout"),
    ("POST", "/api/v1/auth/switch-hotel"),
    ("POST", "/api/v1/auth/password"),
    ("PATCH", "/api/v1/invoices/{invoice_id}"),
    ("POST", "/api/v1/invoices"),
    ("POST", "/api/v1/invoices/{invoice_id}/issue"),
    ("POST", "/api/v1/invoices/{invoice_id}/payments"),
    ("POST", "/api/v1/invoices/{invoice_id}/void"),
    ("POST", "/api/v1/payments/{payment_id}/void"),
    ("PATCH", "/api/v1/maintenance-interventions/{intervention_id}"),
    ("DELETE", "/api/v1/maintenance-interventions/{intervention_id}"),
    ("POST", "/api/v1/maintenance-interventions/{intervention_id}/employees"),
    ("PATCH", "/api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}"),
    ("DELETE", "/api/v1/maintenance-interventions/{intervention_id}/employees/{employee_id}"),
}


def main() -> None:
    document = app.openapi()
    actual = {
        (method.upper(), path)
        for path, operations in document["paths"].items()
        for method in operations
        if path != "/" and method.lower() in {"get", "post", "put", "patch", "delete"}
    }
    missing = sorted(EXPECTED - actual)
    undocumented = sorted(actual - EXPECTED)
    if missing or undocumented:
        print(f"Missing from OpenAPI: {missing}")
        print(f"New/changed routes to document: {undocumented}")
        raise SystemExit(1)
    print(f"OK: OpenAPI matches the {len(EXPECTED)} documented HTTP operations.")


if __name__ == "__main__":
    main()
