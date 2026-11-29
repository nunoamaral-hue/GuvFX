import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backtests', '0010_researchobservation_trade_quality'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='StrategyLabSpecification',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('title', models.CharField(max_length=160)),
                ('origin', models.CharField(choices=[('user_idea', 'User idea'), ('dashboard_suggestion', 'Dashboard suggestion'), ('library', 'Research library')], default='user_idea', max_length=32)),
                ('hypothesis_text', models.TextField(blank=True, default='', help_text='The stated, falsifiable hypothesis / idea in free text.')),
                ('citation', models.JSONField(blank=True, default=dict, help_text='Reserved for Research Library provenance (source/title/page). Empty for user ideas.')),
                ('symbol', models.CharField(max_length=32)),
                ('timeframe', models.CharField(max_length=20)),
                ('template', models.CharField(help_text='Frozen rule family the evaluator applies (e.g. mean_reversion, momentum, no_change).', max_length=64)),
                ('entry_rule', models.TextField(blank=True, default='')),
                ('exit_rule', models.TextField(blank=True, default='')),
                ('holding_period_bars', models.PositiveIntegerField(default=1)),
                ('parameters', models.JSONField(blank=True, default=dict)),
                ('parameter_limits', models.JSONField(blank=True, default=dict)),
                ('dataset_ref', models.CharField(help_text='Pinned dataset identifier (approved series or deterministic fixture).', max_length=128)),
                ('date_from', models.DateField()),
                ('date_to', models.DateField(help_text='Exclusive upper bound of the historical test window.')),
                ('costs', models.JSONField(blank=True, default=dict)),
                ('baseline', models.CharField(default='no_change', help_text='Trivial baseline to beat (no_change / majority / buy_and_hold).', max_length=40)),
                ('success_criteria', models.JSONField(blank=True, default=dict, help_text='Decision gates: edge_margin_pp, require_cost_aware_pnl_positive, min_sample, min_trading_days.')),
                ('version', models.PositiveIntegerField(default=1)),
                ('pinned_evaluator_revision', models.CharField(blank=True, default='', max_length=64)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='strategy_lab_specs', to=settings.AUTH_USER_MODEL)),
                ('previous_version', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='revisions', to='backtests.strategylabspecification')),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='StrategyLabJob',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('idempotency_key', models.CharField(help_text='Duplicate-safe submission key (per owner): re-submitting the same key returns the same job.', max_length=128)),
                ('status', models.CharField(choices=[('queued', 'Queued'), ('running', 'Running'), ('completed', 'Completed'), ('failed', 'Failed'), ('cancelled', 'Cancelled')], db_index=True, default='queued', max_length=20)),
                ('pinned_evaluator_revision', models.CharField(blank=True, default='', max_length=64)),
                ('pinned_dataset_ref', models.CharField(blank=True, default='', max_length=128)),
                ('time_budget_seconds', models.PositiveIntegerField(default=120)),
                ('memory_budget_mb', models.PositiveIntegerField(default=1024)),
                ('worker_id', models.CharField(blank=True, default='', max_length=255)),
                ('lease_expires_at', models.DateTimeField(blank=True, null=True)),
                ('recovered', models.BooleanField(default=False)),
                ('recovery_reason', models.TextField(blank=True, default='')),
                ('attempt_count', models.PositiveIntegerField(default=0)),
                ('cancel_requested', models.BooleanField(default=False)),
                ('failure_reason', models.CharField(blank=True, default='', max_length=64)),
                ('requested_at', models.DateTimeField(auto_now_add=True)),
                ('started_at', models.DateTimeField(blank=True, null=True)),
                ('completed_at', models.DateTimeField(blank=True, null=True)),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='strategy_lab_jobs', to=settings.AUTH_USER_MODEL)),
                ('specification', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='jobs', to='backtests.strategylabspecification')),
            ],
            options={
                'ordering': ['-created_at'],
            },
        ),
        migrations.CreateModel(
            name='StrategyLabResult',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('verdict', models.CharField(choices=[('evidence_of_edge', 'Evidence of edge'), ('no_edge_demonstrated', 'No edge demonstrated'), ('insufficient_evidence', 'Insufficient evidence')], max_length=32)),
                ('net_expectancy_after_costs', models.FloatField(default=0.0)),
                ('uncertainty', models.FloatField(default=0.0, help_text='Standard error of the per-bar cost-aware return.')),
                ('max_drawdown', models.FloatField(default=0.0)),
                ('trade_count', models.IntegerField(default=0)),
                ('baseline_label', models.CharField(blank=True, default='', max_length=40)),
                ('accuracy', models.FloatField(default=0.0)),
                ('baseline_accuracy', models.FloatField(default=0.0)),
                ('edge_vs_baseline_pp', models.FloatField(default=0.0)),
                ('cost_aware_pnl', models.FloatField(default=0.0)),
                ('cost_sensitivity', models.JSONField(blank=True, default=dict)),
                ('tested_assumptions', models.JSONField(blank=True, default=list)),
                ('data_limitations', models.JSONField(blank=True, default=list)),
                ('sample_bars', models.IntegerField(default=0)),
                ('trading_days', models.IntegerField(default=0)),
                ('evaluator_revision', models.CharField(blank=True, default='', max_length=64)),
                ('result_digest', models.CharField(blank=True, default='', max_length=64)),
                ('summary_text', models.TextField(blank=True, default='')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('job', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='result', to='backtests.strategylabjob')),
            ],
        ),
        migrations.AddIndex(
            model_name='strategylabspecification',
            index=models.Index(fields=['owner', 'symbol', 'timeframe'], name='lab_spec_owner_sym_idx'),
        ),
        migrations.AddIndex(
            model_name='strategylabjob',
            index=models.Index(fields=['owner', 'status'], name='lab_job_owner_status_idx'),
        ),
        migrations.AddIndex(
            model_name='strategylabjob',
            index=models.Index(fields=['status', 'created_at'], name='lab_job_status_created_idx'),
        ),
        migrations.AddConstraint(
            model_name='strategylabjob',
            constraint=models.UniqueConstraint(fields=['owner', 'idempotency_key'], name='lab_job_owner_idem_uniq'),
        ),
    ]
