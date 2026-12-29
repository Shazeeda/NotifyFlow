def generate_notification(event_type: str):
    templates = {
        "policy_renewal": "Your insurance policy is approaching renewal.",
        "payment_due": "Your insurance payment is due soon.",
        "payment_received": "Thank you for your payment.",
        "claim_update": "The status of your claim has been updated."
    }

    return templates.get(event_type)
