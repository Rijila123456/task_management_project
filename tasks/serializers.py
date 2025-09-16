from rest_framework import serializers
from .models import Task, User

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name', 'email', 'role')

class TaskSerializer(serializers.ModelSerializer):
    assigned_to = UserSerializer(read_only=True)
    assigned_to_id = serializers.PrimaryKeyRelatedField(write_only=True, source='assigned_to', queryset=User.objects.filter(role='user'))

    class Meta:
        model = Task
        fields = ('id', 'title', 'description', 'assigned_to', 'assigned_to_id', 'due_date', 'status', 'completion_report', 'worked_hours')
        read_only_fields = ('completion_report', 'worked_hours')

class TaskUpdateSerializer(serializers.ModelSerializer):
    # used when updating status to completed
    class Meta:
        model = Task
        fields = ('status', 'completion_report', 'worked_hours')

    def validate(self, attrs):
        status = attrs.get('status')
        if status == 'completed':
            if not attrs.get('completion_report'):
                raise serializers.ValidationError({'completion_report': 'This field is required when marking as completed.'})
            if attrs.get('worked_hours') is None:
                raise serializers.ValidationError({'worked_hours': 'This field is required when marking as completed.'})
        return attrs
