from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

from .serializers import TrafficDataSerializer, PredictionResultSerializer
from .services.inference_service import InferenceService


@api_view(['GET'])
def health_check(request):
    return Response({'status': 'ok'})


@api_view(['POST'])
def predict_single(request):
    serializer = TrafficDataSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    service = InferenceService.get_instance()
    if not getattr(service, 'ready', False):
        return Response({'detail': 'service unavailable'}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

    try:
        payload = serializer.validated_data.get('data', {})
        result = service.predict(payload)
    except Exception as e:
        return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    out = PredictionResultSerializer(result)
    return Response(out.data)

