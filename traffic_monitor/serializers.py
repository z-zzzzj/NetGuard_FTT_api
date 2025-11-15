from rest_framework import serializers


class TrafficDataSerializer(serializers.Serializer):
    data = serializers.JSONField()


class PredictionResultSerializer(serializers.Serializer):
    prediction = serializers.CharField()
    is_anomaly = serializers.BooleanField()
    probability = serializers.FloatField()
    timestamp = serializers.IntegerField()

