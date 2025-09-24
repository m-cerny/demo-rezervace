import smtplib, os
from email.message import EmailMessage
from email.utils import make_msgid, formatdate
from datetime import datetime, timedelta, timezone

DTSTAMP = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')

# nastavení SMTP (můžeš dát do configu / env proměnných)
SMTP_SERVER = "mail.redandblack.cz"
SMTP_PORT = 587
SMTP_USER = os.getenv("SMTP_USER")
SMTP_PASS = os.getenv("SMTP_PASSWORD")


def render_template(template: str, content: dict) -> tuple[str, str]:
    """
    Vygeneruje plain text a HTML zprávu podle vybrané šablony.
    """
    if template == "verification_code":
        code = content.get("code", "000000")

        text = f"""
            Dobrý den,

            váš ověřovací kód je: {code}

            Kód uchovejte pro přístup do klientské zóny.
            Pokud jste o něj nežádali, tento e-mail ignorujte.
            """

        html = f"""
            <!DOCTYPE html>
            <html lang="cs">
            <head>
                <meta charset="utf-8">
                <style>
                body {{
                    font-family: Arial, sans-serif;
                    color: #333;
                    background-color: #f9f9f9;
                    padding: 20px;
                }}
                .container {{
                    max-width: 500px;
                    margin: auto;
                    background: #fff;
                    border-radius: 8px;
                    padding: 20px;
                    box-shadow: 0 2px 6px rgba(0,0,0,0.1);
                    text-align: center;
                }}
                .code {{
                    font-size: 32px;
                    font-weight: bold;
                    color: #2c3e50;
                    margin: 20px 0;
                }}
                </style>
            </head>
            <body>
                <div class="container">
                <h2>Ověřovací kód</h2>
                <p>Váš kód pro přihlášení/ověření je:</p>
                <div class="code">{code}</div>
                <p>Kód uchovejte pro přístup do klientské zóny. <br>
                    Pokud jste o kód nežádali, můžete tento e-mail ignorovat.</p>
                </div>
            </body>
            </html>
            """
        subject = "Váš ověřovací kód"
        return subject, text.strip(), html.strip()
    
    elif template == "welcome":
        name = content.get("name", "uživatel")
        id = content.get("id", "id")
        text = f"""
            Dobrý den {name},

            Vítejte v Blanche Beauty! Vaše žádost čeká na schválení!
            Pro úpravu vaši rezervace navštivte klientskou zónu:
            "http://rezervace.blanche-beauty.cz/client"

            Pro přihlášení použijte vaše ID: {id} a ověřovací kód z předešlého e-mailu. 

            Těšíme se na vás!
            """

        html = f"""
            <!DOCTYPE html>
            <html lang="cs">
            <head>
                <meta charset="utf-8">
                <style>
                body {{ font-family: Arial, sans-serif; background:#f9f9f9; color:#333; }}
                .container {{ max-width:500px; margin:auto; background:#fff; padding:20px; border-radius:8px;
                                box-shadow:0 2px 6px rgba(0,0,0,0.1); text-align:center; }}
                .title {{ font-size:24px; font-weight:bold; color:#2c3e50; margin-bottom:15px; }}
                .message {{ font-size:16px; line-height:1.6; }}
                </style>
            </head>
            <body>
                <div class="container">
                <div class="title">Vítejte v Blanche Beauty, {name}!</div>
                <p class="message">
                    Vítejte v Blanche Beauty! Vaše žádost čeká na schválení!<br />
                    Pro úpravu vaši rezervace navštivte klientskou zónu:
                    <a href="http://rezervace.blanche-beauty.cz/client">http://rezervace.blanche-beauty.cz/client</a> <br>
                    Pro přihlášení použijte vaše ID: {id} a ověřovací kód z předešlého
                    e-mailu. <br>
                    Těšíme se na vás!
                </p>
                </div>
            </body>
            </html>
            """
        subject = "Vítejte v Blanche Beauty!"
        return subject, text.strip(), html.strip()
    
    elif template == "notify_client":
        name = content.get("name", "uživatel")
        date = content.get("date", "datum")
        start = content.get("start", "začátek")
        procedure = content.get("procedure", "procedura")
        
        text = f"""
            Nová rezervace čeká na schválení čeká na schválení!
            Pro správu rezervace navštivte:
            "http://rezervace.blanche-beauty.cz/admin"

             Detail rezervace: 
                    Jméno: {name} 
                    Datum: {date}
                    Začátek: {start}
                    Procedura: {procedure}
            
            """
        html = f"""
            <!DOCTYPE html>
            <html lang="cs">
            <head>
                <meta charset="utf-8">
                <style>
                body {{ font-family: Arial, sans-serif; background:#f9f9f9; color:#333; }}
                .container {{ max-width:500px; margin:auto; background:#fff; padding:20px; border-radius:8px;
                                box-shadow:0 2px 6px rgba(0,0,0,0.1); text-align:center; }}
                .title {{ font-size:24px; font-weight:bold; color:#2c3e50; margin-bottom:15px; }}
                .message {{ font-size:16px; line-height:1.6; }}
                </style>
            </head>
            <body>
                <div class="container">
                <div class="title">Nová rezervace!</div>
                <p class="message">
                    Nová rezervace čeká na schválení čeká na schválení!<br />
                    Pro správu rezervace navštivte:
                    <a href="http://rezervace.blanche-beauty.cz/admin">http://rezervace.blanche-beauty.cz/admin</a> 
                </p>
                <p class="message">
                    Detail rezervace: <br>
                    Jméno: {name} <br>
                    Datum: {date} <br>
                    Začátek: {start} <br>
                    Procedura: {procedure}
                </p>
                </div>
            </body>
            </html>
            """
        subject = "Nová rezervace v Blanche Beauty!"
        return subject, text.strip(), html.strip()
    
    elif template == "reservation_status":
        name = content.get("name", "uživateli")
        date = content.get("date", "neznámé datum")
        time = content.get("start", "neznámý čas")
        procedure = content.get("procedure", "procedura")
        id = content.get("id", "id")
        status = content.get("status", "nezjištěno")  # "schválena" nebo "zrušena"

        text = f"""
            Dobrý den {name},

            Vaše rezervace byla {status}.

            📅 Datum: {date}
            ⏰ Čas: {time}
            💆 Procedura: {procedure}

            Děkujeme, že využíváte naše služby.
            """

        html = f"""
            <!DOCTYPE html>
            <html lang="cs">
            <head>
                <meta charset="utf-8">
                <style>
                body {{ font-family: Arial, sans-serif; background:#f9f9f9; color:#333; }}
                .container {{ max-width:500px; margin:auto; background:#fff; padding:20px; border-radius:8px;
                                box-shadow:0 2px 6px rgba(0,0,0,0.1); }}
                .title {{ font-size:22px; font-weight:bold; color:#2c3e50; margin-bottom:15px; }}
                .info {{ font-size:16px; line-height:1.6; }}
                .status-ok {{ color:green; font-weight:bold; }}
                .status-cancel {{ color:red; font-weight:bold; }}
                </style>
            </head>
            <body>
                <div class="container">
                <div class="title">Stav Vaší rezervace je: {status}</div>
                <p class="info">
                    <strong>Jméno:</strong> {name}<br/>
                    <strong>Datum:</strong> {date}<br/>
                    <strong>ID:</strong> {id}<br/>
                    <strong>Čas:</strong> {time}<br/>
                    <strong>Procedura:</strong> {procedure}<br/>
                    <strong>Stav:</strong> 
                    <span class="{'status-ok' if status == 'schváleno' else 'status-cancel'}">
                    {status.capitalize()}
                    </span>
                </p>
                <p class="info">Děkujeme, že využíváte naše služby.</p>
                </div>
            </body>
            </html>
            """
        subject = f"Stav Vaší rezervace je: {status}"
        return subject, text.strip(), html.strip()
    
    elif template == "notify_admin":
        name = content.get("name", "uživatel")
        date = content.get("date", "neznámé datum")
        time = content.get("start", "neznámý čas")
        procedure = content.get("procedure", "procedura")
        id = content.get("id", "id")
        status = content.get("status", "nezjištěno")  # "schválena" nebo "zrušena"

        text = f"""
            Dobrý den,

            Rezervace od: {name} stav: {status}.

            📅 Datum: {date}
            ⏰ Čas: {time}
            💆 Procedura: {procedure}

            Děkujeme, že využíváte naše služby.
            """

        html = f"""
            <!DOCTYPE html>
            <html lang="cs">
            <head>
                <meta charset="utf-8">
                <style>
                body {{ font-family: Arial, sans-serif; background:#f9f9f9; color:#333; }}
                .container {{ max-width:500px; margin:auto; background:#fff; padding:20px; border-radius:8px;
                                box-shadow:0 2px 6px rgba(0,0,0,0.1); }}
                .title {{ font-size:22px; font-weight:bold; color:#2c3e50; margin-bottom:15px; }}
                .info {{ font-size:16px; line-height:1.6; }}
                .status-ok {{ color:green; font-weight:bold; }}
                .status-cancel {{ color:red; font-weight:bold; }}
                </style>
            </head>
            <body>
                <div class="container">
                <div class="title">Rezervace  od: {name} stav: {status}</div>
                <p class="info">
                    <strong>Jméno:</strong> {name}<br/>
                    <strong>Datum:</strong> {date}<br/>
                    <strong>ID:</strong> {id}<br/>
                    <strong>Čas:</strong> {time}<br/>
                    <strong>Procedura:</strong> {procedure}<br/>
                    <strong>Stav:</strong> 
                    <span class="{'status-ok' if status == 'schváleno' else 'status-cancel'}">
                    {status.capitalize()}
                    </span>
                </p>
                <p class="info">Děkujeme, že využíváte naše služby.</p>
                </div>
            </body>
            </html>
            """
        subject = f"Stav rezervace od: {name} je: {status}"
        return subject, text.strip(), html.strip()

    else:
        raise ValueError(f"Neznámá šablona: {template}")



