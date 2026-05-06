import smtplib
import os
import ssl
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime

# ── Logging setup ──────────────────────────────────────────────────────────────
logging.basicConfig(level=logging.INFO, format="[EduFlow Email] %(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# ── SMTP Configuration (environment variables ONLY – never hardcode) ───────────
SMTP_HOST = os.environ.get("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT = int(os.environ.get("SMTP_PORT", 587))
SMTP_USER = os.environ.get("SMTP_USER", "")        # your Gmail address
SMTP_PASS = os.environ.get("SMTP_PASS", "")        # Gmail App Password (16 chars)
FROM_NAME = "EduFlow AI"

_EMAIL_CONFIGURED = bool(SMTP_USER and SMTP_PASS
                         and SMTP_USER != ""
                         and SMTP_PASS != "")


def _send_email(to_email: str, subject: str, html_body: str) -> bool:
    """
    Send an HTML email via Gmail SMTP (TLS on port 587).
    Returns True on success, False on any failure.
    Logs every step so issues are visible in the console.
    """
    if not _EMAIL_CONFIGURED:
        logger.warning(
            "Email not sent – SMTP_USER / SMTP_PASS env vars are not set. "
            "Set them to enable email notifications."
        )
        return False

    try:
        logger.info(f"Preparing email → {to_email} | Subject: {subject}")

        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"]    = f"{FROM_NAME} <{SMTP_USER}>"
        msg["To"]      = to_email
        msg["X-Mailer"] = "EduFlow AI Mailer"

        # Attach both plain-text fallback and HTML
        plain_text = "This email requires an HTML-capable client."
        msg.attach(MIMEText(plain_text, "plain", "utf-8"))
        msg.attach(MIMEText(html_body,  "html",  "utf-8"))

        context = ssl.create_default_context()

        with smtplib.SMTP(SMTP_HOST, SMTP_PORT, timeout=15) as server:
            server.set_debuglevel(0)          # set to 1 for verbose SMTP trace
            server.ehlo()
            server.starttls(context=context)  # upgrade to TLS
            server.ehlo()                     # re-identify after TLS
            server.login(SMTP_USER, SMTP_PASS)
            server.sendmail(SMTP_USER, [to_email], msg.as_string())

        logger.info(f"✅ Email sent successfully → {to_email}")
        return True

    except smtplib.SMTPAuthenticationError:
        logger.error(
            "Authentication failed. Make sure SMTP_PASS is a Gmail App Password "
            "(not your regular Gmail password). "
            "Generate one at: https://myaccount.google.com/apppasswords"
        )
        return False
    except smtplib.SMTPConnectError as e:
        logger.error(f"Connection to {SMTP_HOST}:{SMTP_PORT} failed: {e}")
        return False
    except smtplib.SMTPRecipientsRefused as e:
        logger.error(f"Recipient refused: {e}")
        return False
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error: {e}")
        return False
    except OSError as e:
        logger.error(f"Network/OS error while sending email: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error sending email to {to_email}: {e}")
        return False


# ── Public API ─────────────────────────────────────────────────────────────────

def send_signup_email(to_email: str) -> bool:
    """Send a branded welcome email after successful signup."""
    subject = "🎓 Welcome to EduFlow AI!"
    html_body = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
    <body style="margin:0;padding:0;background:#050A18;font-family:'Segoe UI',Arial,sans-serif;">
      <div style="max-width:600px;margin:40px auto;background:linear-gradient(135deg,#0F2044 0%,#1A0533 100%);
                  border:1px solid rgba(99,102,241,0.3);border-radius:20px;overflow:hidden;">

        <!-- Header -->
        <div style="background:linear-gradient(135deg,rgba(99,102,241,0.25),rgba(168,85,247,0.18));
                    padding:44px 40px 32px;text-align:center;border-bottom:1px solid rgba(99,102,241,0.15);">
          <div style="font-size:3rem;margin-bottom:12px;">🎓</div>
          <h1 style="font-size:1.9rem;font-weight:800;margin:0;color:#818CF8;">
            Welcome to EduFlow AI!
          </h1>
          <p style="color:rgba(148,163,184,0.85);margin-top:10px;font-size:1rem;font-weight:300;">
            Your intelligent admission assistant is ready
          </p>
        </div>

        <!-- Body -->
        <div style="padding:36px 40px;">
          <p style="color:#E2E8F0;font-size:0.97rem;line-height:1.8;margin:0 0 20px;">
            Hi there! 👋<br><br>
            Your account has been successfully created for&nbsp;
            <strong style="color:#818CF8;">{to_email}</strong>.
            You can now log in and start exploring courses, career paths, fees, and more.
          </p>

          <div style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.22);
                      border-radius:14px;padding:22px 24px;margin:24px 0;">
            <p style="color:#A5B4FC;font-weight:600;margin:0 0 12px;font-size:0.95rem;">
              ✦ With EduFlow AI you can:
            </p>
            <table style="width:100%;border-collapse:collapse;">
              <tr><td style="padding:5px 0;color:rgba(148,163,184,0.9);font-size:0.9rem;">🎓&nbsp; Explore 8+ professional courses</td></tr>
              <tr><td style="padding:5px 0;color:rgba(148,163,184,0.9);font-size:0.9rem;">💼&nbsp; Get instant career &amp; salary guidance</td></tr>
              <tr><td style="padding:5px 0;color:rgba(148,163,184,0.9);font-size:0.9rem;">💰&nbsp; Understand fees &amp; scholarship options</td></tr>
              <tr><td style="padding:5px 0;color:rgba(148,163,184,0.9);font-size:0.9rem;">📋&nbsp; Connect with our admissions team</td></tr>
            </table>
          </div>

          <p style="color:rgba(148,163,184,0.45);font-size:0.78rem;margin-top:28px;line-height:1.6;">
            If you did not create this account, you can safely ignore this email.
          </p>
        </div>

        <!-- Footer -->
        <div style="padding:18px 40px;text-align:center;border-top:1px solid rgba(99,102,241,0.12);">
          <p style="color:rgba(148,163,184,0.3);font-size:0.72rem;margin:0;">
            EduFlow AI &nbsp;·&nbsp; Intelligent Admission Assistant &nbsp;·&nbsp; Powered by OpenRouter
          </p>
        </div>
      </div>
    </body>
    </html>
    """
    return _send_email(to_email, subject, html_body)


def send_login_email(to_email: str) -> bool:
    """Send a login-notification email."""
    login_time = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    subject = "🔐 New Login – EduFlow AI"
    html_body = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1"></head>
    <body style="margin:0;padding:0;background:#050A18;font-family:'Segoe UI',Arial,sans-serif;">
      <div style="max-width:600px;margin:40px auto;background:linear-gradient(135deg,#0F2044 0%,#1A0533 100%);
                  border:1px solid rgba(99,102,241,0.3);border-radius:20px;overflow:hidden;">

        <!-- Header -->
        <div style="background:linear-gradient(135deg,rgba(99,102,241,0.25),rgba(168,85,247,0.18));
                    padding:44px 40px 32px;text-align:center;border-bottom:1px solid rgba(99,102,241,0.15);">
          <div style="font-size:3rem;margin-bottom:12px;">🔐</div>
          <h1 style="font-size:1.75rem;font-weight:800;margin:0;color:#818CF8;">
            New Login Detected
          </h1>
          <p style="color:rgba(148,163,184,0.75);margin-top:10px;font-size:0.92rem;font-weight:300;">
            Your EduFlow AI account was accessed
          </p>
        </div>

        <!-- Body -->
        <div style="padding:36px 40px;">
          <p style="color:#E2E8F0;font-size:0.97rem;line-height:1.8;margin:0 0 20px;">
            Hi there! 👋<br><br>
            We noticed a new sign-in to your EduFlow AI account. Here are the details:
          </p>

          <div style="background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.22);
                      border-radius:14px;padding:22px 24px;margin:24px 0;">
            <p style="color:#A5B4FC;font-weight:600;margin:0 0 14px;font-size:0.95rem;">
              📋 Login Details
            </p>
            <table style="width:100%;border-collapse:collapse;">
              <tr>
                <td style="padding:7px 0;color:rgba(148,163,184,0.6);font-size:0.87rem;width:90px;">Account</td>
                <td style="padding:7px 0;color:#E2E8F0;font-size:0.9rem;font-weight:500;">{to_email}</td>
              </tr>
              <tr>
                <td style="padding:7px 0;color:rgba(148,163,184,0.6);font-size:0.87rem;">Time</td>
                <td style="padding:7px 0;color:#E2E8F0;font-size:0.9rem;">{login_time}</td>
              </tr>
            </table>
          </div>

          <div style="background:rgba(239,68,68,0.07);border:1px solid rgba(239,68,68,0.2);
                      border-radius:12px;padding:16px 20px;margin-top:16px;">
            <p style="color:rgba(252,165,165,0.85);font-size:0.85rem;margin:0;line-height:1.6;">
              ⚠️ If this wasn't you, please change your password immediately and secure your account.
            </p>
          </div>

          <p style="color:rgba(148,163,184,0.4);font-size:0.78rem;margin-top:28px;">
            This is an automated security notification from EduFlow AI.
          </p>
        </div>

        <!-- Footer -->
        <div style="padding:18px 40px;text-align:center;border-top:1px solid rgba(99,102,241,0.12);">
          <p style="color:rgba(148,163,184,0.3);font-size:0.72rem;margin:0;">
            EduFlow AI &nbsp;·&nbsp; Intelligent Admission Assistant &nbsp;·&nbsp; Powered by OpenRouter
          </p>
        </div>
      </div>
    </body>
    </html>
    """
    return _send_email(to_email, subject, html_body)
