import logging
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.utils.html import strip_tags

logger = logging.getLogger(__name__)

def send_otp_email(recipient_email, otp_code, purpose='registration', user_name=None):
    """
    Sends an aesthetically designed HTML email with a 6-digit OTP code to the recipient.
    Supports 'registration' and 'password_reset'.
    """
    display_name = user_name or "Farmer / Agronomist"
    
    if purpose == 'registration':
        subject = f"AgriMist - Verify Your Account (OTP: {otp_code})"
        title_text = "Account Registration Verification"
        lead_text = "Welcome to AgriMist! Please enter the 6-digit verification code below to activate your smart farming account."
        action_note = "If you did not request this registration, please safely ignore this email."
    elif purpose == 'password_reset':
        subject = f"AgriMist - Password Reset Code (OTP: {otp_code})"
        title_text = "Password Reset Request"
        lead_text = "We received a request to reset your AgriMist account password. Use the 6-digit verification code below to set a new password."
        action_note = "If you did not request a password reset, your account is still secure. You can safely ignore this message."
    else:
        subject = f"AgriMist - Verification Code (OTP: {otp_code})"
        title_text = "Account Verification"
        lead_text = "Please enter the 6-digit verification code below to proceed."
        action_note = "Do not share this code with anyone."

    # Responsive, premium HTML email template
    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
      <meta charset="UTF-8">
      <meta name="viewport" content="width=device-width, initial-scale=1.0">
      <title>{subject}</title>
      <style>
        body {{
          margin: 0;
          padding: 0;
          background-color: #f3f7f4;
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
          color: #263238;
        }}
        .email-container {{
          max-width: 580px;
          margin: 30px auto;
          background: #ffffff;
          border-radius: 16px;
          overflow: hidden;
          box-shadow: 0 8px 30px rgba(0, 0, 0, 0.06);
          border: 1px solid #e2ebe4;
        }}
        .email-header {{
          background: linear-gradient(135deg, #1B4332 0%, #2D6A4F 60%, #40916C 100%);
          padding: 32px 30px;
          text-align: center;
          color: #ffffff;
        }}
        .brand-pill {{
          display: inline-block;
          background: rgba(255, 255, 255, 0.15);
          backdrop-filter: blur(8px);
          padding: 6px 16px;
          border-radius: 50px;
          font-size: 13px;
          font-weight: 600;
          letter-spacing: 0.5px;
          color: #D8F3DC;
          margin-bottom: 12px;
          border: 1px solid rgba(255, 255, 255, 0.2);
        }}
        .brand-title {{
          margin: 0;
          font-size: 26px;
          font-weight: 800;
          letter-spacing: -0.5px;
          color: #ffffff;
        }}
        .brand-tagline {{
          margin: 4px 0 0;
          font-size: 13px;
          color: #b7e4c7;
        }}
        .email-body {{
          padding: 36px 32px;
        }}
        .greeting {{
          font-size: 18px;
          font-weight: 700;
          color: #1B4332;
          margin-bottom: 12px;
        }}
        .intro-text {{
          font-size: 14.5px;
          line-height: 1.6;
          color: #4b5563;
          margin-bottom: 28px;
        }}
        .otp-box-wrapper {{
          background: #f0fdf4;
          border: 2px dashed #40916c;
          border-radius: 12px;
          padding: 24px 16px;
          text-align: center;
          margin: 24px 0;
        }}
        .otp-label {{
          font-size: 12px;
          font-weight: 700;
          letter-spacing: 1.5px;
          text-transform: uppercase;
          color: #2d6a4f;
          margin-bottom: 8px;
        }}
        .otp-digits {{
          font-family: 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, Courier, monospace;
          font-size: 38px;
          font-weight: 800;
          letter-spacing: 10px;
          color: #1B4332;
          margin: 0;
          padding-left: 10px; /* offset letter-spacing on last char */
        }}
        .expiry-note {{
          font-size: 12.5px;
          color: #718096;
          margin-top: 10px;
        }}
        .security-banner {{
          background: #fffbeb;
          border-left: 4px solid #f59e0b;
          padding: 12px 16px;
          border-radius: 6px;
          font-size: 12.5px;
          color: #92400e;
          line-height: 1.5;
          margin-top: 24px;
        }}
        .action-note {{
          font-size: 13px;
          color: #6b7280;
          margin-top: 24px;
          line-height: 1.5;
        }}
        .email-footer {{
          background: #f9fafb;
          padding: 20px 32px;
          border-top: 1px solid #e5e7eb;
          text-align: center;
          font-size: 12px;
          color: #9ca3af;
          line-height: 1.6;
        }}
      </style>
    </head>
    <body>
      <div class="email-container">
        <!-- Header -->
        <div class="email-header">
          <div class="brand-pill">🌱 Smart Agriculture & AI Advisory</div>
          <h1 class="brand-title">AgriMist AI</h1>
          <p class="brand-tagline">AI Agronomist & Agricultural Advisory Platform</p>
        </div>

        <!-- Body -->
        <div class="email-body">
          <div class="greeting">Hello {display_name},</div>
          <p class="intro-text">{lead_text}</p>

          <!-- OTP Box -->
          <div class="otp-box-wrapper">
            <div class="otp-label">Your One-Time Password (OTP)</div>
            <div class="otp-digits">{otp_code}</div>
            <div class="expiry-note">⏱️ This code expires in <strong>10 minutes</strong>.</div>
          </div>

          <!-- Security Callout -->
          <div class="security-banner">
            <strong>Security Reminder:</strong> Never share this verification code with anyone. AgriMist support staff will never ask for your password or OTP.
          </div>

          <p class="action-note">{action_note}</p>
        </div>

        <!-- Footer -->
        <div class="email-footer">
          <p style="margin: 0 0 6px 0;"><strong>AgriMist AI Advisory Network</strong></p>
          <p style="margin: 0 0 8px 0;">Empowering Farmers with ICAR Guidelines, AI Diagnostics & Expert Scientists</p>
          <p style="margin: 0; font-size: 11px;">Sent from {settings.DEFAULT_FROM_EMAIL}. Please do not reply directly to this automated email.</p>
        </div>
      </div>
    </body>
    </html>
    """

    # Plain text fallback
    text_content = f"""
======================================================
AGRIMIST AI - {title_text.upper()}
======================================================

Hello {display_name},

{lead_text}

YOUR 6-DIGIT VERIFICATION CODE:
>>  {otp_code}  <<

This code is valid for 10 minutes.
Security Notice: Do not share this OTP with anyone.

{action_note}

--
AgriMist AI Advisory Platform
{settings.DEFAULT_FROM_EMAIL}
    """

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=text_content.strip(),
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email]
        )
        msg.attach_alternative(html_content, "text/html")
        msg.send(fail_silently=False)
        logger.info(f"Successfully sent OTP email to {recipient_email} for purpose: {purpose}")
        return True, "Email sent successfully"
    except Exception as e:
        logger.error(f"Failed to send OTP email to {recipient_email}: {str(e)}")
        return False, str(e)
