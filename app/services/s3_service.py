from datetime import datetime
from typing import BinaryIO

from mypy_boto3_s3.client import S3Client


class S3Service:
    def __init__(self, client: S3Client, bucket_name, key_prefix=""):
        self.client = client
        self.bucket_name = bucket_name
        self.key_prefix = key_prefix

    def _add_prefix_to_key(self, key):
        return f"{self.key_prefix}/{key}".strip("/")

    def upload_file(self, file_object: BinaryIO, file_path: str) -> dict:
        try:
            today = datetime.today().strftime("%Y-%m-%d")
            s3_key = self._add_prefix_to_key(f"{today}/{file_path}")
            self.client.upload_fileobj(file_object, self.bucket_name, s3_key)
            return {"status": "Success", "s3_key": s3_key}
        except Exception as error:
            raise RuntimeError(f"Failed to upload file to S3: {error}")

    def delete_file(self, s3_key):
        try:
            self.client.delete_object(Bucket=self.bucket_name, Key=s3_key)
            return "Success"
        except Exception as error:
            raise Exception(
                f"Error deleting file '{s3_key}' from bucket '{self.bucket_name}': {error}"
            )

    def generate_presigned_url(self, s3_key, expiration=86400):
        try:
            return self.client.generate_presigned_url(
                ClientMethod="get_object",
                Params={"Bucket": self.bucket_name, "Key": s3_key},
                ExpiresIn=expiration,
            )
        except Exception as error:
            return f"Error: {error}"
