import email
import imaplib
import base64
import os
import boto3
import json
import uuid
import psycopg2
from dotenv import load_dotenv
# import msal

load_dotenv()


def get_db_connection():
    conn = psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD)
    cur = conn.cursor()
    return conn, cur

def close_db_connection(conn, cur):
    cur.close()
    conn.close()

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "postgres")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "EM:IwltdoM,jnoi")
DB_PORT = os.getenv("DB_PORT", 5432)

imap_server = os.getenv('IMAP_SERVER')
imap_port = os.getenv('IMAP_PORT')
email_address = os.getenv('EMAIL_ADDRESS')
access_key = os.getenv('S3_ACCESS_KEY')
secret_key = os.getenv('S3_SECRET_KEY')
access_token = os.getenv('ACCESS_TOKEN')

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",
    aws_access_key_id=access_key,
    aws_secret_access_key=secret_key,
    region_name="us-east-1"
)

auth_string = f'user={email_address}\x01auth=Bearer {access_token}\x01\x01'
auth_encoded = base64.b64encode(auth_string.encode()).decode()


def write_in_db():
    conn, cur = get_db_connection()
    insert = (f"INSERT INTO mails_and_uuid (mails) VALUES {email_address};")
    cur.execute(insert)
    conn.commit()
    close_db_connection(conn, cur)


def create_bucket():
    bucket_exists = False
    bucket_name = str(uuid.uuid4())

    for bucket_info in s3.list_buckets()['Buckets']:
        if bucket_name == bucket_info['Name']:
            bucket_exists = True
            print(f'Ein Bucket mit dem Namen: {bucket_name} existiert bereits.')
            break

    if bucket_exists == False:
        s3.create_bucket(Bucket=bucket_name)
        print(f'Bucket: {bucket_name} wurde erstellt.')

    return bucket_name


def read_emails():
    mail = imaplib.IMAP4_SSL(imap_server, imap_port)
    mail.authenticate('XOAUTH2', lambda x: auth_string)
    mail.select('inbox')

    result, data = mail.uid('search', None, 'ALL')
    mail_ids = data[0].split()
    latest_email_id = mail_ids[-1]

    status, msg_data = mail.uid('fetch', latest_email_id, '(RFC822)')

    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)

    # mail_body = msg.get_payload()
    # print(msg['To'])
    # print(msg['Date'])
    # print(msg['From'])
    # print(mail_body)

    mail.logout()

    return msg


def upload_content_to_s3(bucket, file_name, content):

    email_bytes = content.as_bytes()

    s3.put_object(
        Bucket=bucket,
        Key=file_name,
        Body=email_bytes,
        ContentType="text/plain"
    )


if __name__ == "__main__":
    content = read_emails()
    bucket_name = create_bucket()
    upload_content_to_s3(bucket_name, 'string_data.txt', content)
    write_in_db()