import boto3
from django.conf import settings
from botocore.exceptions import ClientError
import logging

logger = logging.getLogger(__name__)


class SMSService:
    def __init__(self):
        self.sns_client = boto3.client(
            'sns',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )

    def send_sms(self, phone_number, message):
        """
        Send SMS using AWS SNS
        """
        try:
            # Format phone number to international format if needed
            if not phone_number.startswith('+'):
                phone_number = '+91' + phone_number.replace('-', '').replace(' ', '').replace('(', '').replace(')', '')

            response = self.sns_client.publish(
                PhoneNumber=phone_number,
                Message=message,
                MessageAttributes={
                    'AWS.SNS.SMS.SMSType': {
                        'DataType': 'String',
                        'StringValue': 'Transactional'
                    }
                }
            )

            logger.info(f"SMS sent successfully to {phone_number}. MessageId: {response['MessageId']}")
            return True, response['MessageId']

        except ClientError as e:
            logger.error(f"Failed to send SMS to {phone_number}: {e}")
            return False, str(e)
        except Exception as e:
            logger.error(f"Unexpected error sending SMS to {phone_number}: {e}")
            return False, str(e)

    def send_appointment_booking_sms(self, appointment):
        """
        Send SMS notification for new appointment booking
        """
        message = f"""
🎉 Appointment Booked - Classic Cuts

Hi {appointment.customer_name}!

Your appointment has been successfully booked:

📅 Date: {appointment.appointment_date.strftime('%B %d, %Y')}
⏰ Time: {appointment.appointment_time.strftime('%I:%M %p')}
💇 Barber: {appointment.barber.name}
✂️ Service: {appointment.service.name}
💰 Price: ₹{appointment.service.price}

Status: Pending Confirmation

We'll send you another message once your barber confirms the appointment.

Classic Cuts Barbershop
        """.strip()

        return self.send_sms(appointment.customer_phone, message)

    def send_appointment_confirmation_sms(self, appointment):
        """
        Send SMS notification when appointment is confirmed
        """
        message = f"""
✅ Appointment Confirmed - Classic Cuts

Hi {appointment.customer_name}!

Great news! Your appointment has been CONFIRMED:

📅 Date: {appointment.appointment_date.strftime('%B %d, %Y')}
⏰ Time: {appointment.appointment_time.strftime('%I:%M %p')}
💇 Barber: {appointment.barber.name}
✂️ Service: {appointment.service.name}

Please arrive 10 minutes early. Looking forward to seeing you!

Classic Cuts Barbershop
        """.strip()

        return self.send_sms(appointment.customer_phone, message)

    def send_appointment_cancellation_sms(self, appointment):
        """
        Send SMS notification when appointment is cancelled
        """
        message = f"""
❌ Appointment Cancelled - Classic Cuts

Hi {appointment.customer_name},

We regret to inform you that your appointment has been cancelled:

📅 Date: {appointment.appointment_date.strftime('%B %d, %Y')}
⏰ Time: {appointment.appointment_time.strftime('%I:%M %p')}
💇 Barber: {appointment.barber.name}

Please contact us to reschedule or book a new appointment.

We apologize for any inconvenience.

Classic Cuts Barbershop
        """.strip()

        return self.send_sms(appointment.customer_phone, message)

    def send_appointment_completion_sms(self, appointment):
        """
        Send SMS notification when appointment is completed
        """
        message = f"""
🎊 Thank You - Classic Cuts

Hi {appointment.customer_name}!

Thank you for visiting Classic Cuts today!

Service: {appointment.service.name}
Barber: {appointment.barber.name}

We hope you love your new look! Please consider leaving us a review.

We look forward to seeing you again soon!

Classic Cuts Barbershop
        """.strip()

        return self.send_sms(appointment.customer_phone, message)


# Create a singleton instance
sms_service = SMSService()