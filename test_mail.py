import mail_service

print("Testing your Gmail connection...")
# We will try to send a test mail to yourself
success = mail_service.send_real_email(
    "divyanand1105@gmail.com", 
    "TEST MAIL", 
    "If you see this, your Gmail App Password is working!"
)

if success:
    print("SUCCESS! Check your inbox.")
else:
    print("FAILED. Please check your App Password or Internet.")
