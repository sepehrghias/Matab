from rest_framework import serializers
from .models import Patient


class PatientSerializer(serializers.ModelSerializer):
    drug_name = serializers.CharField(source="drug.name", read_only=True)

    class Meta:
        model = Patient
        fields = [
            'id',
            'first_name',
            'last_name',
            'drug',
            'phone',
            'phone2',
            'national_code',
            'file_number',
            'last_visit',
            'debt',
            'dosage',
            'active',
            'drug_name',
        ]
        read_only_fields = ["id", "debt"]
