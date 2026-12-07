import os
import smtplib
import ssl
from email.message import EmailMessage
from email.utils import parseaddr

from flask import Blueprint, current_app, render_template, request


contact_routes = Blueprint('contact_routes', __name__)

REQUIRED_FIELDS = ('name', 'email', 'subject', 'message')
FIELD_LIMITS = {
    'name': 120,
    'email': 254,
    'phone': 11,
    'subject': 200,
    'message': 10000,
}


def _contact_error(form_data, message, status):
    return render_template(
        'contact.html',
        form_data=form_data,
        status='error',
        message=message,
    ), status


@contact_routes.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'GET':
        return render_template('contact.html')

    form_data = {
        field: request.form.get(field, '').strip()
        for field in (*REQUIRED_FIELDS, 'phone')
    }

    if any(not form_data[field] for field in REQUIRED_FIELDS):
        return _contact_error(
            form_data,
            'Please complete all required fields.',
            400,
        )

    if any(len(form_data[field]) > limit for field, limit in FIELD_LIMITS.items()):
        return _contact_error(
            form_data,
            'One or more fields are too long. Please shorten your message and try again.',
            400,
        )

    email_address = parseaddr(form_data['email'])[1]
    if (
        email_address != form_data['email']
        or '@' not in email_address
        or any(
            '\r' in form_data[field] or '\n' in form_data[field]
            for field in ('name', 'email', 'subject', 'phone')
        )
    ):
        return _contact_error(
            form_data,
            'Please enter a valid email address and remove line breaks from the contact fields.',
            400,
        )

    smtp_host = os.environ.get('SMTP_HOST')
    smtp_username = os.environ.get('SMTP_USERNAME')
    smtp_password = os.environ.get('SMTP_PASSWORD')
    sender_email = os.environ.get('MAIL_FROM') or smtp_username
    if not all((smtp_host, smtp_username, smtp_password, sender_email)):
        current_app.logger.error('Contact email settings are incomplete.')
        return _contact_error(
            form_data,
            'Email delivery is not configured. Set SMTP_HOST, SMTP_USERNAME, '
            'SMTP_PASSWORD, and MAIL_FROM in the server environment.',
            503,
        )

    email_message = EmailMessage()
    email_message['Subject'] = form_data['subject']
    email_message['From'] = sender_email
    email_message['To'] = 'jrpogi147@gmail.com'
    email_message['Reply-To'] = form_data['email']
    email_message.set_content(
        f"Name: {form_data['name']}\n"
        f"Email: {form_data['email']}\n"
        f"Phone: {form_data['phone'] or 'Not provided'}\n\n"
        f"{form_data['message']}"
    )

    try:
        smtp_port = int(os.environ.get('SMTP_PORT', '587'))
    except ValueError:
        current_app.logger.error('SMTP_PORT must be a valid port number.')
        return _contact_error(
            form_data,
            'Email delivery is not configured correctly. Please contact the site owner.',
            503,
        )

    if not 1 <= smtp_port <= 65535:
        current_app.logger.error('SMTP_PORT must be between 1 and 65535.')
        return _contact_error(
            form_data,
            'Email delivery is not configured correctly. Please contact the site owner.',
            503,
        )

    use_ssl = os.environ.get('SMTP_USE_SSL', '').lower() in ('1', 'true', 'yes')
    try:
        if use_ssl:
            with smtplib.SMTP_SSL(
                smtp_host,
                smtp_port,
                timeout=20,
                context=ssl.create_default_context(),
            ) as smtp:
                smtp.login(smtp_username, smtp_password)
                smtp.send_message(email_message)
        else:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=20) as smtp:
                smtp.ehlo()
                smtp.starttls(context=ssl.create_default_context())
                smtp.ehlo()
                smtp.login(smtp_username, smtp_password)
                smtp.send_message(email_message)
    except (OSError, smtplib.SMTPException):
        current_app.logger.exception('Failed to send contact email.')
        return _contact_error(
            form_data,
            'Sorry, your message could not be sent right now. Please try again later.',
            502,
        )

    return render_template(
        'contact.html',
        status='success',
        message='Your message has been sent. Thanks for getting in touch!',
    )
