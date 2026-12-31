from fastapi import APIRouter, HTTPException, Path, Query, Response, status
from psycopg import Error as PsycopgError

from ...db import pool
from . import service
from .schemas import (
    InvoiceCreate,
    InvoiceRead,
    InvoiceUpdate,
    PaymentCreate,
    PaymentMethodRead,
    PaymentRead,
)

router = APIRouter()


def _http_error(exc: Exception) -> HTTPException:
    if isinstance(exc, service.FinanceError):
        return HTTPException(status_code=exc.status_code, detail=exc.detail)
    if isinstance(exc, PsycopgError):
        translated = service.translate_database_error(exc)
        return HTTPException(status_code=translated.status_code, detail=translated.detail)
    raise exc


@router.get("/payment-methods", response_model=list[PaymentMethodRead], tags=["Facturación y pagos"])
def payment_methods():
    with pool.connection() as conn:
        return service.list_payment_methods(conn)


@router.get("/invoices", response_model=list[InvoiceRead], tags=["Facturación y pagos"])
def list_invoices(
    id_hotel: int | None = Query(default=None, gt=0),
    estado: str | None = Query(default=None, pattern="^(BORRADOR|EMITIDA|ANULADA)$"),
    q: str | None = Query(default=None, max_length=120),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
):
    try:
        with pool.connection() as conn:
            return service.list_invoices(conn, id_hotel, estado, q, limit, offset)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.get("/invoices/{invoice_id}", response_model=InvoiceRead, tags=["Facturación y pagos"])
def get_invoice(invoice_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.get_invoice(conn, invoice_id)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.post("/invoices", status_code=status.HTTP_201_CREATED, response_model=InvoiceRead, tags=["Facturación y pagos"])
def create_invoice(payload: InvoiceCreate):
    try:
        with pool.connection() as conn:
            return service.create_invoice(conn, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.patch("/invoices/{invoice_id}", response_model=InvoiceRead, tags=["Facturación y pagos"])
def update_invoice(payload: InvoiceUpdate, invoice_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.update_invoice(conn, invoice_id, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.post("/invoices/{invoice_id}/issue", response_model=InvoiceRead, tags=["Facturación y pagos"])
def issue_invoice(invoice_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.issue_invoice(conn, invoice_id)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.post("/invoices/{invoice_id}/void", response_model=InvoiceRead, tags=["Facturación y pagos"])
def void_invoice(invoice_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.void_invoice(conn, invoice_id)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.post(
    "/invoices/{invoice_id}/payments",
    status_code=status.HTTP_201_CREATED,
    response_model=PaymentRead,
    tags=["Facturación y pagos"],
)
def create_payment(payload: PaymentCreate, invoice_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.create_payment(conn, invoice_id, payload)
    except Exception as exc:
        raise _http_error(exc) from exc


@router.post("/payments/{payment_id}/void", response_model=PaymentRead, tags=["Facturación y pagos"])
def void_payment(payment_id: int = Path(gt=0)):
    try:
        with pool.connection() as conn:
            return service.void_payment(conn, payment_id)
    except Exception as exc:
        raise _http_error(exc) from exc