def generate_ics(content: dict) -> str:
    """
    Vytvoří iCalendar (.ics) obsah pro událost.
    """
    name = content.get("name", "Uživatel")
    date_str = content.get("date", "2025/01/01")
    time_str = content.get("time", "12:00")
    procedure = content.get("procedure", "Procedura")
    status = content.get("status", "schválena")

    start_dt = datetime.strptime(f"{date_str} {time_str}", "%Y/%m/%d %H:%M")
    end_dt = start_dt + timedelta(hours=1)

    ics_content = f"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//Blanche Beauty//EN
BEGIN:VEVENT
UID:{start_dt.timestamp()}@blanche-beauty.cz
DTSTAMP:{datetime.utcnow().strftime('%Y%m%dT%H%M%SZ')}
DTSTART:{start_dt.strftime('%Y%m%dT%H%M%S')}
DTEND:{end_dt.strftime('%Y%m%dT%H%M%S')}
SUMMARY:Rezervace - {procedure} ({status})
DESCRIPTION:Rezervace pro {name}\\nProcedura: {procedure}\\nStav: {status}
STATUS:{"CONFIRMED" if status == "schválena" else "CANCELLED"}
END:VEVENT
END:VCALENDAR
"""
    return ics_content

def send_email(to_address: list, template: str, content: dict) -> None:
    """
    Odešle e-mail podle zvolené šablony.  
    Pokud je template 'reservation_status', přidá ICS přílohu.
    """
    # --- render šablony ---
    subject, text_body, html_body = render_template(template, content)

    msg = EmailMessage()
    msg["From"] = SMTP_USER
    msg["To"] = to_address
    msg["Subject"] = subject
    msg["Date"] = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain="blanche-beauty.cz")

    msg.set_content(text_body)
    msg.add_alternative(html_body, subtype="html")

    # --- ICS příloha pokud je reservation_status ---
    if template == "reservation_status" or template == "notify_admin":
        ics_content = generate_ics(content)
        msg.add_attachment(
            ics_content,
            subtype="calendar",
            filename="rezervace.ics"
        )

    try:
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_USER, SMTP_PASS)
            server.send_message(msg)
        print("Email úspěšně odeslán ✅")
    except Exception as e:
        print("Chyba při odesílání emailu:", e)

# send_email(to_address="kosmetika@blanchebauty.cz", template="notify", content={"name": "michal",
#                                                                                      "id": "555",
#                                                                                      "date": "2025/08/31",
#                                                                                      "start": "15:30",
#                                                                                      "procedure": "Liceni 1",
#                                                                                      "status": "schváleno"})