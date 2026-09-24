# from django.core.mail import send_mail
# from django.template.loader import render_to_string
# from django.conf import settings        

# def send_groocy_email(user_email, subject, template_name, context):
#     # This renders an HTML file as a string for the email body
#     html_message = render_to_string(template_name, context)
    
#     send_mail(
#         subject=subject,
#         message="", # Plain text version (optional)
#         from_email=settings.DEFAULT_FROM_EMAIL,
#         recipient_list=[user_email],
#         html_message=html_message,
#         fail_silently=True,
#     )

import os
import threading
import resend
from django.template.loader import render_to_string
from django.conf import settings

resend.api_key = getattr(settings, 'RESEND_API_KEY', os.environ.get('RESEND_API_KEY'))

def _send_email_worker(recipient_email, subject, template_name, context):
    try:
        html_message = render_to_string(template_name, context)

        params = {
            "from": "Groocy Delivery <onboarding@resend.dev>",  # Default testing sender
            "to": [recipient_email],
            "subject": subject,
            "html": html_message,
        }

        response = resend.Emails.send(params)
        print(f"✅ EMAIL DELIVERED TO {recipient_email} | ID: {response.get('id')}")
    except Exception as e:
        print(f"❌ EMAIL DELIVERY FAILED ({recipient_email}): {e}")

def send_groocy_email(recipient_email, subject, template_name, context=None):
    if not recipient_email:
        print("⚠️ Email skipped: No recipient email provided.")
        return

    if context is None:
        context = {}

    email_thread = threading.Thread(
        target=_send_email_worker,
        args=(recipient_email, subject, template_name, context)
    )
    email_thread.start()