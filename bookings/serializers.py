from rest_framework import serializers

from .models import Booking, Room


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ["id", "name", "capacity", "floor", "has_projector", "is_active"]


class BookingSerializer(serializers.ModelSerializer):
    user_username = serializers.CharField(source="user.username", read_only=True)
    room_name = serializers.CharField(source="room.name", read_only=True)

    class Meta:
        model = Booking
        fields = [
            "id",
            "room",
            "room_name",
            "user",
            "user_username",
            "title",
            "starts_at",
            "ends_at",
            "status",
            "created_at",
        ]
        read_only_fields = ["id", "user", "status", "created_at"]

    def validate(self, attrs):
        room = attrs.get("room", getattr(self.instance, "room", None))
        starts_at = attrs.get("starts_at", getattr(self.instance, "starts_at", None))
        ends_at = attrs.get("ends_at", getattr(self.instance, "ends_at", None))

        if starts_at and ends_at and ends_at <= starts_at:
            raise serializers.ValidationError("La hora de fin debe ser posterior a la hora de inicio.")

        if room and not room.is_active:
            raise serializers.ValidationError("La sala seleccionada no está disponible.")

        if room and starts_at and ends_at:
            qs = Booking.objects.filter(
                room=room,
                status=Booking.Status.CONFIRMED,
                starts_at__lt=ends_at,
                ends_at__gt=starts_at,
            )
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError("La sala ya tiene una reserva confirmada en ese tramo horario.")

        return attrs
