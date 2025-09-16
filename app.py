from flask import Flask, request, jsonify
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

app = Flask(__name__, static_folder='.', static_url_path='')

# Configure your email credentials here
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587
SMTP_USERNAME = "sparksolutionfreelancing@gmail.com"  # Replace with your Gmail address
SMTP_PASSWORD = "oqny rnem dbap yofq "      # Replace with your Gmail App Password

@app.route('/')
def serve_index():
    return app.send_static_file('index.html')

@app.route('/send-email', methods=['POST'])
def send_email():
    import logging
    from email.mime.base import MIMEBase
    from email import encoders

    logging.basicConfig(level=logging.DEBUG)
    app.logger.info("Received send-email request")

    if request.is_json:
        data = request.json
        app.logger.debug(f"Request data: {data}")
        to_email = data.get('to')
        name = data.get('name')
        from_email = data.get('email')
        subject = data.get('subject')
        message = data.get('message')
        files = {}
    else:
        to_email = request.form.get('to')
        name = request.form.get('name')
        from_email = request.form.get('email')
        subject = request.form.get('subject')
        message = request.form.get('message')
        files = request.files

    if not all([to_email, name, from_email, subject, message]):
        app.logger.error("Missing required fields")
        return jsonify({"error": "Missing required fields"}), 400

    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_USERNAME
        msg['To'] = to_email
        msg['Subject'] = subject

        body = f"Name: {name}\nEmail: {from_email}\n\nMessage:\n{message}"
        msg.attach(MIMEText(body, 'plain'))

        # Attach files if any
        file_fields = ['vehicleRC', 'previousInsurance', 'aadharCard', 'pan', 'resume']
        for field in file_fields:
            if field in files and files[field].filename:
                file = files[field]
                part = MIMEBase('application', 'octet-stream')
                part.set_payload(file.read())
                encoders.encode_base64(part)
                part.add_header('Content-Disposition', f'attachment; filename={file.filename}')
                msg.attach(part)

        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_USERNAME, SMTP_PASSWORD)
        server.sendmail(SMTP_USERNAME, to_email, msg.as_string())
        server.quit()

        app.logger.info("Email sent successfully")
        return jsonify({"message": "Email sent successfully"}), 200
    except Exception as e:
        app.logger.error(f"Error sending email: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
