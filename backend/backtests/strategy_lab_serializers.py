"""Strategy Lab — DRF request serializers (validation only)."""
from rest_framework import serializers

ALLOWED_TEMPLATES = ("mean_reversion", "momentum", "no_change")
ALLOWED_BASELINES = ("no_change", "majority", "buy_and_hold")
ALLOWED_ORIGINS = ("user_idea", "dashboard_suggestion", "library")


class LabSpecificationCreateSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=160)
    origin = serializers.ChoiceField(choices=ALLOWED_ORIGINS, default="user_idea")
    hypothesis_text = serializers.CharField(allow_blank=True, required=False, default="")
    citation = serializers.DictField(required=False, default=dict)

    symbol = serializers.CharField(max_length=32)
    timeframe = serializers.CharField(max_length=20)
    template = serializers.ChoiceField(choices=ALLOWED_TEMPLATES)
    entry_rule = serializers.CharField(allow_blank=True, required=False, default="")
    exit_rule = serializers.CharField(allow_blank=True, required=False, default="")
    holding_period_bars = serializers.IntegerField(min_value=1, default=1)
    parameters = serializers.DictField(required=False, default=dict)
    parameter_limits = serializers.DictField(required=False, default=dict)

    dataset_ref = serializers.CharField(max_length=128)
    date_from = serializers.DateField()
    date_to = serializers.DateField()

    costs = serializers.DictField(required=False, default=dict)
    baseline = serializers.ChoiceField(choices=ALLOWED_BASELINES, default="no_change")
    success_criteria = serializers.DictField(required=False, default=dict)

    def validate(self, attrs):
        if attrs["date_to"] <= attrs["date_from"]:
            raise serializers.ValidationError("date_to must be strictly after date_from.")
        return attrs


class LabSpecificationReviseSerializer(serializers.Serializer):
    """All fields optional — only supplied fields change in the new version."""

    title = serializers.CharField(max_length=160, required=False)
    hypothesis_text = serializers.CharField(allow_blank=True, required=False)
    symbol = serializers.CharField(max_length=32, required=False)
    timeframe = serializers.CharField(max_length=20, required=False)
    template = serializers.ChoiceField(choices=ALLOWED_TEMPLATES, required=False)
    entry_rule = serializers.CharField(allow_blank=True, required=False)
    exit_rule = serializers.CharField(allow_blank=True, required=False)
    holding_period_bars = serializers.IntegerField(min_value=1, required=False)
    parameters = serializers.DictField(required=False)
    parameter_limits = serializers.DictField(required=False)
    dataset_ref = serializers.CharField(max_length=128, required=False)
    date_from = serializers.DateField(required=False)
    date_to = serializers.DateField(required=False)
    costs = serializers.DictField(required=False)
    baseline = serializers.ChoiceField(choices=ALLOWED_BASELINES, required=False)
    success_criteria = serializers.DictField(required=False)


class LabRunSubmitSerializer(serializers.Serializer):
    specification_id = serializers.IntegerField(min_value=1)
    idempotency_key = serializers.CharField(max_length=128, required=False, allow_blank=True, default="")
    time_budget_seconds = serializers.IntegerField(min_value=1, max_value=3600, required=False)
    memory_budget_mb = serializers.IntegerField(min_value=1, max_value=16384, required=False)
