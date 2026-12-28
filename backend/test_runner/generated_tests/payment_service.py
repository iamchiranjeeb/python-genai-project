def process_payment(payment_gateway, payment_id):
    return payment_gateway.charge(payment_id)
