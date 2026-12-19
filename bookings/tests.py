from datetime import timedelta

from django.contrib.auth import get_user_model
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Booking, Room

User = get_user_model()


class BookingFlowAPITests(APITestCase):
    def setUp(self):
        self.user_a = User.objects.create_user(username="alice", password="secret123")
        self.user_b = User.objects.create_user(username="bob", password="secret123")
        self.admin = User.objects.create_user(username="admin", password="secret123", is_staff=True)
        self.room = Room.objects.create(name="Sala Zaragoza", capacity=8, floor=2, has_projector=True)

    def _auth(self, username: str, password: str = "secret123") -> None:
        resp = self.client.post(reverse("token_obtain_pair"), {"username": username, "password": password})
        self.assertEqual(resp.status_code, status.HTTP_200_OK)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")

    def test_public_can_list_rooms_but_only_admin_creates(self):
        resp = self.client.get(reverse("room-list"))
        self.assertEqual(resp.status_code, status.HTTP_200_OK)

        self._auth("alice")
        resp = self.client.post(reverse("room-list"), {"name": "Sala Ebro", "capacity": 4})
        self.assertEqual(resp.status_code, status.HTTP_403_FORBIDDEN)

        self._auth("admin")
        resp = self.client.post(reverse("room-list"), {"name": "Sala Ebro", "capacity": 4})
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)

    def test_prevents_overlapping_bookings(self):
        start = timezone.now() + timedelta(hours=2)
        end = start + timedelta(hours=1)

        self._auth("alice")
        first = self.client.post(
            reverse("booking-list"),
            {"room": self.room.id, "title": "Daily", "starts_at": start.isoformat(), "ends_at": end.isoformat()},
        )
        self.assertEqual(first.status_code, status.HTTP_201_CREATED)

        self._auth("bob")
        overlap = self.client.post(
            reverse("booking-list"),
            {
                "room": self.room.id,
                "title": "Solapada",
                "starts_at": (start + timedelta(minutes=30)).isoformat(),
                "ends_at": (end + timedelta(minutes=30)).isoformat(),
            },
        )
        self.assertEqual(overlap.status_code, status.HTTP_400_BAD_REQUEST)

    def test_only_owner_or_admin_can_cancel_booking(self):
        start = timezone.now() + timedelta(hours=4)
        end = start + timedelta(hours=1)
        booking = Booking.objects.create(
            room=self.room, user=self.user_a, title="Reunión", starts_at=start, ends_at=end
        )

        self._auth("bob")
        forbidden = self.client.post(reverse("booking-cancel", args=[booking.id]))
        self.assertEqual(forbidden.status_code, status.HTTP_403_FORBIDDEN)

        self._auth("alice")
        ok = self.client.post(reverse("booking-cancel", args=[booking.id]))
        self.assertEqual(ok.status_code, status.HTTP_200_OK)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)

    def test_cancelled_booking_frees_slot(self):
        start = timezone.now() + timedelta(hours=6)
        end = start + timedelta(hours=1)
        booking = Booking.objects.create(
            room=self.room,
            user=self.user_a,
            title="Cancelada",
            starts_at=start,
            ends_at=end,
            status=Booking.Status.CANCELLED,
        )
        self._auth("bob")
        resp = self.client.post(
            reverse("booking-list"),
            {"room": self.room.id, "title": "Nueva", "starts_at": start.isoformat(), "ends_at": end.isoformat()},
        )
        self.assertEqual(resp.status_code, status.HTTP_201_CREATED)
        self.assertNotEqual(resp.data["id"], booking.id)
