from datetime import datetime, timedelta
import copy
import requests
import logging
import pytz
from django.utils import timezone
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from ..models import Farmland, Zone, Indicator

# Configurar logging
logger = logging.getLogger(__name__)

SPAIN_TZ = pytz.timezone('Europe/Madrid')

class SendIrrigationReportMessage(APIView):
    """
    Class to send an irrigation report message via WhatsApp.
    Iterates through each Farmland with SMS enabled.
    """

    MESSAGE_URL = 'https://graph.facebook.com/v22.0/267387693115528/messages'
    MESSAGE_TOKEN = {
        'Authorization': f'Bearer EAAKkZA8yWLzEBPaWV0IA7HKbb0FosaES78v6N4ziwDfL7rTg8foJjZA1VWZAOV2lhrb0pUYiH62ZAYjSe64ppJ2VYVmvTHjWI6ZBf8X4ZA8UvqbiL9ZAdffVBx0OfDMP6bZAwE7U3dRr6hCAOQR1GsUZAy9PXaCptVwYSG4H8tT7LuuItOUA0OhdsR7pO9GOYRAZDZD',
        'Content-Type': 'application/json'
    }

    MESSAGE_TEMPLATE = {
        "messaging_product": "whatsapp",
        "to": "34675037775",  # Se actualizará dinámicamente
        "type": "template",
        "template": {
            "name": "reporte_riego",
            "language": {"code": "es"},
            "components": [{
                "type": "body",
                "parameters": [
                    {"type": "text", "text": "zona_placeholder"},
                    {"type": "text", "text": "ultimo_riego_placeholder"},
                    {"type": "text", "text": "total_riego_placeholder"},
                    {"type": "text", "text": "limite_placeholder"},
                    {"type": "text", "text": "uso_agua_placeholder"}
                ]
            }]
        }
    }

    def get(self, request, *args, **kwargs):
        farmlands = Farmland.objects.filter(sms=True)
        print("DEBUG Farmlands con sms=True:", farmlands.count())

        total_messages_sent = 0
        total_messages_failed = 0

        for farmland in farmlands:
            zones = Zone.objects.filter(farmland=farmland)
            print(f"DEBUG Farmland {farmland.name} → Zones: {zones.count()}")
            print(f"DEBUG: Users for farmland {farmland.name}: {farmland.users.count()}")

            for zone in zones:
                try:
                    report_data = self.generate_zone_report(zone)
                    print(f"DEBUG Zone {zone.name} → report_data:", report_data)

                    if report_data:
                        sent, failed = self.send_messages_to_users(farmland.users.all(), report_data)
                        total_messages_sent += sent
                        total_messages_failed += failed
                    else:
                        logger.warning(f"Zone {zone.name}: No indicators to send message")
                        print(f"Warning processing zone {zone.name}: No indicator to send a message")

                except Exception as e:
                    logger.error(f"Error processing zone {zone.name}: {str(e)}")
                    print(f"Error processing zone {zone.name}: {str(e)}")

        response_data = {
            'operations': 'completed',
            'messages_sent': total_messages_sent,
            'messages_failed': total_messages_failed,
            'total_processed': total_messages_sent + total_messages_failed
        }

        logger.info(f"WhatsApp messages summary: {response_data}")
        print(f"Messages Summary: Sent={total_messages_sent}, Failed={total_messages_failed}")

        return Response(status=status.HTTP_200_OK, data=response_data)

    def generate_zone_report(self, zone):
        """Generates the irrigation report for a specific zone."""
        data = {
            'zone_name': zone.name,
            'last_irrigation_applied': 0,
            'limit': 0,
            'total_irrigation_applied': 0,
            'water_usage': '-'
        }

        # Día de ayer en hora española
        now_spain = timezone.localtime(timezone.now(), SPAIN_TZ)
        yesterday_spain = now_spain.date() - timedelta(days=3)

        # Debug: Ver total de indicadores para la zona
        all_indicators = Indicator.objects.filter(zone=zone)
        print(f"DEBUG: Total indicadores para zona {zone.name}: {all_indicators.count()}")
        if all_indicators.exists():
            latest = all_indicators.order_by('-created_on').first()
            print(f"DEBUG: Último indicador created_on: {latest.created_on}")
            # Debug: Fechas disponibles
            dates = all_indicators.dates('created_on', 'day')
            print(f"DEBUG: Fechas de indicadores: {list(dates)}")

        # Filtrar por fecha de ayer
        start_yesterday = datetime.combine(yesterday_spain, datetime.min.time())
        end_yesterday = datetime.combine(yesterday_spain + timedelta(days=1), datetime.min.time())
        indicators = Indicator.objects.filter(
            zone=zone,
            created_on__gte=start_yesterday,
            created_on__lt=end_yesterday
        ).order_by('-created_on')

        print(f"DEBUG: Rango de ayer España naive: {start_yesterday} → {end_yesterday}")
        print(f"DEBUG: Indicadores filtrados por ayer: {indicators.count()}")

        if not indicators.exists():
            return None

        latest_indicator = indicators[0]
        data['last_irrigation_applied'] = round(latest_indicator.irrigation_applied, 1)
        data['limit'] = latest_indicator.irrigation_limit
        data['total_irrigation_applied'] = round(
            sum(ind.irrigation_applied for ind in indicators), 1
        )

        if data['limit'] > 0:
            data['water_usage'] = round(
                (data['total_irrigation_applied'] / data['limit']) * 100, 1
            )

        return data

    def send_messages_to_users(self, users, report_data):
        messages_sent = 0
        messages_failed = 0
        print(f"DEBUG: Processing {users.count()} users")

        for user in users:
            print(f"DEBUG: User {user.username}, staff: {user.is_staff}, has phone: {hasattr(user, 'phone')}, phone: {getattr(user, 'phone', None)}")
            if not user.is_staff and hasattr(user, 'phone') and user.phone:
                phone_number = "34" + str(user.phone)
                message = self.build_message(phone_number, report_data)
                success = self.send_whatsapp_message(message, phone_number, user.username)

                if success:
                    messages_sent += 1
                else:
                    messages_failed += 1

        return messages_sent, messages_failed

    def send_whatsapp_message(self, message, phone_number, username):
        try:
            response = requests.post(
                self.MESSAGE_URL,
                json=message,
                headers=self.MESSAGE_TOKEN,
                timeout=10
            )
            print("DEBUG WhatsApp response:", response.status_code, response.text)

            if response.status_code != 200:
                logger.error(f"WhatsApp API returned status {response.status_code} for {phone_number}")
                print(f"ERROR: WhatsApp API status {response.status_code} for user {username} ({phone_number})")
                return False

            response_data = response.json()

            if 'messages' in response_data and len(response_data['messages']) > 0:
                message_id = response_data['messages'][0].get('id', 'unknown')
                logger.info(f"Message sent successfully to {phone_number}, ID: {message_id}")
                print(f"SUCCESS: Message sent to {username} ({phone_number}), ID: {message_id}")
                return True

            elif 'error' in response_data:
                error_info = response_data['error']
                error_code = error_info.get('code', 'unknown')
                error_message = error_info.get('message', 'unknown error')
                logger.error(f"WhatsApp API error for {phone_number}: {error_code} - {error_message}")
                print(f"ERROR: WhatsApp API error for {username} ({phone_number}): {error_code} - {error_message}")
                return False

            else:
                logger.warning(f"Unexpected response format for {phone_number}: {response_data}")
                print(f"WARNING: Unexpected response for {username} ({phone_number}): {response_data}")
                return False

        except requests.exceptions.Timeout:
            logger.error(f"Timeout sending message to {phone_number}")
            print(f"ERROR: Timeout sending message to {username} ({phone_number})")
            return False

        except requests.exceptions.RequestException as e:
            logger.error(f"Request exception sending message to {phone_number}: {str(e)}")
            print(f"ERROR: Request exception for {username} ({phone_number}): {str(e)}")
            return False

        except Exception as e:
            logger.error(f"Unexpected error sending message to {phone_number}: {str(e)}")
            print(f"ERROR: Unexpected error for {username} ({phone_number}): {str(e)}")
            return False

    def build_message(self, phone_number, report_data):
        message = copy.deepcopy(self.MESSAGE_TEMPLATE)
        message['to'] = phone_number
        params = message['template']['components'][0]['parameters']

        params[0]['text'] = report_data['zone_name']
        params[1]['text'] = str(report_data['last_irrigation_applied'])
        params[2]['text'] = str(report_data['total_irrigation_applied'])
        params[3]['text'] = str(report_data['limit'])
        params[4]['text'] = str(report_data['water_usage'])

        return message
