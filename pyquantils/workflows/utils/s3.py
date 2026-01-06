import boto3
from pathlib import Path
from typing import Optional


class S3Client:
    def __init__(
        self,
        bucket: str,
        region: Optional[str] = None,
    ):
        self.bucket = bucket
        self.s3 = boto3.client("s3", region_name=region)

    def upload_file(
        self,
        local_path: str | Path,
        s3_key: str,
        *,
        overwrite: bool = True,
    ) -> None:
        local_path = Path(local_path)

        if not local_path.exists():
            raise FileNotFoundError(local_path)

        if not overwrite and self.exists(s3_key):
            raise FileExistsError(f"s3://{self.bucket}/{s3_key}")

        self.s3.upload_file(
            Filename=str(local_path),
            Bucket=self.bucket,
            Key=s3_key,
        )

    def download_file(
        self,
        s3_key: str,
        local_path: str | Path,
        *,
        overwrite: bool = True,
    ) -> None:
        local_path = Path(local_path)

        if local_path.exists() and not overwrite:
            raise FileExistsError(local_path)

        local_path.parent.mkdir(parents=True, exist_ok=True)

        self.s3.download_file(
            Bucket=self.bucket,
            Key=s3_key,
            Filename=str(local_path),
        )

    def exists(self, s3_key: str) -> bool:
        try:
            self.s3.head_object(Bucket=self.bucket, Key=s3_key)
            return True
        except self.s3.exceptions.ClientError as e:
            if e.response["Error"]["Code"] == "404":
                return False
            raise
