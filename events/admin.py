from django.contrib import admin
from .models import User, Student, Teacher, Room, Event, Attends


# Register your models here.
@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'firstname', 'lastname', 'type')
    list_filter = ('type',)
    search_fields = ('username', 'firstname', 'lastname')


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ('user', 'course', 'year', 'department')
    list_filter = ('year', 'department')
    search_fields = ('user__username', 'course')


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization')
    search_fields = ('user__username', 'specialization')


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('room_id', 'room_name')
    search_fields = ('room_name',)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('event_title', 'date_of_event', 'max_participants', 'room', 'creator')
    list_filter = ('date_of_event',)
    search_fields = ('event_title',)

    def get_readonly_fields(self, request, obj=None):
        if obj:
            return ('current_participants',)
        return ()

    def current_participants(self, obj):
        return f"{obj.get_current_participants()}/{obj.max_participants}"

    current_participants.short_description = 'Participants'


@admin.register(Attends)
class AttendsAdmin(admin.ModelAdmin):
    list_display = ('student', 'event', 'status', 'date_registered')
    list_filter = ('status', 'date_registered')
    search_fields = ('student__user__username', 'event__event_title')
