#!/usr/bin/env python3
"""
Test SMTP credentials without sending mail.
Usage: run in the project venv:
    python scripts/test_email.py

The script reads CHALLAN_EMAIL_USER/CHALLAN_EMAIL_PASS env vars first,
then falls back to email_config.json with keys 'user' and 'password'.
Optional SMTP fields in env or config:
  CHALLAN_SMTP_HOST (default smtp.gmail.com)
  CHALLAN_SMTP_PORT (default 587)
  CHALLAN_SMTP_TLS  (true/false)

It attempts an SMTP login to the configured host/port (STARTTLS if enabled)
and prints a full traceback if login fails.
"""
import os
import json
import traceback

project_dir = os.path.dirname(os.path.dirname(__file__))

# read env
email_user = os.environ.get('CHALLAN_EMAIL_USER')
email_pass = os.environ.get('CHALLAN_EMAIL_PASS')

# optional SMTP config
smtp_host = os.environ.get('CHALLAN_SMTP_HOST')
smtp_port = os.environ.get('CHALLAN_SMTP_PORT')
smtp_tls = os.environ.get('CHALLAN_SMTP_TLS')

# fallback: local file
cfg_path = os.path.join(project_dir, 'email_config.json')
if os.path.exists(cfg_path):
    try:
        with open(cfg_path, 'r') as f:
            cfg = json.load(f)
            email_user = email_user or cfg.get('user')
            email_pass = email_pass or cfg.get('password')
            smtp_host = smtp_host or cfg.get('host')
            smtp_port = smtp_port or cfg.get('port')
            smtp_tls = smtp_tls or cfg.get('use_tls')
    except Exception as e:
        print('Failed to read email_config.json:', e)

print('Detected credentials:')
print('  user: ', email_user if email_user else '(none)')
print('  pass: ', 'present' if email_pass else '(none)')
print('  smtp host:', smtp_host if smtp_host else '(none)')
print('  smtp port:', smtp_port if smtp_port else '(none)')
print('  smtp tls :', smtp_tls if smtp_tls else '(none)')

if not email_user or not email_pass:
    print('\nNo credentials available. Set CHALLAN_EMAIL_USER and CHALLAN_EMAIL_PASS, or create email_config.json with keys "user" and "password".')
    raise SystemExit(1)

host = smtp_host or 'smtp.gmail.com'
port = int(smtp_port) if smtp_port else 587
use_tls = True
if isinstance(smtp_tls, str):
    use_tls = smtp_tls.lower() in ('1', 'true', 'yes')
elif isinstance(smtp_tls, bool):
    use_tls = smtp_tls

print('\nAttempting SMTP login to {}:{} (TLS={}) ...'.format(host, port, use_tls))
try:
    import smtplib
    server = smtplib.SMTP(host, port, timeout=15)
    server.ehlo()
    if use_tls:
        server.starttls()
        server.ehlo()
    server.login(email_user, email_pass)
    server.quit()
    print('SMTP login succeeded — credentials appear valid.')
except Exception as e:
    print('SMTP login failed:')
    traceback.print_exc()
    msg = str(e)
    if '535' in msg or 'Username and Password not accepted' in msg or 'BadCredentials' in msg:
        print('\nHint: Gmail often blocks plain username/password logins. Create an App Password (requires 2-Step Verification) and use it as CHALLAN_EMAIL_PASS.')
        print('See: https://support.google.com/accounts/answer/185833')
    else:
        print('\nIf you are using a Google Workspace account, your admin may have disabled less-secure app access or App Passwords.')
    raise SystemExit(2)
