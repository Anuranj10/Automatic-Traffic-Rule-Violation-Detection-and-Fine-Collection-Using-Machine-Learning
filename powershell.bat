python - <<'PY'
import smtplib, os
user = "anuranjsmanoj61@gmail.com"
pwd  = "kannan1234smanoj"
try:
    s = smtplib.SMTP('smtp.gmail.com', 587, timeout=10)
    s.ehlo()
    s.starttls()
    s.login(user, pwd)
    s.quit()
    print("SMTP login succeeded")
except Exception as e:
    print("SMTP login failed:", e)
PY