# from googleapiclient.discovery import build
# from google.oauth2.credentials import Credentials 
# import os
# import boto3 # from minio import Minio, alternative zu boto3
# import json
# from dotenv import load_dotenv

# bucket = os.getenv('S3_BUCKET')
# access_key = os.getenv('S3_ACCESS_KEY')
# secret_key = os.getenv('S3_SECRET_KEY')


# s3 = boto3.client(
#     "s3",
#     endpoint_url="http://localhost:9000",  
#     aws_access_key_id= access_key,
#     aws_secret_access_key= secret_key,
#     region_name="us-east-1"
# )


# def read_emails():
#     creds = Credentials(token=ACCESS_TOKEN)
#     service = build('gmail', 'v1', credentials=creds)
#     results = service.users().messages().list(userId='me', labelIds=['INBOX'], q="is:unread").execute()
#     messages = results.get('messages',[])

#     for message in messages:
#         msg = service.users().messages().get(userId='me', id=message['id']).execute()
#         content = msg['snippet']
#         print(msg['snippet'])
#         print(msg['payload']['headers'][0]['value'])
#         email = (msg['payload']['headers'][0]['value'])
#         break
#     return content, email


# def save_as_txt(content):
#     file_name = "string_data.txt"
#     file_path = os.path.join('embeddings', file_name)

#     with open(file_path, 'w', encoding='utf-8') as file:
#         file.write(content)
#     return file_name


# def upload_content_to_s3(bucket, file_name, content):
#     s3.put_object(
#         Bucket=bucket,
#         Key=file_name,
#         Body=json.dumps(content, ensure_ascii=False, indent=2).encode("utf-8"),
#         ContentType="application/json"
#     )


# if __name__ == "__main__":
#     content, email = read_emails()
#     file_name = save_as_txt(content)
#     upload_content_to_s3('emails', file_name, content)


import imaplib
import base64
import os
import boto3 # from minio import Minio, alternative zu boto3
import json
from dotenv import load_dotenv

IMAP_SERVER = "imap.gmail.com"
EMAIL_ADDRESS = "cem.kuel1407@gmail.com"
IMAP_PORT = 993

bucket = os.getenv('S3_BUCKET')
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


def read_emails():
    mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
    mail.authenticate('XOAUTH2', lambda x: auth_string)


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


# if __name__ == "__main__":
    
