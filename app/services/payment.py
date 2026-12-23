import uuid
from decimal import Decimal
from flask import current_app

from app.extensions import db
from app.models import Payment, Reservation


def process_payment(reservation: Reservation, payment_method: str = "pix") -> Payment:
    """Processa pagamento via Stripe (modo teste, se configurado) ou simulador local."""
    stripe_key = current_app.config.get("STRIPE_SECRET_KEY", "").strip()
    transaction_id = f"SLZ-{uuid.uuid4().hex[:12].upper()}"
    status = "approved"
    method = payment_method if payment_method in {"pix", "card", "stripe_test"} else "pix"

    if stripe_key and method == "stripe_test":
        try:
            import stripe

            stripe.api_key = stripe_key
            intent = stripe.PaymentIntent.create(
                amount=int(Decimal(reservation.total_price) * 100),
                currency="brl",
                description=f"Guia SLZ Reserva #{reservation.id} - {reservation.service.title}",
                automatic_payment_methods={"enabled": True, "allow_redirects": "never"},
            )
            transaction_id = intent.id
            status = "approved" if intent.status == "succeeded" else "pending"
        except Exception:
            # Em caso de erro na chave/rede de testes, mantém transação registrada como sandbox
            transaction_id = f"TEST-{uuid.uuid4().hex[:10].upper()}"
            status = "approved"

    if reservation.payment:
        payment = reservation.payment
        payment.amount = reservation.total_price
        payment.payment_method = method
        payment.transaction_id = transaction_id
        payment.status = status
    else:
        payment = Payment(
            reservation_id=reservation.id,
            amount=reservation.total_price,
            payment_method=method,
            transaction_id=transaction_id,
            status=status,
        )
        db.session.add(payment)

    if status == "approved":
        reservation.status = "confirmed"

    return payment


def refund_payment(reservation: Reservation) -> bool:
    """Cancela a reserva e marca pagamento aprovado como reembolsado."""
    reservation.status = "cancelled"
    if reservation.payment and reservation.payment.status == "approved":
        reservation.payment.status = "refunded"
        return True
    return False
