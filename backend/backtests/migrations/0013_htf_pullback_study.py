# Additive: creates the immutable HtfPullbackStudy record (GuvFX-TIM, ADR-0144).
# Only the new model is created here; no existing model is altered.

import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backtests', '0012_realised_fill_study'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='HtfPullbackStudy',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('idempotency_key', models.CharField(max_length=128)),
                ('symbol', models.CharField(default='XAUUSD', max_length=32)),
                ('verdict', models.CharField(choices=[('evidence_of_edge', 'Evidence of edge'), ('no_edge_demonstrated', 'No edge demonstrated'), ('insufficient_evidence', 'Insufficient evidence')], max_length=32)),
                ('spec_digest', models.CharField(max_length=64)),
                ('input_digest', models.CharField(help_text='sha256 of the canonical candle bundle (immutable ref).', max_length=64)),
                ('result_digest', models.CharField(max_length=64)),
                ('calendar_id', models.CharField(default='', max_length=64)),
                ('calendar_digest', models.CharField(default='', max_length=64)),
                ('evaluator_revision', models.CharField(blank=True, default='', max_length=64)),
                ('opportunities', models.IntegerField(default=0)),
                ('sessions_covered', models.IntegerField(default=0)),
                ('edge_per_opportunity_R', models.FloatField(default=0.0)),
                ('variant_a', models.JSONField(blank=True, default=dict)),
                ('variant_b', models.JSONField(blank=True, default=dict)),
                ('cost_sensitivity', models.JSONField(blank=True, default=dict)),
                ('tested_assumptions', models.JSONField(blank=True, default=list)),
                ('data_limitations', models.JSONField(blank=True, default=list)),
                ('coverage_report', models.JSONField(blank=True, default=dict)),
                ('summary_text', models.TextField(blank=True, default='')),
                ('input_ref', models.JSONField(blank=True, default=dict, help_text='Exact {spec, bundle} preimage; resolves the immutable input reference.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='htf_pullback_studies', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'indexes': [models.Index(fields=['owner', 'created_at'], name='hps_owner_created_idx')],
                'constraints': [models.UniqueConstraint(fields=('owner', 'idempotency_key'), name='hps_owner_idem_uniq')],
            },
        ),
    ]
