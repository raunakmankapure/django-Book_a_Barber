# appointments/management/commands/test_sms.py

from django.core.management.base import BaseCommand
from appointments.services import sms_service

class Command(BaseCommand):
    help = 'Send a test SMS using AWS SNS'

    def handle(self, *args, **kwargs):
        phone = input("Enter phone number (e.g. 8010535634 or +918010535634): ")
        message = "🧪 Test SMS from Classic Cuts via AWS SNS using Django"

        success, result = sms_service.send_sms(phone, message)

        if success:
            self.stdout.write(self.style.SUCCESS(f"✅ SMS sent! MessageId: {result}"))
        else:
            self.stdout.write(self.style.ERROR(f"❌ Failed to send SMS: {result}"))
