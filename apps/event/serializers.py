from rest_framework import serializers
from .models import Event

class EventListSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = '__all__'


class EventCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            'id',
            'created_by',
            'code',
            'name',
            'description',
            'duration',
            'poster',
            'city',
            'venue',
            'category',
            'date',
            'price',
            'available_seats',
            'total_seats',
            'created_at',
            'updated_at'
        ]
        read_only_fields = [
            'id',
            'created_by',
            'code',
            'created_at',
            'updated_at'
        ]
        extra_kwargs = {
            "available_seats" : {
                "required" : False
            }
        }


class EventUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Event
        fields = [
            "name",
            "description",
            "duration",
            "poster",
            "city",
            "venue",
            "category",
            "date",
            "price"
        ]


class EventAddSeatSerializer(serializers.Serializer):
    seats = serializers.IntegerField()

    def validate_seats(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "At least one seat must be added."
            )
        return value