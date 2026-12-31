#!/usr/bin/env python3
"""Zoho Mail (China, pro endpoints) SMTP/IMAP helper.

Credentials are read from environment variables only, never stored on disk:
  ZOHO_USER  - full email, e.g. alex.zhou@hnautoparts.com
  ZOHO_PASS  - Zoho app-specific password

Verified server settings from Zoho admin console (Mail Account > IMAP tab):
  IMAP: imappro.zoho.com.cn : 993 SSL
  SMTP: smtppro.zoho.com.cn : 465 SSL
"""
import os
import sys
import smtplib
import imaplib
from email.message import EmailMessage
from email import message_from_bytes

USER = os.environ.get('ZOHO_USER', 'alex.zhou@hnautoparts.com')
PASS = os.environ.get('ZOHO_PASS', '')
IMAP_HOST, IMAP_PORT = 'imappro.zoho.com.cn', 993
SMTP_HOST, SMTP_PORT = 'smtppro.zoho.com.cn', 465


def test_login():
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT) as im:
        im.login(USER, PASS)
        print('IMAP login OK:', USER)
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as sm:
        sm.login(USER, PASS)
        print('SMTP login OK:', USER)


def send(to, subject, body, cc=None):
    msg = EmailMessage()
    msg['From'] = USER
    msg['To'] = to
    if cc:
        msg['Cc'] = cc
    msg['Subject'] = subject
    msg.set_content(body)
    with smtplib.SMTP_SSL(SMTP_HOST, SMTP_PORT) as sm:
        sm.login(USER, PASS)
        sm.send_message(msg)
    print('Sent to', to, '|', subject)


def inbox(limit=10):
    with imaplib.IMAP4_SSL(IMAP_HOST, IMAP_PORT) as im:
        im.login(USER, PASS)
        im.select('INBOX')
        _, data = im.search(None, 'ALL')
        ids = data[0].split()
        print('INBOX total:', len(ids))
        for i in ids[-limit:]:
            _, raw = im.fetch(i, '(RFC822)')
            m = message_from_bytes(raw[0][1])
            print('-', m.get('From'), '|', m.get('Subject'))


if __name__ == '__main__':
    if not PASS:
        sys.exit('ERROR: set ZOHO_PASS env var (app-specific password) first')
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'test'
    if cmd == 'test':
        test_login()
    elif cmd == 'inbox':
        inbox(int(sys.argv[2]) if len(sys.argv) > 2 else 10)
    elif cmd == 'send':
        send(sys.argv[2], sys.argv[3], sys.argv[4])
    else:
        sys.exit('usage: zoho_mail.py [test|inbox [n]|send TO SUBJECT BODY]')
