import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.conf import settings
from .models import ContactSubmission # Import only if you created the model

@csrf_exempt # Use for simple API endpoints, but proper CSRF handling is better for web forms
def contact_form_submit(request):
    if request.method == 'POST':
        try:
            # Decode the JSON payload
            data = json.loads(request.body)
            
            # Extract data with default empty strings
            name = data.get('name', '')
            email = data.get('email', '')
            phone = data.get('phone', '')
            service = data.get('service', 'General Inquiry')
            message = data.get('message', '')

            # Basic validation
            if not all([name, email, message]):
                return JsonResponse({'message': 'Missing required fields (name, email, message).'}, status=400)

            # 1. Save to Database (if using the ContactSubmission model)
            ContactSubmission.objects.create(
                name=name,
                email=email,
                phone=phone,
                service=service,
                message=message
            )
            
            # 2. Prepare and Send Email (SMTP)
            subject = f"New Quote Request: {service} from {name}"
            email_body = f"""
            A new contact form submission has been received.

            Name: {name}
            Email: {email}
            Phone: {phone if phone else 'N/A'}
            Service Requested: {service}
            
            --- Message ---
            {message}
            """
            
            # Use send_mail for simple emails
            send_mail(
                subject,
                email_body,
                settings.DEFAULT_FROM_EMAIL, # Sender (configured in settings.py)
                [settings.CONTACT_RECEIVER_EMAIL], # Receiver (your business email)
                fail_silently=False,
            )

            return JsonResponse({'message': 'Message sent successfully!'}, status=200)

        except json.JSONDecodeError:
            return JsonResponse({'message': 'Invalid JSON format.'}, status=400)
        except Exception as e:
            print(f"Error: {e}")
            return JsonResponse({'message': f'An error occurred: {str(e)}'}, status=500)

    return JsonResponse({'message': 'Only POST method is allowed.'}, status=404)