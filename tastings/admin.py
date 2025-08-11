from django.contrib import admin
from .models import Shop, Event

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('name', 'event_date', 'recurrence')


admin.site.register(Shop)
