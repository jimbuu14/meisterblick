import email
import imaplib
import base64
import os
import boto3 # from minio import Minio, alternative zu boto3
import json
import msal
from dotenv import load_dotenv

load_dotenv()

IMAP_SERVER = "imap.gmail.com"
EMAIL_ADDRESS = "cem.kuel1407@gmail.com"
IMAP_PORT = 993

access_key = os.getenv('S3_ACCESS_KEY')
secret_key = os.getenv('S3_SECRET_KEY')
access_token = os.getenv('ACCESS_TOKEN')

s3 = boto3.client(
    "s3",
    endpoint_url="http://localhost:9000",  
    aws_access_key_id= access_key,
    aws_secret_access_key= secret_key,
    region_name="us-east-1"
)

auth_string = f'user={EMAIL_ADDRESS}\x01auth=Bearer {access_token}\x01\x01'
auth_encoded = base64.b64encode(auth_string.encode()).decode()


def create_bucket():
    bucket_exists = False

    sample_string_bytes = EMAIL_ADDRESS.encode("ascii")
    base64_bytes = base64.b64encode(sample_string_bytes)
    base64_string = base64_bytes.decode("utf-8")
    bucket_string = base64_string.replace('=', '')
    bucket_lower = bucket_string.lower()
    bucket_name = f'mails-{bucket_lower}'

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
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.authenticate('XOAUTH2', lambda x: auth_string)
    mail.select('inbox')

    result, data = mail.uid('search', None, 'ALL')
    mail_ids = data[0].split()
    latest_email_id = mail_ids[-1]

    status, msg_data = mail.uid('fetch', latest_email_id, '(RFC822)')

    raw_email = msg_data[0][1]
    msg = email.message_from_bytes(raw_email)
    
    print(msg['from'])
    content = msg['subject']

    mail.logout()

    return content


def save_as_txt(content):
    file_name = "string_data.txt"
    file_path = os.path.join('embeddings', file_name)

    with open(file_path, 'w', encoding='utf-8') as file:
        file.write(content)
    return file_name


def upload_content_to_s3(bucket, file_name, content):
    s3.put_object(
        Bucket=bucket,
        Key=file_name,
        Body=json.dumps(content, ensure_ascii=False, indent=2).encode("utf-8"),
        ContentType="application/json"
    )


if __name__ == "__main__":
    content = read_emails()
    file_name = save_as_txt(content)
    bucket_name = create_bucket()
    upload_content_to_s3(bucket_name, file_name, content)

    
