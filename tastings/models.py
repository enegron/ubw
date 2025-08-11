from django.db import models
from recurrence.fields import RecurrenceField
from django.core.exceptions import ValidationError


class Shop(models.Model):
    name = models.CharField(max_length=100)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.name

class Event(models.Model):
    shop = models.ForeignKey(Shop, on_delete=models.CASCADE, related_name='events')
    name = models.CharField(max_length=150)
    description = models.TextField(blank=True)

    event_date = models.DateField()
    event_time = models.TimeField()

    is_recurring = models.BooleanField(default=False)
    recurrence = RecurrenceField(null=True, blank=True)
    recurrence_end = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.name} at {self.shop.name} on {self.event_date} {self.event_time}"

    def clean(self):
        # If event is recurring, recurrence and recurrence_end must be set
        if self.is_recurring:
            if not self.recurrence:
                raise ValidationError("Recurring events must have a recurrence rule.")
            if not self.recurrence_end:
                raise ValidationError("Recurring events must have a recurrence end date.")
        else:
            # For one-off events, recurrence fields must be empty
            if self.recurrence or self.recurrence_end:
                raise ValidationError("Non-recurring events must not have recurrence data.")


