# from boto3.dynamodb.conditions import Key
# from boto3.resources.base import ServiceResource
# from commons.dynamodb import DynamoDB
# from django.conf import settings
# from django.test import TestCase
#
#
# class TestCommons(TestCase):
#     def setUp(self):
#         self.dynamodb = DynamoDB().get_connection()
#         self.farmland = 'Valdeojo'
#
#     def test_connection_type(self):
#         assert isinstance(self.dynamodb, ServiceResource)
#
#     def test_dynamo_query(self):
#         """
#         Test simple query (Integration test)
#         :return:
#         """
#         table = self.dynamodb.Table(settings.TABLE_NODES)
#
#         response = table.query(
#             KeyConditionExpression=Key('FarmlandID').eq(self.farmland)
#         )
#         assert response['Count'] > 0
