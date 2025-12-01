from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from users.serializers import UserSerializer


class AuthUserView(APIView):
    permission_classes = (permissions.IsAuthenticated, )

    def get(self, request):
        user_serializer = UserSerializer(request.user,
                                         context={
                                             'request': request
                                         }).data
        return Response(user_serializer, status=status.HTTP_200_OK)
