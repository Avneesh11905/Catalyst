import resend , asyncio 
from src.config import resend_settings
resend.api_key = resend_settings.api_key

def send_emails(name:str, username:str, email:str , otp:str , time:int):
    html = f"""
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
    <meta http-equiv="Content-Type" content="text/html; charset=UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Email Verification</title>
</head>
<body style="margin: 0 !important; padding: 0 !important; background-color: #f5f5f5; font-family: Arial, sans-serif; -webkit-text-size-adjust: none; -ms-text-size-adjust: none;">
    <table border="0" cellpadding="0" cellspacing="0" width="100%" bgcolor="#f5f5f5">
        <tr>
            <td align="center" style="padding: 20px;">
                <table border="0" cellpadding="0" cellspacing="0" width="600" style="max-width: 600px; width: 100%; background-color: #ffffff; border-radius: 8px; box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);">
                    <tr>
                        <td align="center" style="padding: 40px;">
                            <h1 style="color: #333333; font-size: 26px; text-align: center; margin-bottom: 20px;">Email Verification</h1>
                            <p style="color: #555555; font-size: 16px; line-height: 1.5; text-align: center; margin: 1em 0;">Hi {name},</p>
                            <p style="color: #555555; font-size: 16px; line-height: 1.5; text-align: center; margin: 1em 0;">Thank you for registering with username <strong>{username}</strong>! To complete your registration, please verify your email address by using the OTP below.</p>
                            <table border="0" cellpadding="0" cellspacing="0" width="100%">
                                <tr>
                                    <td align="center" style="padding: 30px 0;">
                                        <div style="text-align: center;">
                                            <span style="display: inline-block; min-width: 4em; padding: 0.5em 1em; font-size: 24px; font-weight: bold; color: #333333; background-color: #f1f1f1; border-radius: 8px; margin: 0 8px; letter-spacing: 2px; text-align: center; line-height: 1.2; border: 1px solid #e1e1e1;">{otp}</span>
                                        </div>
                                    </td>
                                </tr>
                            </table>
                            <p style="color: #555555; font-size: 16px; line-height: 1.5; text-align: center; margin: 1em 0;">This OTP is valid for {int(time)} seconds. Please enter it to complete your verification process.</p>
                            <p style="color: #555555; font-size: 16px; line-height: 1.5; text-align: center; margin: 1em 0;">If you did not request this, you can safely ignore this email.</p>
                        </td>
                    </tr>
                    <tr>
                        <td align="center" style="padding: 30px; font-size: 14px; color: #999999;">
                            <p style="font-size: 14px; color: #999999; text-align: center; margin-top: 30px; margin-bottom: 0;">
                                <a href="https://catalyst.aymahajan.in" style="color: #333333; text-decoration: none;">catalyst.aymahajan.in</a>
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
"""
    params:resend.Emails.SendParams={
        'from': 'Catalyst <noreply@aymahajan.in>',
        'to' : [email],
        'subject': 'Verify your email',
        'html': html,
    }
    email: resend.Emails = resend.Emails.send(params)
    return email

async def send_emails_async(name:str, email:str , username:str, otp:str , time:int):
    return await asyncio.to_thread(send_emails , name ,username , email , otp , time)
