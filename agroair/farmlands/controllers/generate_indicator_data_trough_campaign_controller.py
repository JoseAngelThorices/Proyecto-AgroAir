from datetime import datetime, timedelta

from django.utils.translation import ugettext_lazy as _
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from .generate_indicator_data_base import GenerateIndicatorDataBase
from ..models import Campaign


class GenerateIndicatorDataTroughCampaignController(APIView):

    def get(self, request, *args, **kwargs):
        campaign = Campaign.objects.filter().order_by('-id')[0]
        from_date = campaign.start
        end_date = datetime.now()
        while from_date < end_date:
            GenerateIndicatorDataBase.run(from_date)
            from_date += timedelta(days=1)

        return Response(status=status.HTTP_200_OK,
                        data={'operations': _('done')})
