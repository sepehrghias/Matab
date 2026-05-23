# prescription/serializers.py

from rest_framework import serializers
from .models import Prescription

class PrescriptionSerializer(serializers.ModelSerializer):
    patient_name = serializers.SerializerMethodField()
    drug_name = serializers.CharField(source="drug.name", read_only=True)

    def get_patient_name(self, obj):
        return f"{obj.patient.first_name} {obj.patient.last_name}"

    class Meta:
        model = Prescription
        fields = [
            "id",
            "patient",
            "patient_name",
            "drug",
            "drug_name",
            "amount",
            "next_visit_date",
            "created_by",
            "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]
