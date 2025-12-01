import time

import boto3
from django.conf import settings

from .singleton import Singleton


@Singleton
class DynamoDB:
    retries = 3
    connection = None

    def get_connection(self):
        if self.connection is None:
            for i in range(self.retries):
                try:
                    self.connection = boto3.resource(
                        'dynamodb',
                        region_name=settings.AWS_REGION,
                        aws_access_key_id=settings.AWS_ACCESS_KEY,
                        aws_secret_access_key=settings.AWS_SECRET_KEY)
                    break
                except Exception as e:
                    time.sleep(1 * i)
                    print('Error connecting to DynamoDB: {}'.format(e))

        return self.connection
