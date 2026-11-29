import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('backtests', '0011_strategy_lab'),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.CreateModel(
            name='RealisedFillStudy',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('idempotency_key', models.CharField(max_length=128)),
                ('input_digest', models.CharField(help_text='sha256 of the canonical fills input (immutable ref).', max_length=64)),
                ('ledger_digest', models.CharField(max_length=64)),
                ('accounting_convention', models.CharField(default='realised_only_wac_v1', max_length=64)),
                ('evaluator_version', models.CharField(blank=True, default='', max_length=64)),
                ('symbol', models.CharField(default='EURUSD', max_length=32)),
                ('currency', models.CharField(default='USD', max_length=8)),
                ('start_equity', models.DecimalField(decimal_places=5, max_digits=24)),
                ('observation_count', models.IntegerField(default=0)),
                ('realised_pnl', models.DecimalField(decimal_places=5, max_digits=24)),
                ('final_equity', models.DecimalField(decimal_places=5, max_digits=24)),
                ('net_return', models.DecimalField(decimal_places=12, help_text='Fraction; percent = *100.', max_digits=18)),
                ('max_drawdown', models.DecimalField(decimal_places=5, max_digits=24)),
                ('provenance', models.JSONField(blank=True, default=list, help_text='Per-event order/fill ids.')),
                ('input_ref', models.JSONField(blank=True, default=dict, help_text='Exact digest preimage; resolves the immutable input reference.')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('owner', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='realised_fill_studies', to=settings.AUTH_USER_MODEL)),
            ],
            options={
                'indexes': [models.Index(fields=['owner', 'created_at'], name='rfs_owner_created_idx')],
                'constraints': [models.UniqueConstraint(fields=('owner', 'idempotency_key'), name='rfs_owner_idem_uniq')],
            },
        ),
    ]
