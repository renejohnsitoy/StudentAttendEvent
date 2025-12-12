from django.db import models
from django.core.exceptions import ValidationError

# Create your models here.
class User(models.Model):
    TYPE_CHOICES = [
        ('S', 'Student'),
        ('T', 'Teacher'),
    ]
    username = models.CharField(max_length=100, unique=True)
    password = models.CharField(max_length=100)
    firstname = models.CharField(max_length=100)
    middlename = models.CharField(max_length=100, blank=True)
    lastname = models.CharField(max_length=100)
    type = models.CharField(max_length=1, choices=TYPE_CHOICES)

    def __str__(self):
        return self.username

class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    course = models.CharField(max_length=100)
    year = models.IntegerField()
    department = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} - {self.course}"

class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)
    specialization = models.CharField(max_length=100)

    def __str__(self):
        return f"{self.user.username} - {self.specialization}"

class Room(models.Model):
    room_id = models.AutoField(primary_key=True)
    room_name = models.CharField(max_length=100)

    def __str__(self):
        return self.room_name

class Event(models.Model):
    event_id = models.AutoField(primary_key=True)
    event_title = models.CharField(max_length=200)
    date_of_event = models.DateField()
    max_participants = models.IntegerField()
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True)
    creator = models.ForeignKey(Teacher, on_delete=models.CASCADE)

    def __str__(self):
        return self.event_title

    def get_current_participants(self):
        """Get the number of students currently registered for this event"""
        return self.attends_set.count()

    def has_available_slots(self):
        """Check if there are available slots for registration"""
        return self.get_current_participants() < self.max_participants

class Attends(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    event = models.ForeignKey(Event, on_delete=models.CASCADE)
    status = models.CharField(max_length=50, default='registered')
    date_registered = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'event')

    def __str__(self):
        return f"{self.student.user.username} - {self.event.event_title}"

    def clean(self):
        """Validate registration before saving"""
        if not self.event.has_available_slots():
            raise ValidationError(
                f'Event "{self.event.event_title}" is full. '
                f'Maximum participants: {self.event.max_participants}'
            )

    def save(self, *args, **kwargs):
        self.clean()
        super().save(*args, **kwargs)
