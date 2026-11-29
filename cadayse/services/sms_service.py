import requests

from django.conf import settings
from django.utils import timezone

from .models import SMSNotification


def normalize_phone_number(phone):
    """
    U beddel phone number-ka Somalia
    international format.

    Tusaale:
    0637720034 -> +252637720034
    +252637720034 -> +252637720034
    """

    phone = str(phone).strip()

    if phone.startswith("+"):
        return phone

    if phone.startswith("00"):
        return "+" + phone[2:]

    if phone.startswith("0"):
        return "+252" + phone[1:]

    return "+252" + phone


def create_technician_sms(ticket):
    """
    Samee SMS notification oo u dir
    technician-ka loo assign-gareeyay ticket-ka.
    """

    technician = ticket.technician

    # Technician lama assign-gareyn
    if not technician:
        return None

    # Technician phone number ma laha
    if not technician.phone:
        return None

    # Ka ilaali duplicate SMS
    existing_sms = SMSNotification.objects.filter(
        ticket=ticket,
        technician=technician,
        status__in=["pending", "sent"],
    ).first()

    if existing_sms:
        return existing_sms

    # ==================================================
    # SHORT SMS MESSAGE
    # ==================================================

    message = (
        f"CADAYSE:\n"
        f"{ticket.ticket_id} laguu soo diray.\n"
        f"Macmiil: {ticket.customer.full_name}.\n"
        f"Fadlan qabo."
    )

    # ==================================================
    # PHONE NUMBER
    # ==================================================

    phone_number = normalize_phone_number(
        technician.phone
    )

    # ==================================================
    # CREATE SMS DATABASE RECORD
    # ==================================================

    sms = SMSNotification.objects.create(
        ticket=ticket,
        technician=technician,
        phone_number=phone_number,
        message=message,
        status="pending",
    )

    # ==================================================
    # API SETTINGS
    # ==================================================

    api_key = getattr(
        settings,
        "ESMS_API_KEY",
        None
    )

    base_url = getattr(
        settings,
        "ESMS_BASE_URL",
        "https://sms.esmsafrica.io"
    )

    # API key lama helin
    if not api_key:

        sms.status = "failed"

        sms.error_message = (
            "ESMS_API_KEY is not configured."
        )

        sms.save(
            update_fields=[
                "status",
                "error_message",
            ]
        )

        return sms

    # ==================================================
    # eSMS AFRICA API
    # ==================================================

    url = (
        f"{base_url.rstrip('/')}"
        "/api/messages/send"
    )

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "to": phone_number,
        "text": message,
    }

    try:

        response = requests.post(
            url,
            headers=headers,
            json=payload,
            timeout=15,
        )

        # ==================================================
        # SUCCESS
        # ==================================================

        if response.ok:

            try:
                data = response.json()

            except ValueError:
                data = {}

            api_status = data.get(
                "status",
                "sent"
            )

            if api_status in [
                "sent",
                "queued",
                "delivered",
            ]:

                sms.status = "sent"

                sms.sent_at = timezone.now()

                sms.error_message = None

                sms.save(
                    update_fields=[
                        "status",
                        "sent_at",
                        "error_message",
                    ]
                )

            else:

                sms.status = "failed"

                sms.error_message = str(data)

                sms.save(
                    update_fields=[
                        "status",
                        "error_message",
                    ]
                )

        # ==================================================
        # API ERROR
        # ==================================================

        else:

            try:
                error_data = response.json()

            except ValueError:
                error_data = response.text

            sms.status = "failed"

            sms.error_message = (
                f"HTTP {response.status_code}: "
                f"{error_data}"
            )

            sms.save(
                update_fields=[
                    "status",
                    "error_message",
                ]
            )

    # ==================================================
    # CONNECTION ERROR
    # ==================================================

    except requests.RequestException as error:

        sms.status = "failed"

        sms.error_message = str(error)

        sms.save(
            update_fields=[
                "status",
                "error_message",
            ]
        )

    return sms