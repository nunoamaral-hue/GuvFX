"""Research Library — DRF request serializers (validation only)."""
from rest_framework import serializers

from research_library.models import AccessLevel, PermittedUse, SourceKind


class AddSourceSerializer(serializers.Serializer):
    kind = serializers.ChoiceField(choices=SourceKind.values, default=SourceKind.OTHER)
    title = serializers.CharField(max_length=512)
    author_or_publisher = serializers.CharField(max_length=512, allow_blank=True, required=False, default="")
    publication_date = serializers.DateField(required=False, allow_null=True)
    edition = serializers.CharField(max_length=128, allow_blank=True, required=False, default="")
    source_url = serializers.URLField(max_length=2048, allow_blank=True, required=False, default="")
    document_sha256 = serializers.CharField(max_length=64, allow_blank=True, required=False, default="")
    citation = serializers.DictField(required=False, default=dict)
    page_refs = serializers.CharField(max_length=256, allow_blank=True, required=False, default="")
    permitted_use = serializers.ChoiceField(choices=PermittedUse.values, default=PermittedUse.UNKNOWN)
    access_level = serializers.ChoiceField(choices=AccessLevel.values, default=AccessLevel.METADATA_ONLY)
    selection_reason = serializers.CharField(allow_blank=True, required=False, default="")
    supports_claim = serializers.CharField(allow_blank=True, required=False, default="")
    contradictory_findings = serializers.CharField(allow_blank=True, required=False, default="")
    full_text = serializers.CharField(allow_blank=True, required=False, default="")
    snippet = serializers.CharField(allow_blank=True, required=False, default="")


class DiscoverSerializer(serializers.Serializer):
    question = serializers.CharField()
    adapter_name = serializers.ChoiceField(choices=("fixture", "live"), required=False, default="fixture")
    save = serializers.BooleanField(required=False, default=False)


class ProposeSerializer(serializers.Serializer):
    claim = serializers.CharField()
    symbol = serializers.CharField(max_length=32, required=False, default="EURUSD")
    timeframe = serializers.CharField(max_length=20, required=False, default="M1")
    available_data = serializers.ListField(
        child=serializers.CharField(), required=False, allow_null=True, default=None
    )
    source_id = serializers.IntegerField(required=False, allow_null=True, default=None)
    citation = serializers.DictField(required=False, default=dict)
    source_title = serializers.CharField(max_length=512, required=False, allow_blank=True, default="")
