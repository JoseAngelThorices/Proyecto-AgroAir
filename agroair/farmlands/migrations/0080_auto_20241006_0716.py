from django.db import migrations, models
import django.db.models.deletion


def transfer_m2m_to_fk(apps, schema_editor):
    Place = apps.get_model('farmlands', 'Place')
    Farmland = apps.get_model('farmlands', 'Farmland')

    m2m_table_name = 'farmlands_place_farmlands'

    with schema_editor.connection.cursor() as cursor:
        cursor.execute(f"SELECT place_id, farmland_id FROM {m2m_table_name}")
        m2m_relationships = cursor.fetchall()
        print(m2m_relationships)
        for place_id, farmland_id in m2m_relationships:
            farmland = Farmland.objects.get(id=farmland_id)
            place = Place.objects.get(id=place_id)
            farmland.place = place
            farmland.save()


class Migration(migrations.Migration):

    dependencies = [
        ('farmlands', '0079_auto_20240925_1822'),
    ]

    operations = [
        migrations.AddField(
            model_name='farmland',
            name='place',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='farmlands', to='farmlands.Place'),
        ),
        migrations.RunPython(transfer_m2m_to_fk),
    ]
